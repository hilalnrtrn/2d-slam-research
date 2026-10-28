"""Cached physical inputs and spawn-safe encoder-driven SLAM workers."""
import csv
import math
import time
from dataclasses import asdict,replace
from functools import lru_cache
import random
import numpy as np
from simulator.physical_encoder import EncoderConfig,PhysicalEncoder,SlipProfile,integrate,seed_for
from simulator.robot import Pose
from simulator.encoder import IncrementalMotionSensor,MotionNoiseConfig
from simulator.landmark_observations import ObservationConfig,LandmarkObservation,observe,wrap
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFSLAM,EKFConfig
from experiments.stage_6_engine import ROOT,DATA,FIG,MARKS,SEEDS,digest,dump,relative,weighted_map
from experiments.stage_7_engine import write_gzip,read_gzip

DT=.1
TRAJECTORIES=['straight','arc','spin','square','curved','long','slow']


def configurations():
    rows=[];base=EncoderConfig()
    def add(name,family,experiment,cfg=None,slip=None,stochastic=False):
        rows.append({'name':name,'family':family,'experiment_id':experiment,'encoder':asdict(cfg or base),
            'slip':slip or {'kind':'constant','left':0.,'right':0.},'physical_stochastic':stochastic})
    add('clean_high','clean','8.1')
    add('resolution_low','resolution','8.2',replace(base,pulses_per_revolution=12))
    add('resolution_medium','resolution','8.2',replace(base,pulses_per_revolution=90))
    for side in ['left','right']:
        for sign in [-1,1]:add(f'radius_{side}_{"under" if sign<0 else "over"}','radius','8.4',replace(base,**{f'calibrated_{side}_radius_m':.05*(1+sign*.05)}))
    for sign in [-1,1]:add('wheelbase_'+('under' if sign<0 else 'over'),'wheelbase','8.5',replace(base,calibrated_wheelbase_m=.30*(1+sign*.05)))
    for sigma in [.5,1.]:add(f'pulse_noise_{sigma}','pulse_noise','8.14',replace(base,pulse_noise_std_counts=sigma),stochastic=True)
    add('motor_noise','motor_noise','8.14',replace(base,motor_relative_std=.01),stochastic=True)
    for rho in [.05,.1,.2,.4]:add(f'symmetric_{rho}','symmetric','8.6',slip={'kind':'constant','left':rho,'right':rho})
    add('left_slip','left_slip','8.7',slip={'kind':'constant','left':.2,'right':0.})
    add('right_slip','right_slip','8.8',slip={'kind':'constant','left':0.,'right':.2})
    add('unequal_slip','unequal','8.9',slip={'kind':'constant','left':.1,'right':.3})
    add('varying_slip','varying','8.10',slip={'kind':'varying','left':0.,'right':0.})
    add('intermittent_severe','intermittent','8.10',slip={'kind':'intermittent','left':.75,'right':.45})
    add('severe_symmetric','severe','8.11',slip={'kind':'constant','left':.8,'right':.8})
    add('random_slip','random_slip','8.10',slip={'kind':'random_events','left':0.,'right':0.},stochastic=True)
    add('combined','combined','8.12',replace(base,calibrated_left_radius_m=.0525),{'kind':'constant','left':.2,'right':.1})
    assert len(rows)==24
    return rows


def commands(name):
    straight=[(.4,0.)]*100
    square=[]
    for _ in range(4):square += [(.4,0.)]*50+[(0.,math.pi/4)]*20
    curved=([(.55,0.)]*30+[(.45,math.pi/8)]*28+[(.55,0.)]*30+[(.45,-math.pi/8)]*28)*2
    return {'straight':straight,'arc':[(.35,math.pi/8)]*160,'spin':[(0.,math.pi/4)]*80,
        'square':square,'curved':curved,'long':square*4,'slow':[(.02,0.)]*100+[(.02,.1)]*100}[name]


def physical_key(config,trajectory,seed):
    return f"{config['name']}_{trajectory}_s{seed if config['physical_stochastic'] else 0}"


def build_physical(config,trajectory,seed=0,limit=None):
    cfg=EncoderConfig(**config['encoder']);bot=PhysicalEncoder(cfg,seed);slip=SlipProfile(**config['slip'],seed=seed_for(seed,'slip_events'))
    rows=[];ground_heading=encoder_heading=0.;ground_distance=encoder_distance=0.;abstract=Pose(2,2,0)
    seq=commands(trajectory);seq=seq[:limit] if limit else seq
    for k,(v,w) in enumerate(seq):
        left,right=slip.at(round(k*DT,8));s=bot.step(v,w,DT,left,right)
        ground_heading+=s['true_dtheta_rad'];encoder_heading+=s['encoder_dtheta_rad'];ground_distance+=abs(s['true_ds_m']);encoder_distance+=abs(s['encoder_ds_m'])
        abstract=integrate(abstract,v*DT,w*DT)
        gt,odo=s.pop('gt'),s.pop('odometry')
        row={'time_s':round((k+1)*DT,8),'command_v_m_s':v,'command_w_rad_s':w,**s,
            'gt_x':gt['x'],'gt_y':gt['y'],'gt_theta':gt['theta'],'odometry_x':odo['x'],'odometry_y':odo['y'],'odometry_theta':odo['theta'],
            'abstract_command_x':abstract.x,'abstract_command_y':abstract.y,'abstract_command_theta':abstract.theta,
            'odometry_error_m':math.hypot(odo['x']-gt['x'],odo['y']-gt['y']),'odometry_heading_error_rad':wrap(odo['theta']-gt['theta']),
            'abstract_command_error_m':math.hypot(abstract.x-gt['x'],abstract.y-gt['y']),
            'ground_distance_m':ground_distance,'encoder_distance_m':encoder_distance,'unwrapped_heading_drift_rad':encoder_heading-ground_heading}
        assert -35<gt['x']<40 and -35<gt['y']<40,'Physical route left declared visualization world'
        rows.append(row)
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in rows])))
    cfgscale=2*math.pi/cfg.counts_per_revolution
    quant=np.array([[r['quantization_left_rad']*cfg.left_radius_m,r['quantization_right_rad']*cfg.right_radius_m] for r in rows])
    metrics={'position_rmse_m':rms('odometry_error_m'),'heading_rmse_rad':rms('odometry_heading_error_rad'),
        'final_position_error_m':rows[-1]['odometry_error_m'],'final_heading_error_rad':rows[-1]['odometry_heading_error_rad'],
        'maximum_position_error_m':max(r['odometry_error_m'] for r in rows),'distance_drift_m':encoder_distance-ground_distance,
        'unwrapped_heading_drift_rad':rows[-1]['unwrapped_heading_drift_rad'],'ground_distance_m':ground_distance,'encoder_distance_m':encoder_distance,
        'drift_per_meter_m_per_m':rows[-1]['odometry_error_m']/ground_distance if ground_distance>1e-9 else None,
        'quantization_wheel_rmse_m':float(np.sqrt(np.mean(quant**2))),'max_quantization_phase_error_rad':max(max(abs(r['quantization_left_rad']),abs(r['quantization_right_rad'])) for r in rows),
        'zero_count_step_fraction':sum(r['delta_counts_left']==0 and r['delta_counts_right']==0 for r in rows)/len(rows),
        'left_total_counts':rows[-1]['total_counts_left'],'right_total_counts':rows[-1]['total_counts_right'],
        'left_actual_rotation_rad':rows[-1]['shaft_total_left_rad'],'right_actual_rotation_rad':rows[-1]['shaft_total_right_rad'],
        'left_measured_rotation_rad':rows[-1]['total_counts_left']*cfgscale,'right_measured_rotation_rad':rows[-1]['total_counts_right']*cfgscale,
        'mean_left_slip':float(np.mean([r['left_slip'] for r in rows])),'mean_right_slip':float(np.mean([r['right_slip'] for r in rows])),
        'slip_duration_s':DT*sum((r['left_slip']>0 and abs(r['actual_phi_left_rad'])>0) or (r['right_slip']>0 and abs(r['actual_phi_right_rad'])>0) for r in rows),
        'pulse_noise_actual_rms_counts':float(np.sqrt(np.mean([[r['pulse_noise_left_counts']**2,r['pulse_noise_right_counts']**2] for r in rows]))),
        'abstract_command_rmse_m':rms('abstract_command_error_m'),'step_count':len(rows),'duration_s':len(rows)*DT}
    gt_payload=[[r['time_s'],r['gt_x'],r['gt_y'],r['gt_theta']] for r in rows]
    return {'configuration':config,'trajectory':trajectory,'physical_seed':seed if config['physical_stochastic'] else None,
        'physical_stochastic':config['physical_stochastic'],'rows':rows,'metrics':metrics,'ground_truth_sha256':digest(gt_payload),
        'commands_sha256':digest(seq),'units':'SI, counts integers; PPR cycles per wheel rev, counts_per_rev=PPR*quadrature',
        'null_reason':'Drift/meter null when actual robot-center travel<=1e-9m (ideal in-place rotation).'}


def observations_for(bundle,seed):
    # Standard Gaussian draws keyed by step and ID, independent of visibility.
    rng=random.Random(seed_for(seed,'landmark_observation_noise'));noise=rng
    ideal_rng=random.Random(0);cfg=ObservationConfig(10,1.5*math.pi,0,0);packets=[];invalid=0
    for k,r in enumerate(bundle['rows']):
        draws={m.id:(noise.gauss(0,.05),noise.gauss(0,.03)) for m in MARKS}
        truth=observe(Pose(r['gt_x'],r['gt_y'],r['gt_theta']),MARKS,cfg,ideal_rng);events=[]
        for z in truth:
            nr,nb=draws[z.id];distance=z.range_m+nr;bearing=wrap(z.bearing_rad+nb)
            status='VALID' if distance>0 and z.range_m>1e-9 else 'INVALID_RANGE';invalid+=int(status!='VALID')
            events.append({'id':z.id,'range_m':distance,'bearing_rad':bearing,'status':status})
        packets.append(events)
    return {'ground_truth_sha256':bundle['ground_truth_sha256'],'seed':seed,'range_std_m':.05,'bearing_std_rad':.03,
        'max_range_m':10.,'fov_rad':1.5*math.pi,'invalid_observations':invalid,'packets':packets,
        'model':'Unchanged synthetic known-ID robot-center range/bearing visibility and independent Gaussian model; no raw LiDAR feature extraction.'}


def simulate_slam(bundle,observations,seed,capture=True):
    fs=FastSLAM(Pose(2,2,0),50,seed_for(seed,'FastSLAM_particles'),motion_std=.08,range_std=.05,bearing_std=.03)
    ek=EKFSLAM(Pose(2,2,0),EKFConfig(.004,.004,.05,.03))
    abstract=IncrementalMotionSensor(MotionNoiseConfig(.08,.08,'command_based_abstract_reference'),seed_for(seed,'abstract_encoder'))
    abstract_pose=Pose(2,2,0);rows=[];frames=[];failures={'fastslam':None,'ekf':None};alive={'fastslam':True,'ekf':True};final_map={}
    times={k:0. for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s','ekf_runtime_s']}
    stride=max(1,math.ceil(len(bundle['rows'])/32))
    for k,(r,events) in enumerate(zip(bundle['rows'],observations['packets'])):
        ds,dtheta=r['encoder_ds_m'],r['encoder_dtheta_rad'];zs=[LandmarkObservation(e['id'],e['range_m'],e['bearing_rad']) for e in events if e['status']=='VALID']
        a=abstract.measure(r['command_v_m_s']*DT,r['command_w_rad_s']*DT);abstract_pose=integrate(abstract_pose,a.delta_s_m,a.delta_theta_rad)
        row=dict(r,fastslam_x=None,fastslam_y=None,fastslam_theta=None,fastslam_error_m=None,heading_error_rad=None,ekf_x=None,ekf_y=None,ekf_error_m=None,ekf_heading_error_rad=None,
            abstract_noisy_x=abstract_pose.x,abstract_noisy_y=abstract_pose.y,abstract_noisy_error_m=math.hypot(abstract_pose.x-r['gt_x'],abstract_pose.y-r['gt_y']),pre_neff=None,post_neff=None,resampled=None,observation_count=len(zs),
            prediction_runtime_s=None,update_runtime_s=None,resampling_runtime_s=None,estimation_runtime_s=None)
        if alive['ekf']:
            start=time.perf_counter_ns()
            try:
                ek.predict(ds,dtheta)
                for z in zs:ek.update(z)
                assert ek.finite();p=ek.pose();row.update(ekf_x=p.x,ekf_y=p.y,ekf_error_m=math.hypot(p.x-r['gt_x'],p.y-r['gt_y']),ekf_heading_error_rad=wrap(p.theta-r['gt_theta']))
            except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:alive['ekf']=False;failures['ekf']={'step':k,'error':repr(exc)}
            times['ekf_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
        if alive['fastslam']:
            try:
                start=time.perf_counter_ns();fs.predict(ds,dtheta);pred=(time.perf_counter_ns()-start)*1e-9
                start=time.perf_counter_ns()
                if zs:fs.update(zs)
                update=(time.perf_counter_ns()-start)*1e-9;pre=fs.neff()
                start=time.perf_counter_ns();p=fs.estimate_pose();estimate=(time.perf_counter_ns()-start)*1e-9
                assert all(math.isfinite(v) for v in [p.x,p.y,p.theta])
                if capture and (k%stride==0 or k==len(bundle['rows'])-1):
                    assert fs.finite();frames.append({'step':k,'particles':[{'x':q.pose.x,'y':q.pose.y,'theta':q.pose.theta,'weight':q.weight} for q in fs.particles],'map':weighted_map(fs)})
                if k==len(bundle['rows'])-1:final_map=weighted_map(fs);assert fs.finite()
                start=time.perf_counter_ns();rs=fs.resample();resample=(time.perf_counter_ns()-start)*1e-9
                row.update(fastslam_x=p.x,fastslam_y=p.y,fastslam_theta=p.theta,fastslam_error_m=math.hypot(p.x-r['gt_x'],p.y-r['gt_y']),heading_error_rad=wrap(p.theta-r['gt_theta']),
                    pre_neff=pre,post_neff=fs.neff(),resampled=int(rs),prediction_runtime_s=pred,update_runtime_s=update,resampling_runtime_s=resample,estimation_runtime_s=estimate)
                for key,value in [('prediction_runtime_s',pred),('update_runtime_s',update),('resampling_runtime_s',resample),('estimation_runtime_s',estimate)]:times[key]+=value
            except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:alive['fastslam']=False;failures['fastslam']={'step':k,'error':repr(exc)}
        rows.append(row)
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in rows]))) if all(r[key] is not None for r in rows) else None
    metrics={**bundle['metrics'],'fastslam_rmse_m':rms('fastslam_error_m'),'fastslam_heading_rmse_rad':rms('heading_error_rad'),'ekf_rmse_m':rms('ekf_error_m'),'ekf_heading_rmse_rad':rms('ekf_heading_error_rad'),
        'final_fastslam_error_m':rows[-1]['fastslam_error_m'],'maximum_fastslam_error_m':max((r['fastslam_error_m'] for r in rows if r['fastslam_error_m'] is not None),default=None),
        'abstract_noisy_command_rmse_m':rms('abstract_noisy_error_m'),'landmark_map_rmse_m':float(np.sqrt(np.mean([m['error_m']**2 for m in final_map.values()]))) if final_map else None,
        'map_coverage':len(final_map)/len(MARKS) if alive['fastslam'] else None,'mean_ess':float(np.mean([r['pre_neff'] for r in rows if r['pre_neff'] is not None])) if alive['fastslam'] else None,
        'minimum_ess':min((r['pre_neff'] for r in rows if r['pre_neff'] is not None),default=None),'resampling_count':fs.resamples,
        'low_ess_fraction':sum(r['pre_neff'] is not None and r['pre_neff']<5 for r in rows)/len(rows) if alive['fastslam'] else None,
        'fastslam_numerical_failure':not alive['fastslam'],'ekf_numerical_failure':not alive['ekf'],
        'ellipse_inside_count':sum(m['mahalanobis_squared'] is not None and m['mahalanobis_squared']<=5.991 for m in final_map.values()),'initialized_landmarks':len(final_map),
        **times,'slam_computation_runtime_s':sum(times[k] for k in times if k!='ekf_runtime_s')}
    def diverged(key):
        streak=0
        for r in rows:
            streak=streak+1 if r[key] is not None and r[key]>1 else 0
            if streak>=10:return True
        return False
    metrics['fastslam_diverged']=diverged('fastslam_error_m');metrics['ekf_diverged']=diverged('ekf_error_m')
    return rows,metrics,frames,final_map,failures


@lru_cache(maxsize=8)
def cached_gzip(path):return read_gzip(ROOT/path)


def write_csv(path,rows):
    with path.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def slam_worker(task):
    bundle=cached_gzip(task['physical_path']);obs=cached_gzip(task['observation_path']);start=time.perf_counter()
    rows,metrics,frames,final_map,failures=simulate_slam(bundle,obs,task['seed'])
    compute_wall=time.perf_counter()-start;rid=task['run_id'];cp=DATA/f'{rid}.csv';hp=DATA/f'{rid}_history.json.gz';jp=DATA/f'{rid}.json'
    write_csv(cp,rows);write_gzip(hp,{'frames':frames})
    meta={'suite_id':task['suite_id'],'entry_key':task['entry_key'],'run_id':rid,'track':'B','configuration':bundle['configuration'],'trajectory':bundle['trajectory'],'seed':task['seed'],
        'physical_path':task['physical_path'],'observation_path':task['observation_path'],'ground_truth_sha256':bundle['ground_truth_sha256'],'observation_sha256':digest(obs),'commands_sha256':bundle['commands_sha256'],
        'physical_stochastic':bundle['physical_stochastic'],'metrics':metrics,'final_map':final_map,'failures':failures,'csv':relative(cp),'history':relative(hp),'validation_status':'PASS',
        'worker_simulation_wall_s':compute_wall,'motion_input':'Only integer-count decoded ds,dtheta; no extra slip or encoder noise applied to this input. Particle proposal uncertainty is an estimator model.',
        'estimator_models':{'FastSLAM_N':50,'FastSLAM_motion_relative_std':.08,'ESS_fraction':.5,'EKF_fixed_Q_std':.004,'range_std_m':.05,'bearing_std_rad':.03},
        'timing_scope':'perf_counter_ns SLAM predict/update/resample/pose only; excludes physical generation, observations, diagnostics, IO and visualization. Worker wall additionally includes diagnostics.',
        'replication':'Five genuine observation/particle seeds; deterministic physical input reused once. Not five independent quantization/physical realizations.'}
    dump(jp,meta,True);return relative(jp)


def benchmark_job(seed):
    c=configurations()[0];bundle=build_physical(c,'curved',0,limit=116);obs=observations_for(bundle,seed)
    _,metrics,_,_,_=simulate_slam(bundle,obs,seed,capture=False)
    return {'seed':seed,'rmse':metrics['fastslam_rmse_m'],'odom':metrics['position_rmse_m']}


def warm_worker(_):
    import os
    time.sleep(.05)
    return os.getpid()
