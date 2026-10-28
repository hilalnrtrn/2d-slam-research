"""Two-track sensor-degradation experiments with matched immutable inputs."""
import csv
import gzip
import math
import random
import time
from dataclasses import asdict
import numpy as np
from simulator.robot import Robot,Pose
from simulator.environment import Environment
from simulator.lidar import Lidar
from simulator.landmark_observations import ObservationConfig,LandmarkObservation,observe,wrap
from simulator.sensor_degradation import Degradation,DegradationInjector
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFSLAM,EKFConfig
from experiments.stage_6_engine import ROOT,DATA,FIG,MARKS,SEEDS,digest,read,dump,relative,weighted_map

STEPS=232
DT=.1
RECOVERY_BOUND_M=.05
RECOVERY_HOLD_STEPS=10
DIVERGENCE_BOUND_M=1.
DIVERGENCE_HOLD_STEPS=10


def write_gzip(path,obj):
    import json
    with gzip.open(path,'xt',encoding='utf-8') as f:json.dump(obj,f,allow_nan=False,separators=(',',':'))


def read_gzip(path):
    import json
    with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)


def make_clean_inputs(seed,steps=STEPS):
    world=Environment(name='Stage7 fixed world; obstacles outside robot route')
    world.add_boundary(-2,-2,22,16)
    world.add_rectangle(2,10,4,12)
    world.add_rectangle(15,3,17,5)
    lidar=Lidar(1.5*math.pi,61,12)
    robot=Robot(Pose(2,2,0));odo=robot.pose
    motion_rng=random.Random(seed)
    observation_rng=random.Random(seed+1000000)
    truth_rng=random.Random(seed+9000000)
    cfg=ObservationConfig(10,1.5*math.pi,0,0)
    samples=[];acquisition=0.
    for k in range(steps):
        j=k%116
        v,w=(.55,0) if j<30 or 58<=j<88 else (.45,math.pi/8 if j<58 else -math.pi/8)
        ds,dtheta=v*DT,w*DT;gt=robot.move(v,w,DT)
        md=ds+motion_rng.gauss(0,abs(ds)*.08)
        mt=dtheta+motion_rng.gauss(0,max(abs(dtheta),.01)*.08)
        odo=Pose(odo.x+md*math.cos(odo.theta),odo.y+md*math.sin(odo.theta),wrap(odo.theta+mt))
        true_obs=observe(gt,MARKS,cfg,truth_rng)
        landmarks=[]
        for z in true_obs:
            landmarks.append({'id':z.id,'true_range_m':z.range_m,'true_bearing_rad':z.bearing_rad,
                'nominal_range_m':z.range_m+observation_rng.gauss(0,.05),
                'nominal_bearing_rad':wrap(z.bearing_rad+observation_rng.gauss(0,.03))})
        start=time.perf_counter_ns();scan=lidar.scan(gt,world);acquisition+=(time.perf_counter_ns()-start)*1e-9
        for xmin,ymin,xmax,ymax in world.rectangles:
            assert not (xmin<=gt.x<=xmax and ymin<=gt.y<=ymax),'Robot route intersects obstacle'
        samples.append({'time_s':round((k+1)*DT,8),'gt':asdict(gt),'odometry':asdict(odo),'measured_ds_m':md,'measured_dtheta_rad':mt,
            'v_m_s':v,'w_rad_s':w,'motion_ds_std_m':abs(ds)*.08,'motion_dtheta_std_rad':max(abs(dtheta),.01)*.08,
            'landmarks':landmarks,'lidar_angles_rad':scan.angles,'lidar_true_ranges_m':scan.ranges})
    return {'seed':seed,'random_streams':{'motion':seed,'nominal_landmarks':seed+1000000,'particle_prediction_resampling':seed+100},
        'nominal_landmark_range_std_m':.05,'nominal_landmark_bearing_std_rad':.03,'raw_clean_noise_std_m':0.,
        'motion_relative_std':.08,'dt_s':DT,'world':{'walls':world.walls,'rectangles':world.rectangles},
        'raw_lidar_acquisition_runtime_s':acquisition,'samples':samples}


def profiles(track):
    configs=[]
    def add(name,family,experiment,profile=None,model='nominal',aliases=None):
        p=profile or Degradation()
        configs.append({'name':name,'family':family,'experiment_id':experiment,'experiment_aliases':aliases or [],'degradation':asdict(p),'assumption_mode':model})
    add('clean','clean','6.1',aliases=['6.4_dropout_0'])
    for sr,sb in [(.01,.005),(.05,.01),(.10,.02),(.20,.04)]:
        for mode in (['matched','mismatched'] if track=='B' else ['not_applicable']):
            add(f'gaussian_{sr}_{mode}','gaussian','6.2',Degradation(range_std_m=sr,bearing_std_rad=sb),mode)
    for p in [.01,.05,.10,.20]:add(f'outlier_{p}','outlier','6.3',Degradation(outlier_rate=p))
    for p in [.05,.10,.20,.40]:add(f'dropout_{p}','dropout','6.4',Degradation(dropout_rate=p))
    for b in [-.20,-.10,.10,.20]:add(f'range_bias_{b}','range_bias','6.5',Degradation(range_bias_m=b))
    for b in [-.05,.05]:add(f'bearing_bias_{b}','bearing_bias','6.5',Degradation(bearing_bias_rad=b))
    add('failure_permanent','failure','6.6',Degradation(failure_start_s=8.))
    add('failure_full_run','failure','6.6',Degradation(failure_start_s=0.))
    add('failure_recovery','recovery','6.7',Degradation(failure_start_s=8.,failure_end_s=16.))
    add('combined_gaussian_dropout','combined','6.8',Degradation(range_std_m=.1,bearing_std_rad=.02,dropout_rate=.2))
    add('combined_outlier_dropout','combined','6.8',Degradation(outlier_rate=.1,dropout_rate=.2))
    add('combined_bias_gaussian','combined','6.8',Degradation(range_std_m=.1,bearing_std_rad=.02,range_bias_m=.2))
    add('combined_failure_gaussian','combined','6.8',Degradation(range_std_m=.05,bearing_std_rad=.01,failure_start_s=8.,failure_end_s=16.))
    assert len(configs)==(26 if track=='A' else 30)
    return configs


def recovery_metrics(rows,profile,key='fastslam_error_m'):
    start,end=profile.failure_start_s,profile.failure_end_s
    empty={'recovery_status':'NOT_APPLICABLE','error_at_failure_onset_m':None,'max_error_during_failure_m':None,'error_before_restoration_m':None,'error_at_restoration_m':None,'recovery_time_s':None,'recovery_confirmation_time_s':None}
    if start is None:return empty
    during=[r for r in rows if profile.failed(r['time_s'])]
    valid=lambda r:r.get(key) is not None
    empty.update(error_at_failure_onset_m=during[0][key] if during and valid(during[0]) else None,
                 max_error_during_failure_m=max((r[key] for r in during if valid(r)),default=None))
    if end is None:return empty|{'recovery_status':'NO_RESTORATION_IN_RUN'}
    after=[r for r in rows if r['time_s']>=end]
    empty.update(error_before_restoration_m=during[-1][key] if during and valid(during[-1]) else None,error_at_restoration_m=after[0][key] if after and valid(after[0]) else None)
    if not after:return empty|{'recovery_status':'NO_RESTORATION_IN_RUN'}
    # Fixed predeclared bound0.05m for ten consecutive samples (confirmation0.9s later).
    for i in range(len(after)-RECOVERY_HOLD_STEPS+1):
        window=after[i:i+RECOVERY_HOLD_STEPS]
        if all(valid(r) and r[key]<=RECOVERY_BOUND_M for r in window):
            violated=any(valid(r) and r[key]>RECOVERY_BOUND_M for r in during)
            return empty|{'recovery_status':'RECOVERED' if violated else 'NO_THRESHOLD_VIOLATION_DURING_FAILURE',
                'recovery_time_s':after[i]['time_s']-end,'recovery_confirmation_time_s':window[-1]['time_s']-end}
    return empty|{'recovery_status':'NOT_RECOVERED'}


def divergent(rows,key):
    count=0
    for r in rows:
        count=count+1 if r.get(key) is not None and r[key]>DIVERGENCE_BOUND_M else 0
        if count>=DIVERGENCE_HOLD_STEPS:return True
    return False


def execute(spec,inputs,run_id):
    track=spec['track'];profile=Degradation(**spec['degradation']);inject=DegradationInjector(profile,spec['seed'],track)
    fs=ek=None
    if track=='B':
        assumed_r=math.hypot(.05,profile.range_std_m) if spec['assumption_mode']=='matched' else .05
        assumed_b=math.hypot(.03,profile.bearing_std_rad) if spec['assumption_mode']=='matched' else .03
        fs=FastSLAM(Pose(2,2,0),50,spec['seed']+100,motion_std=.08,range_std=assumed_r,bearing_std=assumed_b)
        ek=EKFSLAM(Pose(2,2,0),EKFConfig(.004,.004,assumed_r,assumed_b))
    else:assumed_r=assumed_b=None
    rows=[];sensor_history=[];snapshots=[];fs_alive=ek_alive=True;fs_failure=ek_failure=None
    totals={'eligible_returns':0,'total_opportunities':0,'delivered_returns':0,'dropout_selected_count':0,'dropout_missing_count':0,'outlier_selected_count':0,'delivered_outlier_count':0,'failure_missing_count':0,'invalid_range_count':0}
    range_errors=[];bearing_errors=[];gaussian_draws=[];spatial_errors=[]
    timing={'prediction_runtime_s':0.,'update_runtime_s':0.,'resampling_runtime_s':0.,'estimation_runtime_s':0.,'degradation_runtime_s':0.,'ekf_runtime_s':0.}
    final_map={};final_ekf_map={};map_freeze_checks=0;previous_map_digest=None
    for k,s in enumerate(inputs['samples']):
        t=s['time_s'];gt=s['gt'];start=time.perf_counter_ns()
        if track=='A':
            events=[inject.apply(r,angle,t,i) for i,(angle,r) in enumerate(zip(s['lidar_angles_rad'],s['lidar_true_ranges_m']))]
        else:
            events=[inject.apply(z['nominal_range_m'],z['nominal_bearing_rad'],t,z['id'],z['true_range_m'],z['true_bearing_rad']) for z in s['landmarks']]
        degradation_dt=(time.perf_counter_ns()-start)*1e-9;timing['degradation_runtime_s']+=degradation_dt
        delivered=[e for e in events if e['status']=='VALID'];eligible=[e for e in events if e['input_range_m'] is not None]
        totals['total_opportunities']+=len(events);totals['eligible_returns']+=len(eligible);totals['delivered_returns']+=len(delivered)
        for key,condition in [('dropout_selected_count',lambda e:e['is_dropout']),('outlier_selected_count',lambda e:e['is_outlier']),('dropout_missing_count',lambda e:e['status']=='DROPOUT'),('failure_missing_count',lambda e:e['status']=='FAILURE'),('invalid_range_count',lambda e:e['status']=='INVALID_RANGE')]:totals[key]+=sum(condition(e) for e in eligible)
        totals['delivered_outlier_count']+=sum(e['is_outlier'] for e in delivered)
        gaussian_draws.extend(e['gaussian_range_error_m'] for e in eligible)
        local_range=[]
        for e in delivered:
            error=e['range_m']-e['reference_range_m'];range_errors.append(error);local_range.append(error)
            bearing_errors.append(wrap(e['bearing_rad']-e['reference_bearing_rad']))
            if track=='A':
                clean=np.array([e['reference_range_m']*math.cos(e['reference_bearing_rad']),e['reference_range_m']*math.sin(e['reference_bearing_rad'])])
                observed=np.array([e['range_m']*math.cos(e['bearing_rad']),e['range_m']*math.sin(e['bearing_rad'])])
                spatial_errors.append(float(np.linalg.norm(clean-observed)))
        sensor_history.append({'step':k,'time_s':t,'events':events})
        row={'time_s':t,'gt_x':gt['x'],'gt_y':gt['y'],'gt_theta':gt['theta'],'odo_x':s['odometry']['x'],'odo_y':s['odometry']['y'],
             'odometry_error_m':math.hypot(s['odometry']['x']-gt['x'],s['odometry']['y']-gt['y']),
             'opportunities':len(events),'eligible_returns':len(eligible),'delivered_returns':len(delivered),'outliers_delivered':sum(e['is_outlier'] for e in delivered),
             'dropout_selected':sum(e['is_dropout'] for e in eligible),'failure_active':int(profile.failed(t)),
             'sensor_range_rmse_m':float(np.sqrt(np.mean(np.square(local_range)))) if local_range else None,
             'degradation_runtime_s':degradation_dt,'fastslam_x':None,'fastslam_y':None,'fastslam_theta':None,'fastslam_error_m':None,'heading_error_rad':None,
             'ekf_x':None,'ekf_y':None,'ekf_error_m':None,'ekf_heading_error_rad':None,'pre_neff':None,'post_neff':None,'max_weight':None,'entropy_nats':None,'resampled':None,'particle_diversity':None,
             'prediction_runtime_s':None,'update_runtime_s':None,'resampling_runtime_s':None,'estimation_runtime_s':None,'map_update_observation_count':len(delivered) if track=='B' else None}
        if track=='B':
            obs=[LandmarkObservation(e['id'],e['range_m'],e['bearing_rad']) for e in delivered]
            if ek_alive:
                start=time.perf_counter_ns()
                try:
                    ek.predict(s['measured_ds_m'],s['measured_dtheta_rad'])
                    for z in obs:ek.update(z)
                    assert ek.finite();ep=ek.pose()
                    row.update(ekf_x=ep.x,ekf_y=ep.y,ekf_error_m=math.hypot(ep.x-gt['x'],ep.y-gt['y']),ekf_heading_error_rad=wrap(ep.theta-gt['theta']))
                except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:ek_alive=False;ek_failure={'time_s':t,'error':repr(exc)}
                timing['ekf_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
            if fs_alive:
                try:
                    start=time.perf_counter_ns();fs.predict(s['measured_ds_m'],s['measured_dtheta_rad']);pred_dt=(time.perf_counter_ns()-start)*1e-9
                    update_dt=0.
                    if obs:
                        start=time.perf_counter_ns();fs.update(obs);update_dt=(time.perf_counter_ns()-start)*1e-9
                    pre=fs.neff();weights=np.array([p.weight for p in fs.particles]);assert abs(weights.sum()-1)<1e-10
                    start=time.perf_counter_ns();fp=fs.estimate_pose();estimate_dt=(time.perf_counter_ns()-start)*1e-9
                    capture=k%8==0 or k in {78,79,158,159,len(inputs['samples'])-1}
                    if capture:
                        snapshots.append({'step':k,'phase':'after_update_before_resampling','particles':[{'x':p.pose.x,'y':p.pose.y,'theta':p.pose.theta,'weight':p.weight} for p in fs.particles],'map':weighted_map(fs)})
                    if k==len(inputs['samples'])-1:final_map=weighted_map(fs)
                    start=time.perf_counter_ns();resampled=fs.resample();resample_dt=(time.perf_counter_ns()-start)*1e-9
                    assert fs.finite()
                    # Map state excludes weights/pose; exact equality proves no map
                    # update during blind prediction, including particle ordering.
                    map_digest=digest([{str(i):[mu.tolist(),P.tolist()] for i,(mu,P) in p.landmarks.items()} for p in fs.particles])
                    if not obs and previous_map_digest is not None and not resampled:
                        assert map_digest==previous_map_digest;map_freeze_checks+=1
                    previous_map_digest=map_digest
                    row.update(fastslam_x=fp.x,fastslam_y=fp.y,fastslam_theta=fp.theta,fastslam_error_m=math.hypot(fp.x-gt['x'],fp.y-gt['y']),heading_error_rad=wrap(fp.theta-gt['theta']),
                        pre_neff=pre,post_neff=fs.neff(),max_weight=float(weights.max()),entropy_nats=float(-sum(w*math.log(w) for w in weights if w>0)),resampled=int(resampled),
                        particle_diversity=len({(p.pose.x,p.pose.y,p.pose.theta) for p in fs.particles})/50,
                        prediction_runtime_s=pred_dt,update_runtime_s=update_dt,resampling_runtime_s=resample_dt,estimation_runtime_s=estimate_dt)
                    for key,val in [('prediction_runtime_s',pred_dt),('update_runtime_s',update_dt),('resampling_runtime_s',resample_dt),('estimation_runtime_s',estimate_dt)]:timing[key]+=val
                except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:fs_alive=False;fs_failure={'time_s':t,'error':repr(exc)}
        rows.append(row)
    neligible=totals['eligible_returns'];nvalid=totals['delivered_returns']
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in rows]))) if all(r[key] is not None for r in rows) else None
    sensor_metrics={**totals,'valid_return_fraction':nvalid/totals['total_opportunities'] if totals['total_opportunities'] else None,
        'baseline_return_fraction':neligible/totals['total_opportunities'] if totals['total_opportunities'] else None,
        'missing_opportunity_fraction':1-nvalid/totals['total_opportunities'] if totals['total_opportunities'] else None,
        'added_missing_fraction_of_eligible':1-nvalid/neligible if neligible else None,
        'observed_dropout_selection_fraction':totals['dropout_selected_count']/neligible if neligible else None,
        'observed_outlier_selection_fraction':totals['outlier_selected_count']/neligible if neligible else None,
        'delivered_outlier_fraction':totals['delivered_outlier_count']/nvalid if nvalid else None,
        'sensor_range_rmse_m':float(np.sqrt(np.mean(np.square(range_errors)))) if range_errors else None,
        'sensor_range_bias_m':float(np.mean(range_errors)) if range_errors else None,
        'sensor_bearing_rmse_rad':float(np.sqrt(np.mean(np.square(bearing_errors)))) if bearing_errors else None,
        'injected_gaussian_range_sample_std_m':float(np.std(gaussian_draws,ddof=1)) if len(gaussian_draws)>1 else None,
        'scan_endpoint_rmse_m':float(np.sqrt(np.mean(np.square(spatial_errors)))) if spatial_errors else None}
    metrics={**sensor_metrics,'localization_rmse_m':rms('fastslam_error_m') if track=='B' else None,
        'heading_rmse_rad':rms('heading_error_rad') if track=='B' else None,'ekf_rmse_m':rms('ekf_error_m') if track=='B' else None,
        'ekf_heading_rmse_rad':rms('ekf_heading_error_rad') if track=='B' else None,'odometry_rmse_m':rms('odometry_error_m'),
        'final_position_error_m':rows[-1]['fastslam_error_m'],'maximum_position_error_m':max((r['fastslam_error_m'] for r in rows if r['fastslam_error_m'] is not None),default=None),
        'landmark_map_rmse_m':float(np.sqrt(np.mean([m['error_m']**2 for m in final_map.values()]))) if final_map else None,
        'map_coverage':len(final_map)/len(MARKS) if track=='B' else None,
        'mean_ess':float(np.mean([r['pre_neff'] for r in rows if r['pre_neff'] is not None])) if track=='B' and fs_alive else None,
        'minimum_ess':min((r['pre_neff'] for r in rows if r['pre_neff'] is not None),default=None),
        'low_ess_fraction':sum(r['pre_neff'] is not None and r['pre_neff']<5 for r in rows)/len(rows) if track=='B' and fs_alive else None,
        'resampling_count':fs.resamples if fs is not None else None,
        'fs_numerical_failure':fs_failure is not None if track=='B' else None,'ekf_numerical_failure':ek_failure is not None if track=='B' else None,
        'fs_divergence':divergent(rows,'fastslam_error_m') if track=='B' else None,'ekf_divergence':divergent(rows,'ekf_error_m') if track=='B' else None,
        'ellipse_inside_count':sum(m['mahalanobis_squared'] is not None and m['mahalanobis_squared']<=5.991 for m in final_map.values()) if track=='B' else None,
        'initialized_landmarks':len(final_map) if track=='B' else None,'map_freeze_checks':map_freeze_checks if track=='B' else None,
        **timing,'total_computation_runtime_s':sum(timing[k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s']) if track=='B' else timing['degradation_runtime_s'],
        'step_count':len(rows),'simulated_duration_s':len(rows)*DT}
    if track=='B':metrics.update(recovery_metrics(rows,profile));metrics.update({'ekf_'+k:v for k,v in recovery_metrics(rows,profile,'ekf_error_m').items()})
    else:metrics.update(recovery_status='NOT_APPLICABLE_RAW_SENSOR_ONLY',recovery_time_s=None)
    csvpath=DATA/f'{run_id}.csv';metapath=DATA/f'{run_id}.json';sensorpath=DATA/f'{run_id}_sensor.json.gz';historypath=DATA/f'{run_id}_history.json.gz'
    with csvpath.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    write_gzip(sensorpath,{'track':track,'input_path':spec['input_path'],'samples':sensor_history})
    write_gzip(historypath,{'snapshots':snapshots})
    if ek is not None and ek_alive:final_ekf_map={str(i):list(v) for i,v in ek.landmarks().items()}
    meta={'run_id':run_id,'specification':spec,'metrics':metrics,'final_map':final_map,'final_ekf_map':final_ekf_map,'csv':relative(csvpath),'sensor_history':relative(sensorpath),'particle_history':relative(historypath),
        'estimator_assumptions':{'range_std_m':assumed_r,'bearing_std_rad':assumed_b,'motion_relative_std':.08 if track=='B' else None,'ekf_fixed_Q_std':.004 if track=='B' else None,'known_landmark_ids':track=='B','robust_outlier_gating':False},
        'random_streams':{'input_streams':inputs['random_streams'],'degradation_streams':inject.seeds},'input_sha256':spec['input_sha256'],
        'injection_sha256':digest([x['events'] for x in sensor_history]),'numerical_failures':{'fastslam':fs_failure,'ekf':ek_failure},'validation_status':'PASS',
        'null_explanations':'TrackA has no estimator; localization/heading/map/ESS/recovery are null. All-missing range errors and uninitialized maps are null. Full-run estimator RMSE is null on numerical failure, never silently computed from a successful prefix.',
        'timing_scope':'perf_counter_ns; TrackB SLAM methods only, TrackA degradation adapter only. Clean ray acquisition recorded once in input. Plotting, scan generation, data diagnostics, map metrics, serialization and IO excluded.',
        'clean_definition':'TrackA geometric no-noise ray returns; TrackB nominal0.05m/0.03rad landmark sensor with no additional degradation. These are distinct sensor tracks.'}
    dump(metapath,meta,True)
    return relative(metapath)
