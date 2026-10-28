"""Matched cached physical trajectories and spawn-safe IMU-only workers."""
import csv
import gzip
import hashlib
import json
import math
import time
from pathlib import Path
from dataclasses import asdict,replace
from functools import lru_cache
import numpy as np
from simulator.physical_imu import IMUConfig,PhysicalIMU,rotate
from simulator.physical_encoder import integrate
from simulator.robot import Pose

DATA=Path('results/data');FIG=Path('results/figures')
SEEDS=[101,102,103,104,105]
TRAJECTORIES=['stationary','straight','arc','spin','square','curved','long','slip']
def dump(path,obj):
    Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=True,allow_nan=False)+'\n',encoding='utf-8')
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def profiles():
    base=IMUConfig();out=[]
    def add(name,exp,stochastic=False,**kw):out.append(dict(name=name,experiment_id=exp,stochastic=stochastic,imu=asdict(replace(base,**kw))))
    add('ideal','9.1')
    for x in [.005,.02,.08]:add('gyro_noise_'+str(x),'9.2',True,gyro_noise_std_rad_s=x)
    for x in [.02,.1,.4]:add('accel_noise_'+str(x),'9.3',True,accel_noise_std_m_s2=x)
    add('gyro_bias_positive','9.4',gyro_bias_rad_s=.01)
    add('gyro_bias_negative','9.4',gyro_bias_rad_s=-.01)
    add('accel_bias','9.5',accel_bias_x_m_s2=.02,accel_bias_y_m_s2=-.01)
    add('gyro_rw','9.6',True,gyro_rw_rad_s_sqrt_s=.002)
    add('accel_rw','9.7',True,accel_rw_m_s2_sqrt_s=.005)
    add('combined','9.8',True,gyro_noise_std_rad_s=.02,accel_noise_std_m_s2=.1,gyro_bias_rad_s=.01,accel_bias_x_m_s2=.02,gyro_rw_rad_s_sqrt_s=.002,accel_rw_m_s2_sqrt_s=.005)
    for hz in [5.,20.,100.]:add('rate_'+str(int(hz)),'9.9',rate_hz=hz)
    add('dropout','9.10',True,dropout_probability=.2)
    add('temporary_failure','9.11',failure_start_s=5.,failure_end_s=10.)
    add('full_failure','9.12',failure_start_s=0.,failure_end_s=1e9)
    add('time_varying_bias','9.13',gyro_bias_slope_rad_s2=.0002,accel_bias_slope_m_s3=.0005)
    add('mount_yaw','9.16',mounting_yaw_rad=math.pi/3)
    add('mount_offset','9.16',mounting_yaw_rad=math.pi/3,offset_x_m=.2,offset_y_m=.1)
    add('quantized','9.1',gyro_quantum_rad_s=.002,accel_quantum_m_s2=.01)
    return out

def cache_trajectories(tag):
    """Reuse actual immutable Stage9 ground-contact/encoder traces, not commands."""
    m=load(DATA/'stage_9_manifest_20261024_213908_410193.json');out={}
    for name in TRAJECTORIES:
        source_name='curved' if name=='slip' else 'straight' if name=='stationary' else name
        cfg='intermittent_severe' if name=='slip' else 'clean_high'
        entry=next(e for e in m['entries'] if e['track']=='A' and e['trajectory']==source_name and e['configuration']['name']==cfg)
        meta=load(entry['artifact'])
        with gzip.open(meta['physical_path'],'rt',encoding='utf-8') as f:b=json.load(f)
        rows=b['rows']
        if name=='stationary':
            rows=[dict(r,gt_x=2.,gt_y=2.,gt_theta=0.,true_ds_m=0.,true_dtheta_rad=0.,odometry_x=2.,odometry_y=2.,odometry_theta=0.) for r in rows]
        payload=dict(name=name,source=meta['physical_path'],source_sha256=sha(meta['physical_path']),dt=.1,rows=rows,
            acceleration_model='Interval-mean WORLD acceleration from endpoint actual body-center velocities; offset point uses endpoint omega cross r. ZOH Stage9 velocities may jump: impulses are integrated over exposure. No invented instantaneous acceleration at jumps.')
        path=DATA/f'stage10_truth_{name}_{tag}.json.gz'
        with gzip.open(path,'wt',encoding='utf-8') as f:json.dump(payload,f,allow_nan=False)
        out[name]=dict(path=str(path),sha256=sha(path))
    return out

@lru_cache(maxsize=8)
def truth(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:b=json.load(f)
    rows=b['rows'];dt=b['dt'];n=len(rows)
    b['duration']=n*dt;b['poses']=[Pose(2,2,0)]+[Pose(r['gt_x'],r['gt_y'],r['gt_theta']) for r in rows]
    b['speeds']=[(r['true_ds_m']/dt,r['true_dtheta_rad']/dt) for r in rows]
    return b

def state_at(b,t):
    dt=b['dt'];u=max(0.,min(t,b['duration']))/dt
    nearest=round(u)
    if abs(u-nearest)<1e-9:u=float(nearest)
    k=min(int(u),len(b['rows'])-1);frac=u-k
    v,w=b['speeds'][k];p=integrate(b['poses'][k],v*frac*dt,w*frac*dt)
    vel=rotate(v,0,p.theta)
    # Unwrapped ground heading for exact average gyro, including 2pi turns.
    return p,vel,w,k,frac

@lru_cache(maxsize=32)
def exposures(path,rate,ox,oy):
    b=truth(path);T=b['duration'];times=np.arange(1,int(round(T*rate))+1,dtype=float)/rate
    if len(times)==0 or abs(times[-1]-T)>1e-8:raise ValueError('duration must match integer exposure count')
    poses=b['poses'];increments=np.array([r['true_dtheta_rad'] for r in b['rows']]);angles=np.r_[0.,np.cumsum(increments)]
    out=[];t0=0.;p0,v0,w0,k0,f0=state_at(b,0.)
    def point_velocity(p,v,w):
        r=rotate(ox,oy,p.theta);return (v[0]-w*r[1],v[1]+w*r[0])
    for t in times:
        p1,v1,w1,k1,f1=state_at(b,float(t));pm,vm,wm,km,fm=state_at(b,(t+t0)/2)
        a0=angles[k0]+f0*increments[k0];a1=angles[k1]+f1*increments[k1];amid=angles[km]+fm*increments[km]
        dt=t-t0;vpoint0=point_velocity(p0,v0,w0);vpoint1=point_velocity(p1,v1,w1)
        accel=((v1[0]-v0[0])/dt,(v1[1]-v0[1])/dt)
        offset=((vpoint1[0]-vpoint0[0])/dt-accel[0],(vpoint1[1]-vpoint0[1])/dt-accel[1])
        # Estimator rotation midpoint is mean endpoint heading, not truth midpoint.
        # For intervals crossing command changes, their difference is integration error.
        out.append((float(t),float(dt),amid,(a1-a0)/dt,accel,offset,p1,v1,k1,a1))
        t0=float(t);p0,v0,w0,k0,f0=p1,v1,w1,k1,f1
    return out

def worker(task):
    started=time.perf_counter();cfg=IMUConfig(**task['configuration']['imu']);sensor=PhysicalIMU(cfg,task['seed'] or 0)
    b=truth(task['truth_path']);initial=state_at(b,0.);vx,vy=initial[1];px=py=2.;heading=0.
    held=[0.,0.,0.];previous_w=0.;hist=[];recovery=0;previous_valid=True;valid_errors=[]
    for t,dt,tm,wt,aw,offset,gt,gv,k,angle in exposures(task['truth_path'],cfg.rate_hz,cfg.offset_x_m,cfg.offset_y_m):
        z=sensor.measure(t,dt,tm,wt,aw,offset)
        if z['available']:
            held=[z['gyro_rad_s'],z['ax_m_s2'],z['ay_m_s2']]
            valid_errors.append([held[0]-wt,held[1]-z['true_ax_m_s2'],held[2]-z['true_ay_m_s2']])
            if not previous_valid:recovery+=1
        # Explicit causal ZOH missing-data fallback; before first valid sample use zero.
        w,ax,ay=held;mid=heading+w*dt/2
        ax,ay=rotate(ax,ay,cfg.mounting_yaw_rad)
        # Known mounting geometry correction, alpha from causal gyro difference.
        alpha=(w-previous_w)/dt if hist else 0.
        ax-= -alpha*cfg.offset_y_m-w*w*cfg.offset_x_m
        ay-= alpha*cfg.offset_x_m-w*w*cfg.offset_y_m
        wx,wy=rotate(ax,ay,mid);oldvx,oldvy=vx,vy
        vx+=wx*dt;vy+=wy*dt;px+=(oldvx+vx)*dt/2;py+=(oldvy+vy)*dt/2;heading+=w*dt
        _,_,_,ek,ef=state_at(b,t)
        er=b['rows'][ek];ep=Pose(2,2,0) if ek==0 else Pose(b['rows'][ek-1]['odometry_x'],b['rows'][ek-1]['odometry_y'],b['rows'][ek-1]['odometry_theta'])
        ep=integrate(ep,er['encoder_ds_m']*ef,er['encoder_dtheta_rad']*ef)
        row=dict(z,gt_x=gt.x,gt_y=gt.y,gt_heading_rad=angle,gt_vx=gv[0],gt_vy=gv[1],
            world_ax=aw[0],world_ay=aw[1],offset_world_ax=offset[0],offset_world_ay=offset[1],
            imu_x=px,imu_y=py,imu_heading_rad=heading,imu_vx=vx,imu_vy=vy,
            heading_error_rad=heading-angle,position_error_m=math.hypot(px-gt.x,py-gt.y),velocity_error_m_s=math.hypot(vx-gv[0],vy-gv[1]),
            encoder_x=ep.x,encoder_y=ep.y,encoder_heading_rad=ep.theta,
            encoder_omega_rad_s=b['rows'][k]['encoder_dtheta_rad']/.1,
            applied_gyro_rad_s=w,applied_ax_sensor=held[1],applied_ay_sensor=held[2])
        row['encoder_imu_omega_difference_rad_s']=row['encoder_omega_rad_s']-held[0] if z['available'] else None
        assert all(math.isfinite(v) for v in row.values() if isinstance(v,(float,int))), 'nonfinite IMU integration'
        hist.append(row);previous_w=w;previous_valid=z['available']
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in hist])))
    err=np.array(valid_errors) if valid_errors else None
    valid=sum(r['available'] for r in hist);T=b['duration']
    metrics=dict(heading_rmse_rad=rms('heading_error_rad'),final_heading_error_rad=hist[-1]['heading_error_rad'],
        heading_drift_rate_rad_s=hist[-1]['heading_error_rad']/T,velocity_rmse_m_s=rms('velocity_error_m_s'),position_rmse_m=rms('position_error_m'),
        final_position_error_m=hist[-1]['position_error_m'],availability=valid/len(hist),dropout_fraction=1-valid/len(hist),sample_count=len(hist),valid_count=valid,
        recovery_transition_count=recovery,gyro_error_rmse_rad_s=float(np.sqrt(np.mean(err[:,0]**2))) if valid else None,
        ax_error_rmse_m_s2=float(np.sqrt(np.mean(err[:,1]**2))) if valid else None,ay_error_rmse_m_s2=float(np.sqrt(np.mean(err[:,2]**2))) if valid else None,
        encoder_imu_omega_rmse_rad_s=float(np.sqrt(np.mean([r['encoder_imu_omega_difference_rad_s']**2 for r in hist if r['available']]))) if valid else None,
        final_gyro_bias_rad_s=hist[-1]['gyro_bias_rad_s'],final_ax_bias_m_s2=hist[-1]['ax_bias_m_s2'],final_ay_bias_m_s2=hist[-1]['ay_bias_m_s2'],duration_s=T)
    metrics['computation_runtime_s']=time.perf_counter()-started
    if task.get('probe'):return metrics
    csvpath=DATA/(task['run_id']+'.csv');metapath=DATA/(task['run_id']+'.json')
    with csvpath.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(hist[0]));writer.writeheader();writer.writerows(hist)
    meta=dict(task,metrics=metrics,csv=str(csvpath),csv_sha256=sha(csvpath),validation='PASS',
        initial_state='Known actual initial position, heading and velocity; no later GT correction.',
        missing_policy='Causal zero-order hold of last valid sensor reading; zero before first valid. Restoration resumes measurements, does not reset integrated errors.',
        bias_estimation_error=None,bias_estimation_null_reason='No bias estimator or fusion implemented.',
        offset_correction='Known geometry; tangential alpha estimated by causal gyro differencing, centripetal omega squared. Approximate for finite exposures and discontinuities.')
    dump(metapath,meta);return str(metapath)
