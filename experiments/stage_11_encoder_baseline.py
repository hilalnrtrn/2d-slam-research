"""Exact received-count odometry, causal interpolation, saved-data supplement.

No estimator/sensor rerun. At each accepted count packet integrate that packet's
decoded increment once. Between packets extrapolate using last received rate.
Dropped DELTA packets are not retrospectively reconstructed from truth.
"""
import csv
import math
from pathlib import Path
import numpy as np
from simulator.physical_encoder import integrate
from simulator.robot import Pose
from simulator.landmark_observations import wrap
from experiments.stage_10_engine import DATA,dump,sha,load
from experiments.stage_11_visualization import readgzip
from experiments.stage_11_engine import gzipwrite

def augment(a):
    path=DATA/(a['run_id']+'_encoder_counts_exact.json')
    if path.exists():
        supplemental=load(path);a=dict(a,estimators=a['estimators']+[supplemental['estimator']],frames=supplemental['frames']);return a
    b=readgzip(a['sensor_history']);anchor=Pose(2,2,0);last=0.;v=math.hypot(*b['initial_velocity']);w=0.;h=[];used=0
    import time
    start=time.perf_counter()
    for s in b['samples']:
        t=s['time_s'];event=next((e for e in s['delivered'] if e['sensor']=='encoder' and e['accepted']),None)
        if event is not None:
            anchor=integrate(anchor,event['decoded_ds_m'],event['decoded_dtheta_rad']);last=t;v,w=event['value'];used+=1
        pose=integrate(anchor,v*(t-last),w*(t-last));gt=s['gt'];flags={e['sensor'] for e in s['delivered'] if e['accepted']}
        h.append(dict(time_s=t,gt_x=gt[0],gt_y=gt[1],gt_theta=gt[2],x=pose.x,y=pose.y,theta=pose.theta,
            position_error_m=math.hypot(pose.x-gt[0],pose.y-gt[1]),heading_error_rad=wrap(pose.theta-gt[2]),
            imu_available=int('imu'in flags),encoder_available=int('encoder'in flags),landmark_available=int('landmark'in flags),ess=None))
    runtime=time.perf_counter()-start;rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in h])))
    # Match metric schema of original modes, with unavailable diagnostics null.
    metrics={k:None for k in a['estimators'][0]['metrics']}
    metrics.update(position_rmse_m=rms('position_error_m'),heading_rmse_rad=rms('heading_error_rad'),final_position_error_m=h[-1]['position_error_m'],final_heading_error_rad=h[-1]['heading_error_rad'],map_coverage=0.,
        diverged=int(any(all(q['position_error_m']>1 for q in h[j:j+10]) for j in range(len(h)-9))),runtime_s=runtime,used_encoder=used,used_imu=0,used_landmark=0)
    recover=None;counter=0
    if a['configuration']['failed_sensor']:
        for z in h:
            if z['time_s']<10:continue
            counter=counter+1 if z['position_error_m']<.5 else 0
            if counter>=10:recover=max(0.,z['time_s']-10-.18);break
    metrics['recovery_latency_s']=recover;metrics['recovery_censored']=int(a['configuration']['failed_sensor'] is not None and recover is None)
    csvpath=DATA/(a['run_id']+'_encoder_counts_exact.csv')
    with csvpath.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(h[0]));writer.writeheader();writer.writerows(h)
    frames=readgzip(a['frames'])
    for f in frames:
        row=h[round(f['time_s']/.02)-1];f['estimates']['encoder_counts_exact']=dict(pose=[row['x'],row['y'],row['theta']],map={})
    framepath=DATA/(a['run_id']+'_frames_count_reference.json.gz');gzipwrite(framepath,frames)
    est=dict(mode='encoder_counts_exact',csv=str(csvpath),csv_sha256=sha(csvpath),metrics=metrics)
    dump(path,dict(source_run_id=a['run_id'],source_sensor_history=a['sensor_history'],estimator=est,frames=str(framepath),definition=__doc__))
    return dict(a,estimators=a['estimators']+[est],frames=str(framepath))
