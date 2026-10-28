"""Cached feasible physics, wall-occluded known IDs and distinct raw rays."""
import copy
import hashlib
import json
import math
import random
from collections import OrderedDict
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
import numpy as np
from simulator.environment_catalog import catalog,world_from,landmark_catalog,LANDMARK_MODES,clearance
from simulator.trajectory_catalog import FAMILIES,commands as route_commands
from simulator.physical_encoder import EncoderConfig,PhysicalEncoder,seed_for
from simulator.physical_imu import PhysicalIMU,IMUConfig
from simulator.combined_sensor_failures import Fault,FaultInjector,scenarios
from simulator.multi_lidar import LidarUnit,scan_unit
from simulator.lidar import Lidar
from simulator.robot import Pose
from simulator.landmark_observations import wrap
from simulator.fusion_encoder_packets import pulse_packet
from experiments.stage_10_engine import DATA,truth,state_at,exposures,sha
from experiments.stage_12_inputs import gzwrite,gzread,runtime_view

DT=.02
CONDITIONS=['clean','encoder_calibration','symmetric_slip','severe_combined','triple_failure','temporary_multi_recovery']
def cells():
    out=[]
    for env in catalog():
        for tr in FAMILIES:out.append(dict(environment=env['name'],trajectory=tr,landmark_mode='moderate',condition='clean'))
        for mode in LANDMARK_MODES:
            if mode!='moderate':out.append(dict(environment=env['name'],trajectory='straight',landmark_mode=mode,condition='clean'))
        for condition in ['encoder_calibration','symmetric_slip','severe_combined']:out.append(dict(environment=env['name'],trajectory='straight',landmark_mode='moderate',condition=condition))
        for condition in ['triple_failure','temporary_multi_recovery']:out.append(dict(environment=env['name'],trajectory='long_mixed',landmark_mode='moderate',condition=condition))
    assert len(out)==216
    return out
def faults_for(cell):
    if cell['condition']in ['severe_combined','triple_failure','temporary_multi_recovery']:faults=copy.deepcopy(next(c['faults']for c in scenarios()if c['name']==cell['condition']))
    elif cell['condition']=='symmetric_slip':faults=[asdict(Fault('symmetric_'+side,'wheel_'+side,'slip',3,11,.3,units='traction fraction'))for side in ['left','right']]
    else:faults=[]
    if cell['landmark_mode']=='temporary_missing':faults.append(asdict(Fault('visibility_missing','landmark','failure',5,10,0)))
    return faults

def visible(world,pose,marks,max_range,fov):
    result=[];all_geometry=[]
    for z in marks:
        dx,dy=z['x']-pose.x,z['y']-pose.y;r=math.hypot(dx,dy);b=wrap(math.atan2(dy,dx)-pose.theta)
        if r<.05 or r>max_range or abs(b)>fov/2:continue
        hit=Lidar(1.,1,r+1e-6).scan(Pose(pose.x,pose.y,math.atan2(dy,dx)),world).ranges[0]
        if hit is not None and hit<r-1e-7:continue
        result.append(dict(id=z['id'],range_m=r,bearing_rad=b))
        H=np.array([[-dx/r,-dy/r,0.],[dy/(r*r),-dx/(r*r),-1.]])
        all_geometry.append(H.T@np.diag([1/.05**2,1/.03**2])@H)
    info=sum(all_geometry,np.zeros((3,3)));eigs=np.linalg.eigvalsh(info);rank=int(np.sum(eigs>1e-8))
    return result,dict(visible_count=len(result),pose_information_rank_proxy=rank,minimum_information_eigenvalue_proxy=float(max(0,eigs[0])),information_condition_proxy=float(eigs[-1]/eigs[0])if eigs[0]>1e-8 else None)

def prepare(tag,notify=None):
    envs={e['name']:e for e in catalog()};routes={};phys={};sensors={};landmarks={};pairings=[];raw_geo_cache=OrderedDict()
    allcells=cells()
    for i,cell in enumerate(allcells):
        env=envs[cell['environment']];rtkey=(env['name'],cell['trajectory'])
        if rtkey not in routes:routes[rtkey]=route_commands(env,cell['trajectory'])
        route=routes[rtkey];faults=faults_for(cell);slip=[f for f in faults if f['kind']=='slip'];calibration=cell['condition']=='encoder_calibration'
        signature=json.dumps([*rtkey,calibration,[{k:f[k]for k in ['sensor','start_s','end_s','magnitude']}for f in slip]],sort_keys=True);key=hashlib.sha256(signature.encode()).hexdigest()[:20]
        if key not in phys:
            p=DATA/f'stage13_physical_{key}_{tag}.json.gz';cfg=EncoderConfig(calibrated_left_radius_m=.0525 if calibration else .05);bot=PhysicalEncoder(cfg,0);inj=FaultInjector(faults,0);rows=[];minimum=float('inf');checks=0;valid=True;reason=None
            for j,(v,w)in enumerate(route['commands']):
                t=round(j*.1,8);start=bot.true_pose;z=bot.step(v,w,.1,inj.physical_slip(t,'left'),inj.physical_slip(t,'right'));ds,da=z['true_ds_m'],z['true_dtheta_rad'];n=max(1,math.ceil(abs(ds)/.02),math.ceil(abs(da)/.05));bound=abs(ds)/(2*n)
                from simulator.physical_encoder import integrate
                for sub in range(n+1):
                    q=integrate(start,ds*sub/n,da*sub/n);c=clearance(env,(q.x,q.y));minimum=min(minimum,c);checks+=1
                    if c<.12+bound-1e-9:valid=False;reason=f'actual swept disc intersects wall at physical step{j}'
                gt=z.pop('gt');od=z.pop('odometry');rows.append(dict(time_s=round(t+.1,8),gt_x=gt['x'],gt_y=gt['y'],gt_theta=gt['theta'],odometry_x=od['x'],odometry_y=od['y'],odometry_theta=od['theta'],**z))
            gzwrite(p,dict(name=cell['trajectory'],dt=.1,source=str(p),configuration=dict(encoder=asdict(cfg)),rows=rows,commands=route['commands'],world=env,collision_certificate=dict(valid=valid,reason=reason,minimum_clearance_m=minimum,checks=checks,robot_radius_m=.12,continuous_subarc_bound=True)))
            phys[key]=dict(path=str(p),sha256=sha(p),valid=valid,reason=reason,minimum_clearance_m=minimum,checks=checks)
        modekey=(env['name'],cell['landmark_mode'])
        if modekey not in landmarks:landmarks[modekey]=landmark_catalog(env,cell['landmark_mode'])
        lms=landmarks[modekey];skey=key+'_'+cell['landmark_mode']
        if skey not in sensors and phys[key]['valid']:
            b=truth(phys[key]['path']);world=world_from(env);raw_units=[LidarUnit('front',.08,0,0,math.pi,17,20,range_std_m=0),LidarUnit('rear',-.08,0,math.pi,math.pi,17,20,range_std_m=0)]
            data=[]
            for k in range(1,round(b['duration']/.2)+1):
                t=round(k*.2,8);pose=state_at(b,t)[0];obs,geo=visible(world,pose,lms['landmarks'],lms['max_range_m'],lms['fov_rad'])
                if key in raw_geo_cache:raw=raw_geo_cache[key][k-1]
                else:raw=[scan_unit(u,pose,world,t,0,k)for u in raw_units]
                data.append(dict(time_s=t,observations=obs,geometry=geo,raw_lidar=raw))
            if key not in raw_geo_cache:
                raw_geo_cache[key]=[s['raw_lidar']for s in data]
                if len(raw_geo_cache)>8:raw_geo_cache.popitem(last=False)
            p=DATA/f'stage13_sensor_basis_{skey}_{tag}.json.gz';gzwrite(p,dict(samples=data,landmark_spec=lms,environment=env,physical_path=phys[key]['path'],raw_mounts=[u.serialize()for u in raw_units]))
            sensors[skey]=dict(path=str(p),sha256=sha(p))
        pairings.append(dict(cell,physical=phys[key],sensor_basis=sensors.get(skey),landmark_spec=lms,route=route,faults=faults,valid=phys[key]['valid'],invalid_reason=phys[key]['reason']))
        if notify and i%12==0:notify(i+1,len(allcells))
    return dict(environments=list(envs.values()),routes=[dict(environment=k[0],**v)for k,v in routes.items()],landmark_distributions=[dict(environment=k[0],**v)for k,v in landmarks.items()],pairings=pairings)

@lru_cache(maxsize=8)
def sensor_basis(path):return gzread(path)
def normal(seed,t,identity,channel):return random.Random(seed_for(seed,f'stage13:{t:.8f}:{identity}:{channel}')).gauss(0,1)

def build(task):
    case=task['case'];basis=sensor_basis(case['sensor_basis']['path']);lm=basis['landmark_spec'];lookup={round(s['time_s'],8):s for s in basis['samples']};physical=truth(case['physical']['path']);cfg=physical['configuration']['encoder'];seed=task['seed'];inj=FaultInjector(case['faults'],seed)
    sensor=PhysicalIMU(IMUConfig(rate_hz=50,gyro_noise_std_rad_s=.01,accel_noise_std_m_s2=.05),seed);samples=[];event_id=0
    for i,(t,dt,tm,wt,aw,offset,gt,gv,index,angle)in enumerate(exposures(case['physical']['path'],50,0,0)):
        t=round(t,8);measurement=sensor.measure(t,dt,tm,wt,aw,offset);events=[];notes={}
        event_id+=1;data=[];valid=[];labels=[]
        for name,val in zip(['gyro','accel_x','accel_y'],[measurement['gyro_rad_s'],measurement['ax_m_s2'],measurement['ay_m_s2']]):
            v,ok,label=inj.apply(name,val,t,name);data.append(v if ok else None);valid.append(ok);labels.append(label)
        events.append(dict(sensor='imu',event_id=event_id,acquisition_s=t,delivery_s=t,exposure_s=dt,available=any(valid),accepted=any(valid),value=data,gyro_available=valid[0],accel_available=all(valid[1:]),covariance=[.01**2,.05**2,.05**2]));notes[str(event_id)]=dict(gyro_unreliable=labels[0]['corrupted'],accel_unreliable=any(z['corrupted']for z in labels[1:]))
        if(i+1)%5==0:
            original=pulse_packet(physical,t,.1);counts=[];oks=[];labels=[]
            for side in ['left','right']:
                v,ok,label=inj.apply('encoder_'+side,original['delta_counts_'+side],t,'counts');counts.append(int(round(v)));oks.append(ok);labels.append(label)
            left=counts[0]*2*math.pi/4096*cfg['calibrated_left_radius_m'];right=counts[1]*2*math.pi/4096*cfg['calibrated_right_radius_m'];ds=(left+right)/2;da=(right-left)/cfg['calibrated_wheelbase_m'];event_id+=1
            events.append(dict(sensor='encoder',event_id=event_id,acquisition_s=t,delivery_s=t,exposure_s=.1,available=all(oks),accepted=all(oks),value=[ds/.1,da/.1],delta_counts_left=counts[0],delta_counts_right=counts[1],decoded_ds_m=ds,decoded_dtheta_rad=da,covariance=[.03**2,.05**2]));notes[str(event_id)]=dict(encoder_unreliable=bool(inj.encoder_model_faults(t,.1)or any(z['corrupted']for z in labels)))
        cached=lookup.get(t);raw=None;geo=None
        if cached is not None:
            obs=[];labels={};available=True;invalid=[]
            for z in cached['observations']:
                r=z['range_m']+.05*normal(seed,t,z['id'],'landmark_range');bearing=wrap(z['bearing_rad']+.03*normal(seed,t,z['id'],'landmark_bearing'));nr,ok,label=inj.apply('landmark',r,t,'range_'+str(z['id']));available&=ok;labels[str(z['id'])]=label
                if nr>0:obs.append(dict(id=z['id'],range_m=nr,bearing_rad=bearing))
                else:invalid.append(z['id'])
            if not cached['observations']:_,available,_=inj.apply('landmark',1.,t,'availability_only')
            event_id+=1;events.append(dict(sensor='landmark',event_id=event_id,acquisition_s=t,delivery_s=t,exposure_s=0.,available=available,accepted=available,value=obs,covariance=[.05**2,.03**2]));notes[str(event_id)]=dict(landmark_labels=labels,invalid_nonpositive_IDs=invalid)
            raw=copy.deepcopy(cached['raw_lidar']);geo=cached['geometry']
            for packet in raw:
                packet['uncertainty']['nominal_range_variance_m2']=.05**2
                for ray in packet['rays']:
                    if ray['range_m']is None:continue
                    noisy=ray['range_m']+.05*normal(seed,t,packet['sensor_id']+'_'+str(ray['beam_index']),'raw_range');nr,ok,label=inj.apply('raw_lidar',noisy,t,packet['sensor_id']+'_beam_'+str(ray['beam_index']))
                    if not ok or nr<=0:ray.update(range_m=None,endpoint_world=None,status='DROPOUT_OR_INVALID')
                    else:
                        origin=packet['sensor_pose_world'];a=origin['theta']+ray['reported_angle_sensor_rad'];ray.update(range_m=nr,endpoint_world=[origin['x']+nr*math.cos(a),origin['y']+nr*math.sin(a)])
        samples.append(dict(time_s=t,gt=[gt.x,gt.y,gt.theta],gt_velocity=list(gv),delivered=events,offline_annotations=notes,raw_lidar=raw,observation_geometry=geo))
    return dict(samples=samples,initial_velocity=list(state_at(physical,0.)[1]),fault_timeline=inj.manifest(),landmark_spec=lm,environment=basis['environment'],track_A='Actual wall ray-casting geometry only',track_B='Wall-occluded known-ID synthetic observations; no features from raw rays')
