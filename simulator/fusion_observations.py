"""Timestamped matched physical IMU/count packets; raw rays remain separate."""
from dataclasses import replace
import gzip
import json
import math
from pathlib import Path
import random
from functools import lru_cache
import numpy as np
from simulator.physical_imu import PhysicalIMU,IMUConfig
from simulator.physical_encoder import seed_for
from simulator.landmark_observations import ObservationConfig,observe,LandmarkObservation
from simulator.robot import Pose
from simulator.environment import Environment
from simulator.multi_lidar import LidarUnit,scan_unit
from simulator.sensor_degradation import Degradation
from experiments.stage_6_engine import MARKS
from experiments.stage_10_engine import truth,state_at,exposures,load,dump,sha,DATA
from simulator.fusion_encoder_packets import pulse_packet

DT=.02
def configurations():
    rows=[]
    def add(name,exp,physical='clean_high',**kw):
        rows.append(dict(name=name,experiment_id=exp,physical=physical,imu_rate=50,encoder_rate=10,landmark_rate=5,gyro_bias=0.,accel_bias=0.,imu_dropout=0.,encoder_dropout=0.,landmark_dropout=0.,failed_sensor=None,delay_sensor=None,delay_s=0.,landmark_range_std=.05,**kw))
    add('nominal','10.1-10.5,10.21')
    # Merge overrides separately because defaults are explicit and auditable.
    cases=[('rates_low','10.6',dict(imu_rate=10,encoder_rate=5,landmark_rate=2)),('rates_high','10.6',dict(imu_rate=50,encoder_rate=25,landmark_rate=10)),
      ('imu_delay','10.7',dict(delay_sensor='imu',delay_s=.1)),('encoder_delay','10.7',dict(delay_sensor='encoder',delay_s=.04)),
      ('gyro_bias_positive','10.8',dict(gyro_bias=.02)),('gyro_bias_negative','10.8',dict(gyro_bias=-.02)),('accel_bias','10.9',dict(accel_bias=.05)),
      ('encoder_calibration','10.10',dict(physical='radius_left_over')),('symmetric_slip','10.11',dict(physical='symmetric_0.2')),('left_slip','10.12',dict(physical='left_slip')),('right_slip','10.13',dict(physical='right_slip')),
      ('intermittent_slip','10.14',dict(physical='intermittent_severe')),('severe_slip','10.14',dict(physical='severe_symmetric')),
      ('imu_dropout','10.15',dict(imu_dropout=.3)),('encoder_dropout','10.16',dict(encoder_dropout=.3)),('landmark_dropout','10.17',dict(landmark_dropout=.4)),
      ('imu_failure','10.18',dict(failed_sensor='imu')),('encoder_failure','10.18',dict(failed_sensor='encoder')),('landmark_failure','10.18',dict(failed_sensor='landmark')),
      ('combined','10.19',dict(physical='combined',gyro_bias=.02,accel_bias=.05,landmark_dropout=.3,imu_dropout=.2)),('landmark_noisy','10.4',dict(landmark_range_std=.2))]
    for name,exp,kw in cases:
        add(name,exp);rows[-1].update(kw)
    return rows

def cache_truth(tag):
    m=load(DATA/'stage_9_manifest_20261024_213908_410193.json');out={}
    for physical in sorted({c['physical'] for c in configurations()}):
        for tr in ['curved','long']:
            e=next(e for e in m['entries'] if e['track']=='A' and e['configuration']['name']==physical and e['trajectory']==tr)
            meta=load(e['artifact'])
            with gzip.open(meta['physical_path'],'rt',encoding='utf-8') as f:b=json.load(f)
            payload=dict(name=tr,source=meta['physical_path'],source_sha256=sha(meta['physical_path']),dt=.1,rows=b['rows'])
            p=DATA/f'stage11_truth_{physical}_{tr}_{tag}.json.gz'
            with gzip.open(p,'wt',encoding='utf-8') as f:json.dump(payload,f,allow_nan=False)
            out[physical+'_'+tr]=dict(path=str(p),sha256=sha(p))
    return out

def availability(c,sensor,t,rng):
    if c['failed_sensor']==sensor and 5<=t<10:return False
    return rng.random()>=c[sensor+'_dropout']

def packets(task):
    c=task['configuration'];seed=task['seed'];b=truth(task['truth_path']);T=b['duration'];out=[]
    imu=PhysicalIMU(IMUConfig(rate_hz=c['imu_rate'],gyro_noise_std_rad_s=.01,accel_noise_std_m_s2=.05,gyro_bias_rad_s=c['gyro_bias'],accel_bias_x_m_s2=c['accel_bias']),seed)
    ie=iter(exposures(task['truth_path'],c['imu_rate'],0.,0.));nextimu=next(ie,None)
    rngs={name:random.Random(seed_for(seed,'stage11_'+name)) for name in ['imu','encoder','landmark','observations']}
    increments=np.array([r['encoder_dtheta_rad'] for r in b['rows']]);dist=np.array([r['encoder_ds_m'] for r in b['rows']]);cumw=np.r_[0.,np.cumsum(increments)];cumd=np.r_[0.,np.cumsum(dist)]
    def accum(t,arr,cum):
        u=t/.1;k=min(int(round(u)) if abs(u-round(u))<1e-8 else int(u),len(arr)-1);return cum[k]+(u-k)*arr[k]
    env=Environment();env.add_boundary(-12,-12,24,24);cfg=ObservationConfig(10,math.pi*1.5,.05,.03)
    rawunits=[LidarUnit('front',.25,0,0,math.pi,17,60),LidarUnit('rear',-.25,0,math.pi,math.pi,17,60)]
    queue=[];sequence=0
    for k in range(1,round(T/DT)+1):
        t=round(k*DT,8);gt,vel,w,idx,frac=state_at(b,t);events=[]
        if nextimu is not None and abs(nextimu[0]-t)<1e-7:
            tt,dd,tm,ww,aa,off,*_=nextimu;z=imu.measure(tt,dd,tm,ww,aa,off)
            events.append(dict(sensor='imu',acquisition_s=t,exposure_s=dd,available=availability(c,'imu',t,rngs['imu']),value=[z['gyro_rad_s'],z['ax_m_s2'],z['ay_m_s2']],bias=[z['gyro_bias_rad_s'],z['ax_bias_m_s2'],z['ay_bias_m_s2']],covariance=[.01**2,.05**2,.05**2]));nextimu=next(ie,None)
        if k%round(50/c['encoder_rate'])==0:
            dt=1/c['encoder_rate'];ds=accum(t,dist,cumd)-accum(t-dt,dist,cumd);da=accum(t,increments,cumw)-accum(t-dt,increments,cumw)
            event=dict(sensor='encoder',acquisition_s=t,exposure_s=dt,available=availability(c,'encoder',t,rngs['encoder']),covariance=[.03**2,.05**2])
            event.update(pulse_packet(b,t,dt));events.append(event)
        raw=None
        if k%round(50/c['landmark_rate'])==0:
            available=availability(c,'landmark',t,rngs['landmark']);obs=observe(gt,MARKS,replace(cfg,range_std_m=c['landmark_range_std']),rngs['observations'])
            obs=[z for z in obs if z.range_m>0]
            events.append(dict(sensor='landmark',acquisition_s=t,exposure_s=0.,available=available,value=[dict(id=z.id,range_m=z.range_m,bearing_rad=z.bearing_rad) for z in obs],covariance=[c['landmark_range_std']**2,.03**2]))
            # Track A raw geometry is never sent to localization estimators.
            units=[replace(u,degradation=Degradation(dropout_rate=c['landmark_dropout'],range_std_m=c['landmark_range_std'],failure_start_s=5. if c['failed_sensor']=='landmark' else None,failure_end_s=10. if c['failed_sensor']=='landmark' else None)) for u in rawunits]
            raw=[scan_unit(u,gt,env,t,seed,k) for u in units]
        for event in events:
            sequence+=1;event['event_id']=sequence;event['delivery_s']=round(t+(c['delay_s'] if c['delay_sensor']==event['sensor'] else 0.),8);queue.append(event)
        delivered=[e for e in queue if e['delivery_s']<=t+1e-9];queue=[e for e in queue if e['delivery_s']>t+1e-9]
        # No future truth values delivered; acquisition timestamp must match state
        # time exactly. Late packets rejected, never silently restamped.
        for e in delivered:e['accepted']=e['available'] and abs(e['acquisition_s']-t)<1e-8
        odopose=Pose(2,2,0) if idx==0 else Pose(b['rows'][idx-1]['odometry_x'],b['rows'][idx-1]['odometry_y'],b['rows'][idx-1]['odometry_theta'])
        from simulator.physical_encoder import integrate
        odopose=integrate(odopose,b['rows'][idx]['encoder_ds_m']*frac,b['rows'][idx]['encoder_dtheta_rad']*frac)
        out.append(dict(time_s=t,gt=[gt.x,gt.y,gt.theta],gt_velocity=list(vel),encoder_reference=[odopose.x,odopose.y,odopose.theta],delivered=delivered,raw_lidar=raw,
            slip_truth=[b['rows'][idx]['left_slip'],b['rows'][idx]['right_slip']]))
    return dict(samples=out,undelivered_end=len(queue),initial_velocity=list(state_at(b,0.)[1]),track_A='Physical IMU+counts+two raw ray-casting LiDAR diagnostics only',track_B='Same physical IMU/count events+synthetic known-ID observations; raw rays never assimilated')
