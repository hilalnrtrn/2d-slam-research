"""Nine matched estimators per saved sensor realization, independent workers."""
import csv
import gzip
import json
import math
import time
from pathlib import Path
import numpy as np
from algorithms.sensor_fusion import FusionEKF,FusionFastSLAM
from simulator.physical_encoder import integrate,seed_for
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation,wrap
from simulator.fusion_observations import packets,DT
from experiments.stage_6_engine import MARKS
from experiments.stage_10_engine import DATA,load,dump,sha

MODES={'encoder_only':(1,0,0),'imu_only':(0,1,0),'encoder_imu':(1,1,0),'encoder_landmarks':(1,0,1),'full_fusion':(1,1,1),'landmarks_only':(0,0,1),'imu_landmarks':(0,1,1),'PF_encoder_landmarks':(1,0,1),'PF_full_fusion':(1,1,1)}
def gzipwrite(path,data):
    with gzip.open(path,'wt',encoding='utf-8') as f:json.dump(data,f,allow_nan=False)

def local_motion(front,dt):
    th=front.x[2];c,s=math.cos(th),math.sin(th);J=np.zeros((3,len(front.x)));J[0,3:5]=[c*dt,s*dt];J[1,3:5]=[-s*dt,c*dt];J[2,5]=dt
    mean=J@front.x;C=J@front.P@J.T+np.diag([.01**2,.01**2,.02**2])*dt*dt
    return mean,C

def evaluate(task):
    started=time.perf_counter();bundle=packets(task);generation=time.perf_counter()-started;seed=task['seed'];c=task['configuration'];v0=bundle['initial_velocity']
    filters={n:FusionEKF(*v0) for n in MODES if n not in ['encoder_only','imu_only']}
    pfs={n:FusionFastSLAM(Pose(2,2,0),50,seed_for(seed,n),range_std=c['landmark_range_std'],bearing_std=.03) for n in MODES if n.startswith('PF')}
    encoder=Pose(2,2,0);inertial=Pose(2,2,0);iv=np.array(v0,dtype=float);held_accel=None;held_gyro=0.;ev=math.hypot(*v0);ew=0.
    histories={n:[] for n in MODES};frames=[];sensor_use={n:dict(imu=0,encoder=0,landmark=0) for n in MODES};runtimes={n:0. for n in MODES};event_counts={s:dict(delivered=0,accepted=0,unavailable=0,stale=0) for s in ['imu','encoder','landmark']};disagreements=[];last_imu=None;last_encoder=None
    sample_count=len(bundle['samples'])
    for k,sample in enumerate(bundle['samples']):
        t=sample['time_s'];gt=sample['gt'];events={e['sensor']:e for e in sample['delivered'] if e['accepted']}
        for e in sample['delivered']:
            counts=event_counts[e['sensor']];counts['delivered']+=1;counts['accepted']+=int(e['accepted']);counts['unavailable']+=int(not e['available']);counts['stale']+=int(e['available'] and not e['accepted'])
        tick=time.perf_counter();encoder=integrate(encoder,ev*DT,ew*DT);runtimes['encoder_only']+=time.perf_counter()-tick
        tick=time.perf_counter();oldtheta=inertial.theta;newtheta=wrap(oldtheta+held_gyro*DT)
        if held_accel is not None:
            ax,ay=held_accel;c0,s0=math.cos(oldtheta+held_gyro*DT/2),math.sin(oldtheta+held_gyro*DT/2);aw=np.array([c0*ax-s0*ay,s0*ax+c0*ay])
        else:aw=np.zeros(2)
        p=np.array([inertial.x,inertial.y])+iv*DT+.5*aw*DT*DT;iv+=aw*DT;inertial=Pose(*p,newtheta);runtimes['imu_only']+=time.perf_counter()-tick
        pre_ess={n:pf.neff() for n,pf in pfs.items()}
        capture=sample['raw_lidar'] is not None and (k//round(50/c['landmark_rate']))%max(1,sample_count//(24*round(50/c['landmark_rate'])))==0
        capture=capture or k==sample_count-1
        for name,f in filters.items():
            enc,imu,marks=MODES[name];tick=time.perf_counter();f.predict(DT,held_accel if imu else None,.05)
            if imu and 'imu' in events:f.gyro(events['imu']['value'][0]);sensor_use[name]['imu']+=1
            if enc and 'encoder' in events:f.encoder(*events['encoder']['value']);sensor_use[name]['encoder']+=1
            if name in pfs:
                mean,C=local_motion(f,DT);pfs[name].predict_local(mean,C)
            if marks and 'landmark' in events:
                obs=[LandmarkObservation(**z) for z in events['landmark']['value']]
                if name in pfs:
                    pfs[name].update(obs);pre_ess[name]=pfs[name].neff();pfs[name].resample()
                else:
                    for z in obs:f.landmark(z,c['landmark_range_std'],.03)
                sensor_use[name]['landmark']+=1
            runtimes[name]+=time.perf_counter()-tick
        if 'imu' in events:
            held_gyro,*held_accel=events['imu']['value'];last_imu=events['imu'];sensor_use['imu_only']['imu']+=1
        if 'encoder' in events:ev,ew=events['encoder']['value'];last_encoder=events['encoder'];sensor_use['encoder_only']['encoder']+=1
        # Disagreement only between same-end-time accepted data. Encoder exposure
        # is longer; diagnostic is explicitly multi-rate, not a detector.
        disagreement=None
        if 'encoder' in events and 'imu' in events:disagreement=ev*0+ew-held_gyro;disagreements.append(disagreement)
        snapshot={}
        for name in MODES:
            if name=='encoder_only':pose=encoder;cov=None
            elif name=='imu_only':pose=inertial;cov=None
            elif name in pfs:pose=pfs[name].estimate_pose();cov=None
            else:pose=Pose(*filters[name].x[:3]);cov=filters[name].P[:3,:3]
            err=math.hypot(pose.x-gt[0],pose.y-gt[1]);he=wrap(pose.theta-gt[2]);row=dict(time_s=t,gt_x=gt[0],gt_y=gt[1],gt_theta=gt[2],x=pose.x,y=pose.y,theta=pose.theta,position_error_m=err,heading_error_rad=he,
                imu_available=int('imu'in events),encoder_available=int('encoder'in events),landmark_available=int('landmark'in events),encoder_imu_disagreement_rad_s=disagreement,
                ess=pre_ess[name] if name in pfs else None,resamples=pfs[name].resamples if name in pfs else None,
                pose_cov_x=cov[0,0] if cov is not None else None,pose_cov_y=cov[1,1] if cov is not None else None,pose_cov_heading=cov[2,2] if cov is not None else None,
                gyro_bias_estimate=filters[name].x[6] if name in filters else None,accel_x_bias_estimate=filters[name].x[7] if name in filters else None)
            assert all(math.isfinite(v) for v in row.values() if isinstance(v,(float,np.floating))),name
            histories[name].append(row)
            if capture:
                if name in pfs:assert pfs[name].finite();maps={str(i):v.tolist() for i,v in pfs[name].estimate_map().items()}
                elif name in filters:assert filters[name].finite();maps={str(i):filters[name].x[j:j+2].tolist() for i,j in filters[name].ids.items()}
                else:maps={}
                snapshot[name]=dict(pose=[pose.x,pose.y,pose.theta],map=maps)
        if snapshot:frames.append(dict(time_s=t,gt=gt,estimates=snapshot,raw_lidar=sample['raw_lidar'],sensor_events=sample['delivered']))
    summary={};outputs=[]
    for name,h in histories.items():
        rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in h])))
        f=filters.get(name);pf=pfs.get(name);mapmeans=pf.estimate_map() if pf else {i:f.x[j:j+2] for i,j in f.ids.items()} if f else {}
        errors=[float(np.sum((mapmeans[z.id]-np.array([z.x,z.y]))**2)) for z in MARKS if z.id in mapmeans]
        recover=None;counter=0
        if c['failed_sensor']:
            for r in h:
                if r['time_s']<10:continue
                counter=counter+1 if r['position_error_m']<.5 else 0
                if counter>=10:recover=r['time_s']-10-9*DT;break
        diverged=any(all(q['position_error_m']>1 for q in h[j:j+10]) for j in range(len(h)-9))
        nis=[v/d for sensor,v,d in f.nis] if f else []
        cover=[]
        if f and not pf:
            for r in [h[-1]]:
                error=np.array([r['x']-r['gt_x'],r['y']-r['gt_y']]);cover.append(float(error@np.linalg.solve(f.P[:2,:2],error))<=5.991464547)
        metrics=dict(position_rmse_m=rms('position_error_m'),heading_rmse_rad=rms('heading_error_rad'),final_position_error_m=h[-1]['position_error_m'],final_heading_error_rad=h[-1]['heading_error_rad'],
            landmark_map_rmse_m=math.sqrt(statistics_mean(errors)) if errors else None,map_coverage=len(errors)/len(MARKS),diverged=int(diverged),recovery_latency_s=recover,
            recovery_censored=int(c['failed_sensor'] is not None and recover is None),runtime_s=runtimes[name],mean_ess=float(np.mean([r['ess'] for r in h])) if pf else None,resampling_count=pf.resamples if pf else None,
            mean_NIS_per_dimension=statistics_mean(nis) if nis else None,final_pose_inside95=int(cover[0]) if cover else None,
            encoder_imu_disagreement_rmse_rad_s=float(np.sqrt(np.mean(np.square(disagreements)))) if disagreements else None,**{'used_'+k:v for k,v in sensor_use[name].items()})
        if not task.get('probe'):
            p=DATA/f'{task["run_id"]}_{name}.csv'
            with p.open('w',newline='',encoding='utf-8') as file:
                w=csv.DictWriter(file,fieldnames=list(h[0]));w.writeheader();w.writerows(h)
            outputs.append(dict(mode=name,csv=str(p),csv_sha256=sha(p),metrics=metrics))
        else:outputs.append(dict(mode=name,metrics=metrics))
    meta=dict(task,estimators=outputs,sensor_counts=event_counts,sample_count=sample_count,sensor_generation_runtime_s=generation,
        track_A=dict(raw_scans=sum(bool(s['raw_lidar']) for s in bundle['samples']),raw_packets=sum(len(s['raw_lidar'] or []) for s in bundle['samples']),not_assimilated=True),
        numerical_status='PASS',covariance_status='finite symmetric PSD checked at24frames and final',sensor_input_fingerprint=None)
    if task.get('probe'):return meta
    historypath=DATA/f'{task["run_id"]}_sensors.json.gz';gzipwrite(historypath,bundle);framepath=DATA/f'{task["run_id"]}_frames.json.gz';gzipwrite(framepath,frames)
    meta.update(sensor_history=str(historypath),sensor_input_fingerprint=sha(historypath),frames=str(framepath));p=DATA/f'{task["run_id"]}.json';dump(p,meta);return str(p)

def statistics_mean(values):return sum(values)/len(values)
