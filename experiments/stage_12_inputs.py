"""Matched actual wheel-ground histories and timestamped degraded sensors."""
from dataclasses import asdict
import copy
import gzip
import hashlib
import json
import math
from pathlib import Path
from simulator.physical_encoder import EncoderConfig,PhysicalEncoder
from simulator.combined_sensor_failures import FaultInjector,scenarios
from simulator.fusion_observations import packets,configurations as fusion_configurations
from experiments.stage_9_engine import commands
from experiments.stage_10_engine import DATA,dump,sha

def gzwrite(path,data):
    with gzip.open(path,'wt',encoding='utf-8') as f:json.dump(data,f,allow_nan=False)
def gzread(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)
def physics_cache(tag):
    result={};built={}
    for case in scenarios():
        slips=[{k:f[k] for k in ['sensor','start_s','end_s','magnitude']} for f in case['faults'] if f['kind']=='slip']
        key=hashlib.sha256(json.dumps([case['trajectory'],slips],sort_keys=True).encode()).hexdigest()[:20]
        if key not in built:
            p=DATA/f'stage12_physical_{key}_{tag}.json.gz';cfg=EncoderConfig();bot=PhysicalEncoder(cfg,0);inj=FaultInjector(case['faults'],0);rows=[]
            for i,(v,w) in enumerate(commands(case['trajectory'])):
                start=round(i*.1,8);z=bot.step(v,w,.1,inj.physical_slip(start,'left'),inj.physical_slip(start,'right'));gt=z.pop('gt');od=z.pop('odometry')
                rows.append(dict(time_s=round(start+.1,8),gt_x=gt['x'],gt_y=gt['y'],gt_theta=gt['theta'],odometry_x=od['x'],odometry_y=od['y'],odometry_theta=od['theta'],**z))
            gzwrite(p,dict(name=case['trajectory'],dt=.1,source=str(p),configuration=dict(encoder=asdict(cfg)),rows=rows,physical_slip_schedule=slips,model='Existing PhysicalEncoder shaft/ground model; faults on pulses/IMU/landmarks do not affect actual motion.'))
            built[key]=dict(path=str(p),sha256=sha(p))
        result[case['name']]=built[key]
    return result

def runtime_view(event):
    """Whitelist: never expose evaluation truth/fault IDs/references to filters."""
    keys=['sensor','event_id','acquisition_s','delivery_s','exposure_s','available','accepted','value','covariance','gyro_available','accel_available','delta_counts_left','delta_counts_right','decoded_ds_m','decoded_dtheta_rad']
    return {k:event[k] for k in keys if k in event}

def build(task):
    nominal=copy.deepcopy(fusion_configurations()[0]);nominal['name']=task['scenario']['name']
    base=packets(dict(task,configuration=nominal));inj=FaultInjector(task['scenario']['faults'],task['seed']);stage=[]
    for sample in base['samples']:
        s=dict(sample);offline={};events=[]
        for original in sample['delivered']:
            e=copy.deepcopy(original);t=e['acquisition_s'];note=dict(reference_value=original['value'])
            if e['sensor']=='encoder':
                values=[];valid=[];labels=[]
                for side in ['left','right']:
                    v,ok,label=inj.apply('encoder_'+side,e['delta_counts_'+side],t,'counts');values.append(int(round(v)));valid.append(ok);labels.append(label)
                l,r=[n*2*math.pi/4096*.05 for n in values];ds=(l+r)/2;da=(r-l)/.3
                e.update(delta_counts_left=values[0],delta_counts_right=values[1],decoded_ds_m=ds,decoded_dtheta_rad=da,value=[ds/e['exposure_s'],da/e['exposure_s']],available=all(valid))
                physical=inj.encoder_model_faults(t,e['exposure_s']);note.update(encoder_unreliable=bool(physical or any(x['corrupted'] for x in labels)),physical_model_fault_ids=physical,labels=labels)
            elif e['sensor']=='imu':
                data=[];valid=[];labels=[]
                for sensor,v in zip(['gyro','accel_x','accel_y'],e['value']):
                    new,ok,label=inj.apply(sensor,v,t,sensor);data.append(new if ok else None);valid.append(ok);labels.append(label)
                e.update(value=data,gyro_available=valid[0],accel_available=all(valid[1:]),available=any(valid))
                note.update(gyro_unreliable=labels[0]['corrupted'],accel_unreliable=any(x['corrupted'] for x in labels[1:]),labels=labels)
            else:
                obs=[];labels={};invalid=[]
                for z in e['value']:
                    nr,ok,label=inj.apply('landmark',z['range_m'],t,'range_'+str(z['id']));labels[str(z['id'])]=label
                    if not ok:e['available']=False
                    if nr>0:obs.append(dict(z,range_m=nr))
                    else:invalid.append(dict(z,range_m=nr,status='INVALID_NONPOSITIVE_RANGE'))
                # Empty packets still obey sensor dropout/failure timing.
                if not e['value']:
                    _,ok,_=inj.apply('landmark',1.,t,'availability_only');e['available']=ok
                e['value']=obs;note.update(landmark_labels=labels,invalid_observations=invalid)
            e['accepted']=e['available'] and abs(e['acquisition_s']-s['time_s'])<1e-8
            offline[str(e['event_id'])]=note;events.append(runtime_view(e))
        raw=copy.deepcopy(sample['raw_lidar'])
        for packet in raw or []:
            for ray in packet['rays']:
                if ray['range_m'] is None:continue
                nr,ok,label=inj.apply('raw_lidar',ray['range_m'],s['time_s'],packet['sensor_id']+'_beam_'+str(ray['beam_index']))
                ray['offline_fault_annotation']=label
                if not ok or nr<=0:
                    ray.update(range_m=None,endpoint_world=None,endpoint_sensor=None,endpoint_robot=None,status='DROPOUT_OR_FAILURE' if not ok else 'INVALID_RANGE')
                else:
                    origin=packet['sensor_pose_world'];a=ray['reported_angle_sensor_rad'];angle=origin['theta']+a;ray['range_m']=nr;ray['endpoint_sensor']=[nr*math.cos(a),nr*math.sin(a)]
                    yaw=packet['mount_yaw_rad'];ox,oy=packet['sensor_origin_robot'];sx,sy=ray['endpoint_sensor'];ray['endpoint_robot']=[ox+math.cos(yaw)*sx-math.sin(yaw)*sy,oy+math.sin(yaw)*sx+math.cos(yaw)*sy]
                    ray['endpoint_world']=[origin['x']+nr*math.cos(angle),origin['y']+nr*math.sin(angle)]
        s.update(delivered=events,offline_annotations=offline,raw_lidar=raw);stage.append(s)
    return dict(samples=stage,initial_velocity=base['initial_velocity'],fault_timeline=inj.manifest(),track_A='Actual two-unit raw ray diagnostics, independent from landmark localization',track_B='Same corrupted physical counts/IMU+known-ID landmark events for all strategies',physical_source=task['truth_path'])
