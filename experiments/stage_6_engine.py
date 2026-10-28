"""Matched external inputs and timed corrected FastSLAM evaluations.

Raw wall-ray LiDAR is measured separately from the ideal-ID landmark sensor.
The range-noise sweep uses metres; landmark bearing noise stays 0.03 rad.
Roadmap pp.8-9/25-26 gives levels but no units/seeds: these are explicit choices.
"""
import csv
import hashlib
import json
import math
import random
import time
from dataclasses import asdict
from pathlib import Path
import numpy as np
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFSLAM, EKFConfig
from simulator.robot import Pose, Robot
from simulator.landmark_observations import Landmark, ObservationConfig, observe, wrap
from simulator.environment import Environment
from simulator.lidar import Lidar

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'results/data'
FIG=ROOT/'results/figures'
MARKS=[Landmark(1,3,7),Landmark(2,8,9),Landmark(3,13,4),Landmark(4,7,1)]
COUNTS=[10,25,50,100,250,500]
MOTION={'LOW':.02,'MEDIUM':.08,'HIGH':.15}
NOISE=[0.,.01,.05,.10,.20]
SEEDS=[101,102,103,104,105]


def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def relative(p):return str(p.relative_to(ROOT))


def dump(p,value,exclusive=False):
    with Path(p).open('x' if exclusive else 'w',encoding='utf-8') as f:
        json.dump(value,f,indent=2,allow_nan=False)


def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def environment():
    env=Environment(name='Stage 6 wall-ray evaluation world')
    env.add_boundary(-2,-2,20,16)
    env.add_rectangle(9,6,11,9)
    env.add_rectangle(1,10,3,12)
    return env


def make_inputs(seed,motion,sigma,laps=1,historical=False,steps=None):
    bot=Robot(Pose(2,2,0));odo=bot.pose
    # Historical Stage 5 interleaves motion/observation RNG; Stage 6 separates them.
    mr=random.Random(seed);orr=mr if historical else random.Random(seed+1000000)
    lr=random.Random(seed+2000000)
    cfg=ObservationConfig(10,1.5*math.pi,sigma,.03)
    lid=Lidar(1.5*math.pi,61,12);env=environment();samples=[];scan_errors=[]
    for k in range(steps or 116*laps):
        j=k%116
        if historical:
            v,w=(.55,0) if j<30 or j>=58 else (.45,math.pi/8)
        else:
            v,w=(.55,0) if j<30 or 58<=j<88 else (.45,math.pi/8 if j<58 else -math.pi/8)
        ds,dt=v*.1,w*.1;gt=bot.move(v,w,.1)
        md=ds+mr.gauss(0,abs(ds)*motion);mt=dt+mr.gauss(0,max(abs(dt),.01)*motion)
        odo=Pose(odo.x+md*math.cos(odo.theta),odo.y+md*math.sin(odo.theta),wrap(odo.theta+mt))
        obs=observe(gt,MARKS,cfg,orr)
        sample={'time_s':(k+1)*.1,'gt':asdict(gt),'odometry':asdict(odo),'v_m_s':v,'w_rad_s':w,'measured_ds_m':md,'measured_dtheta_rad':mt,'motion_ds_std_m':abs(ds)*motion,'motion_dtheta_std_rad':max(abs(dt),.01)*motion,'observations':[asdict(z) for z in obs]}
        if k%4==0 or k==(steps or 116*laps)-1:
            scan=lid.scan(gt,env);rays=[]
            for angle,true in zip(scan.angles,scan.ranges):
                if true is None:rays.append({'angle_rad':angle,'true_range_m':None,'measured_range_m':None});continue
                measured=true+lr.gauss(0,sigma)
                scan_errors.append(measured-true)
                rays.append({'angle_rad':angle,'true_range_m':true,'measured_range_m':measured})
            sample['lidar_rays']=rays
        samples.append(sample)
    return {'seed':seed,'motion_relative_std':motion,'landmark_range_noise_std_m':sigma,'landmark_bearing_noise_std_rad':.03,'raw_lidar_noise_std_m':sigma,'raw_lidar_role':'Separate wall-ray Gaussian-range evaluation and GIF layer; NOT fed to landmark FastSLAM; no feature extraction','raw_lidar_range_error_rmse_m':float(np.sqrt(np.mean(np.square(scan_errors)))),'raw_lidar_valid_returns':len(scan_errors),'world':{'walls':env.walls},'historical_route':historical,'samples':samples}


def weighted_map(fs):
    result={}
    for mark in MARKS:
        ps=[p for p in fs.particles if mark.id in p.landmarks]
        if not ps:continue
        weights=np.array([p.weight for p in ps]);weights/=weights.sum()
        means=np.array([p.landmarks[mark.id][0] for p in ps]);mu=weights@means;d=means-mu
        within=sum(w*p.landmarks[mark.id][1] for w,p in zip(weights,ps))
        cov=within+(d.T*weights)@d;err=mu-np.array([mark.x,mark.y])
        result[str(mark.id)]={'mean':mu.tolist(),'covariance':cov.tolist(),'error_m':float(np.linalg.norm(err)),'mahalanobis_squared':float(err@np.linalg.solve(cov,err)) if np.linalg.eigvalsh(cov).min()>0 else None}
    return result


def evaluate(spec,inputs,run_id,full_history=False):
    from simulator.landmark_observations import LandmarkObservation
    initial=Pose(2,2,0);sigma=spec['observation_std_m'];floor=max(sigma,1e-6)
    fs=FastSLAM(initial,spec['particle_count'],spec['seed']+100,motion_std=spec['proposal_motion_std'],range_std=floor,bearing_std=.03,threshold=spec['threshold'])
    ek=EKFSLAM(initial,EKFConfig(.004,.004,floor,.03))
    rows=[];snapshots=[];timings={'prediction_runtime_s':0.,'update_runtime_s':0.,'resampling_runtime_s':0.,'estimation_runtime_s':0.};ektime=0.
    for k,s in enumerate(inputs['samples']):
        ds,dt=s['measured_ds_m'],s['measured_dtheta_rad'];obs=[LandmarkObservation(**z) for z in s['observations']]
        start=time.perf_counter_ns();ek.predict(ds,dt)
        for z in obs:ek.update(z)
        ekpose=ek.pose();ektime+=(time.perf_counter_ns()-start)*1e-9
        start=time.perf_counter_ns();fs.predict(ds,dt);timings['prediction_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        start=time.perf_counter_ns();fs.update(obs);timings['update_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        pre=fs.neff();weights=np.array([p.weight for p in fs.particles]);xy=np.array([[p.pose.x,p.pose.y] for p in fs.particles]);mu=weights@xy;spread=float(np.sqrt(np.sum(weights*np.sum((xy-mu)**2,axis=1))))
        snapshot_needed=(full_history and 'lidar_rays' in s) or k in {0,29,57,87,len(inputs['samples'])-1}
        if snapshot_needed:
            snapshots.append({'step':k,'phase':'after_update_before_resampling','particles':[{'x':p.pose.x,'y':p.pose.y,'theta':p.pose.theta,'weight':p.weight} for p in fs.particles],'map':weighted_map(fs),'weights':weights.tolist()})
        start=time.perf_counter_ns();fp=fs.estimate_pose();timings['estimation_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        if k==len(inputs['samples'])-1:final_map=weighted_map(fs)
        start=time.perf_counter_ns();resampled=fs.resample();timings['resampling_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        if spec['kind']=='corrected_stage5':
            start=time.perf_counter_ns();fp=fs.estimate_pose();timings['estimation_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        assert fs.finite() and ek.finite()
        assert abs(sum(p.weight for p in fs.particles)-1)<1e-10
        diversity=len({(p.pose.x,p.pose.y,p.pose.theta) for p in fs.particles})/spec['particle_count']
        gt=s['gt'];err=lambda pose:math.hypot(pose.x-gt['x'],pose.y-gt['y'])
        row={'time_s':s['time_s'],'gt_x':gt['x'],'gt_y':gt['y'],'gt_theta':gt['theta'],'odo_x':s['odometry']['x'],'odo_y':s['odometry']['y'],'ekf_x':ekpose.x,'ekf_y':ekpose.y,'fastslam_x':fp.x,'fastslam_y':fp.y,'fastslam_theta':fp.theta,'odo_error_m':err(Pose(**s['odometry'])),'ekf_error_m':err(ekpose),'fastslam_error_m':err(fp),'heading_error_rad':wrap(fp.theta-gt['theta']),'ekf_heading_error_rad':wrap(ekpose.theta-gt['theta']),'odometry_heading_error_rad':wrap(s['odometry']['theta']-gt['theta']),'pre_neff':pre,'post_neff':fs.neff(),'resampled':int(resampled),'particle_diversity_fraction':diversity,'particle_rms_spread_m':spread,'max_weight_before_resampling':float(weights.max()),'observation_count':len(obs),'observed_landmark_ids':' '.join(str(z.id) for z in obs)}
        rows.append(row)
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in rows])))
    metrics={'localization_rmse_m':rms('fastslam_error_m'),'heading_rmse_rad':rms('heading_error_rad'),'odometry_rmse_m':rms('odo_error_m'),'ekf_rmse_m':rms('ekf_error_m'),'ekf_heading_rmse_rad':rms('ekf_heading_error_rad'),'odometry_heading_rmse_rad':rms('odometry_heading_error_rad'),'final_pose_error_m':rows[-1]['fastslam_error_m'],'final_heading_error_rad':abs(rows[-1]['heading_error_rad']),'landmark_map_rmse_m':float(np.sqrt(np.mean([m['error_m']**2 for m in final_map.values()]))) if final_map else None,'map_coverage':len(final_map)/len(MARKS),'mean_ess':float(np.mean([r['pre_neff'] for r in rows])),'min_ess':min(r['pre_neff'] for r in rows),'mean_normalized_ess':float(np.mean([r['pre_neff']/spec['particle_count'] for r in rows])),'resampling_count':fs.resamples,'mean_particle_diversity':float(np.mean([r['particle_diversity_fraction'] for r in rows])),'final_particle_diversity':rows[-1]['particle_diversity_fraction'],'mean_particle_spread_m':float(np.mean([r['particle_rms_spread_m'] for r in rows])),'ellipse_inside_count':sum(m['mahalanobis_squared'] is not None and m['mahalanobis_squared']<=5.991 for m in final_map.values()),'landmark_count':len(final_map),'ekf_total_runtime_s':ektime,**timings,'total_computation_runtime_s':sum(timings.values()),'step_count':len(rows),'simulated_duration_s':len(rows)*.1,'raw_lidar_range_error_rmse_m':inputs['raw_lidar_range_error_rmse_m']}
    for key in ['prediction','update','resampling']:
        metrics[f'mean_step_{key}_runtime_s']=metrics[f'{key}_runtime_s']/len(rows)
    metrics['mean_step_total_runtime_s']=metrics['total_computation_runtime_s']/len(rows)
    csvpath=DATA/f'{run_id}.csv';jsonpath=DATA/f'{run_id}.json';historypath=DATA/f'{run_id}_history.json'
    with csvpath.open('x',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    dump(historypath,{'input_path':spec['input_path'],'snapshots':snapshots},True)
    meta={'run_id':run_id,'specification':spec,'metrics':metrics,'final_map':final_map,'csv':relative(csvpath),'history':relative(historypath),'validation_status':'PASS','input_sha256':digest(inputs),'algorithm_version':'corrected_gaussian_jacobian_v1','zero_noise_policy':'Injected zero remains zero; both filters assume minimum range std 1e-6 m to avoid a singular Gaussian density','timing_scope':'perf_counter_ns around algorithm prediction/update/resampling/pose-estimation only; excludes diagnostics, data generation, plots and IO; serial unprofiled CPU wall time'}
    dump(jsonpath,meta,True)
    return relative(jsonpath)
