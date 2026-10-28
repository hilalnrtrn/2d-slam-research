"""Fixed multi-LiDAR matrix and measured two-track evaluations."""
import csv
import math
import time
from dataclasses import replace
import numpy as np
from simulator.multi_lidar import (LidarUnit,scan_unit,landmark_packet,aggregate_packets,
    coverage_metrics,fov_union_deg,validate_units,local_angles)
from simulator.landmark_observations import wrap
from simulator.sensor_degradation import Degradation
from simulator.robot import Pose
from simulator.environment import Environment
from algorithms.multi_lidar_adapters import ExtrinsicFastSLAM,ExtrinsicEKFSLAM
from algorithms.baseline import EKFConfig
from experiments.stage_6_engine import ROOT,DATA,FIG,MARKS,SEEDS,read,dump,digest,relative,weighted_map
from experiments.stage_7_engine import write_gzip,read_gzip,recovery_metrics,divergent


def configurations():
    front=LidarUnit('front');rear=LidarUnit('rear',-.25,0,math.pi)
    left=LidarUnit('left',0,.25,math.pi/2);right=LidarUnit('right',0,-.25,-math.pi/2)
    distributed=[replace(front,fov_rad=2*math.pi/3),replace(left,yaw_rad=2*math.pi/3,fov_rad=2*math.pi/3),replace(right,yaw_rad=-2*math.pi/3,fov_rad=2*math.pi/3)]
    rows=[]
    def add(name,family,experiment,units,aliases=(),excluded=(),mode='nominal'):
        validate_units(units)
        rows.append({'name':name,'family':family,'experiment_id':experiment,'aliases':list(aliases)+['7.10'],'units':[u.serialize() for u in units],
            'excluded_sensor_ids':list(excluded),'assumption_mode':mode,'sensor_count':len(units),'nominal_beam_budget':sum(u.beam_count for u in units),
            'nominal_union_fov_deg':fov_union_deg(units),'nominal_fov_sum_deg':sum(math.degrees(u.fov_rad) for u in units)})
    add('single_front','single','7.1',[front],['7.4_180'])
    add('dual_front_rear','dual','7.2',[front,rear],['7.4_dual180'])
    add('dual_front_side','dual','7.2',[front,left])
    add('dual_overlap','overlap','7.2',[LidarUnit('front_a',.25,.15,-math.pi/6,2*math.pi/3),LidarUnit('front_b',.25,-.15,math.pi/6,2*math.pi/3)],['7.6'])
    add('dual_nonoverlap','overlap','7.2',[replace(front,fov_rad=math.pi/2),replace(rear,fov_rad=math.pi/2)],['7.4_dual90','7.6'])
    add('triple_front_left_right','triple','7.3',[front,left,right])
    add('triple_front_rear_side','triple','7.3',[front,rear,left])
    add('triple_distributed','triple','7.3',distributed)
    for fov in [90,270,360]:add(f'single_fov{fov}','fov','7.4',[replace(front,fov_rad=math.radians(fov))])
    for fov in [270,360]:add(f'dual_fov{fov}','fov','7.4',[replace(front,fov_rad=math.radians(fov)),replace(rear,fov_rad=math.radians(fov))])
    add('placement_center','placement','7.5',[replace(front,offset_x_m=0)])
    add('placement_forward075','placement','7.5',[replace(front,offset_x_m=.75)])
    add('placement_yaw45','placement','7.5',[replace(front,yaw_rad=math.pi/4)])
    add('placement_dual_wide','placement','7.5',[replace(front,offset_x_m=.75),replace(rear,offset_x_m=-.75)])
    add('overlap_colocated','overlap','7.6',[LidarUnit('co_a',0,0,0,2*math.pi/3),LidarUnit('co_b',0,0,0,2*math.pi/3)])
    add('overlap_adjacent','overlap','7.6',[LidarUnit('front_a',.25,.15,-math.pi/3,2*math.pi/3),LidarUnit('front_b',.25,-.15,math.pi/3,2*math.pi/3)])
    add('budget_single360','budget','7.10',[replace(front,fov_rad=2*math.pi,beam_count=120)],['7.1','7.4','budget120'])
    add('budget_dual','budget','7.10',[replace(front,beam_count=60),replace(rear,beam_count=60)],['7.2','budget120'])
    add('budget_triple','budget','7.10',[replace(u,beam_count=40) for u in distributed],['7.3','budget120'])
    add('fault_front_disabled','failure','7.7',[replace(front,enabled=False),left,right])
    add('fault_distributed_disabled','failure','7.7',[replace(distributed[0],enabled=False),*distributed[1:]])
    gaussian=Degradation(range_std_m=.2)
    add('fault_gaussian_nominal','fault_noise','7.8',[replace(front,degradation=gaussian),left,right])
    add('fault_gaussian_matched','fault_noise','7.8',[replace(front,degradation=gaussian),left,right],mode='matched')
    add('fault_bias','fault_noise','7.8',[replace(front,degradation=Degradation(range_bias_m=.2)),left,right])
    bad=replace(front,degradation=Degradation(outlier_rate=.2))
    add('fault_outliers','fault_noise','7.8',[bad,left,right])
    add('fault_dropout','fault_noise','7.8',[replace(front,degradation=Degradation(dropout_rate=.4)),left,right])
    add('fault_temporary','recovery','7.9',[replace(front,degradation=Degradation(failure_start_s=8.,failure_end_s=16.)),left,right])
    add('fault_outliers_excluded','exclusion','7.8',[bad,left,right],['7.6'],excluded=['front'])
    assert len(rows)==31
    return rows


def evaluate(spec,inputs,run_id):
    units=[LidarUnit.deserialize(u) for u in spec['units']];validate_units(units);lookup={u.sensor_id:u for u in units}
    track=spec['track'];world=Environment(walls=inputs['world']['walls']);excluded=spec['excluded_sensor_ids']
    fs=ExtrinsicFastSLAM(Pose(2,2,0),50,spec['seed']+100,motion_std=.08,range_std=.05,bearing_std=.03) if track=='B' else None
    ek=ExtrinsicEKFSLAM(Pose(2,2,0),EKFConfig(.004,.004,.05,.03)) if track=='B' else None
    fs_alive=ek_alive=True;failures={'fastslam':None,'ekf':None};rows=[];frames=[];native_history=[];final_map={};ekf_map={}
    timings={k:0. for k in ['sensor_generation_runtime_s','raycast_runtime_s','aggregation_runtime_s','coverage_evaluation_runtime_s','prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s','ekf_runtime_s']}
    sensor_totals={u.sensor_id:{'configured_beams':u.beam_count,'valid_returns':0,'assimilated_observations':0,'available_steps':0,'range_errors':[]} for u in units}
    error_samples=[]
    for k,s in enumerate(inputs['samples']):
        t=s['time_s'];robot=Pose(**s['gt']);start=time.perf_counter_ns()
        if track=='A':packets=[scan_unit(u,robot,world,t,spec['seed'],k) for u in units]
        else:packets=[landmark_packet(u,robot,world,MARKS,t,spec['seed'],k,spec['assumption_mode']) for u in units]
        gen_dt=(time.perf_counter_ns()-start)*1e-9;timings['sensor_generation_runtime_s']+=gen_dt
        cast_dt=sum(p.get('raycast_runtime_s',0.) for p in packets);timings['raycast_runtime_s']+=cast_dt
        start=time.perf_counter_ns();measurements,duplicates=aggregate_packets(packets,track,excluded);fusion_dt=(time.perf_counter_ns()-start)*1e-9;timings['aggregation_runtime_s']+=fusion_dt
        active=[u for u in units if u.active(t) and u.sensor_id not in excluded]
        sensor_counts={};range_error=[]
        for p in packets:
            sid=p['sensor_id'];events=p['rays'] if track=='A' else p['observations'];valid=[e for e in events if e['status']=='VALID']
            used=sum(m['sensor_id']==sid for m in measurements);sensor_counts[sid]={'active':p['active'],'excluded':sid in excluded,'delivered':len(valid),'used':used}
            sensor_totals[sid]['valid_returns']+=len(valid);sensor_totals[sid]['assimilated_observations']+=used;sensor_totals[sid]['available_steps']+=int(p['active'])
            for e in valid:
                error=e['range_m']-e['true_range_m'];sensor_totals[sid]['range_errors'].append(error);range_error.append(error)
        error_samples.extend(range_error)
        row={'time_s':t,'gt_x':robot.x,'gt_y':robot.y,'gt_theta':robot.theta,'odo_x':s['odometry']['x'],'odo_y':s['odometry']['y'],
            'odometry_error_m':math.hypot(s['odometry']['x']-robot.x,s['odometry']['y']-robot.y),'sensor_counts':sensor_counts,
            'sensor_count':len(units),'failed_sensor_count':sum(not u.active(t) for u in units),'excluded_sensor_count':len(excluded),
            'nominal_beams':spec['nominal_beam_budget'],'active_beams':sum(u.beam_count for u in active),
            'valid_returns':sum(p['delivered'] for p in sensor_counts.values()),'fused_measurements':len(measurements),'source_duplicates_removed':duplicates,
            'active_union_fov_deg':fov_union_deg(active),'sampled_angle_bins':len({int(math.degrees((u.yaw_rad+a)%(2*math.pi)))%360 for u in active for a in local_angles(u)}),
            'wall_bin_fraction':None,'accurate_wall_bin_fraction':None,'cross_sensor_redundant_return_fraction':None,'endpoint_rmse_m':None,
            'sensor_generation_runtime_s':gen_dt,'raycast_runtime_s':cast_dt,'aggregation_runtime_s':fusion_dt,
            'fastslam_x':None,'fastslam_y':None,'fastslam_theta':None,'fastslam_error_m':None,'heading_error_rad':None,'ekf_x':None,'ekf_y':None,'ekf_error_m':None,'ekf_heading_error_rad':None,
            'pre_neff':None,'post_neff':None,'resampled':None,'particle_diversity':None,'prediction_runtime_s':None,'update_runtime_s':None,'resampling_runtime_s':None,'estimation_runtime_s':None}
        capture=k%8==0 or k in {78,79,158,159,len(inputs['samples'])-1}
        if track=='A':
            start=time.perf_counter_ns();coverage=coverage_metrics(measurements,world.walls);timings['coverage_evaluation_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
            row.update({key:coverage[key] for key in ['wall_bin_fraction','accurate_wall_bin_fraction','cross_sensor_redundant_return_fraction','endpoint_rmse_m']})
            row['shared_wall_bins']=coverage['cross_sensor_shared_bins'];row['all_return_redundancy_fraction']=coverage['all_return_redundancy_fraction']
            if capture:frames.append({'step':k,'packets':packets,'coverage':coverage})
        else:
            native_history.append({'step':k,'packets':packets})
            if ek_alive:
                start=time.perf_counter_ns()
                try:
                    ek.predict(s['measured_ds_m'],s['measured_dtheta_rad'])
                    for m in measurements:
                        e=m['event'];ek.update_native(lookup[m['sensor_id']],e['landmark_id'],[e['range_m'],e['bearing_rad']],m['native_covariance'])
                    assert ek.finite();ep=ek.pose();row.update(ekf_x=ep.x,ekf_y=ep.y,ekf_error_m=math.hypot(ep.x-robot.x,ep.y-robot.y),ekf_heading_error_rad=wrap(ep.theta-robot.theta))
                except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:ek_alive=False;failures['ekf']={'time_s':t,'error':repr(exc)}
                timings['ekf_runtime_s']+=(time.perf_counter_ns()-start)*1e-9
            if fs_alive:
                try:
                    start=time.perf_counter_ns();fs.predict(s['measured_ds_m'],s['measured_dtheta_rad']);pred=(time.perf_counter_ns()-start)*1e-9
                    start=time.perf_counter_ns()
                    for m in measurements:
                        e=m['event'];fs.update_native(lookup[m['sensor_id']],e['landmark_id'],[e['range_m'],e['bearing_rad']],m['native_covariance'])
                    update=(time.perf_counter_ns()-start)*1e-9
                    pre=fs.neff();start=time.perf_counter_ns();fp=fs.estimate_pose();estimate=(time.perf_counter_ns()-start)*1e-9
                    if capture:frames.append({'step':k,'packets':packets,'particles':[{'x':p.pose.x,'y':p.pose.y,'theta':p.pose.theta,'weight':p.weight} for p in fs.particles],'map':weighted_map(fs)})
                    if k==len(inputs['samples'])-1:final_map=weighted_map(fs)
                    start=time.perf_counter_ns();rs=fs.resample();resample=(time.perf_counter_ns()-start)*1e-9;assert fs.finite()
                    row.update(fastslam_x=fp.x,fastslam_y=fp.y,fastslam_theta=fp.theta,fastslam_error_m=math.hypot(fp.x-robot.x,fp.y-robot.y),heading_error_rad=wrap(fp.theta-robot.theta),
                        pre_neff=pre,post_neff=fs.neff(),resampled=int(rs),particle_diversity=len({(p.pose.x,p.pose.y,p.pose.theta) for p in fs.particles})/50,
                        prediction_runtime_s=pred,update_runtime_s=update,resampling_runtime_s=resample,estimation_runtime_s=estimate)
                    for key,val in [('prediction_runtime_s',pred),('update_runtime_s',update),('resampling_runtime_s',resample),('estimation_runtime_s',estimate)]:timings[key]+=val
                except (ValueError,AssertionError,np.linalg.LinAlgError,OverflowError) as exc:fs_alive=False;failures['fastslam']={'time_s':t,'error':repr(exc)}
        rows.append(row)
    rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in rows]))) if all(r[key] is not None for r in rows) else None
    mean=lambda key:float(np.mean([r[key] for r in rows if r.get(key) is not None])) if any(r.get(key) is not None for r in rows) else None
    count=len(rows)
    metrics={'sensor_count':len(units),'nominal_beams_per_step':spec['nominal_beam_budget'],'total_nominal_beams':spec['nominal_beam_budget']*count if track=='A' else None,
        'valid_returns':sum(r['valid_returns'] for r in rows),'fused_measurement_count':sum(r['fused_measurements'] for r in rows),
        'valid_return_fraction':sum(r['valid_returns'] for r in rows)/(spec['nominal_beam_budget']*count) if track=='A' else None,
        'mean_active_angular_coverage_deg':mean('active_union_fov_deg'),'mean_sampled_angle_bins':mean('sampled_angle_bins'),
        'mean_wall_bin_fraction':mean('wall_bin_fraction'),'mean_accurate_wall_bin_fraction':mean('accurate_wall_bin_fraction'),
        'mean_cross_sensor_redundancy':mean('cross_sensor_redundant_return_fraction'),'mean_failed_sensors':mean('failed_sensor_count'),
        'sensor_range_rmse_m':float(np.sqrt(np.mean(np.square(error_samples)))) if error_samples else None,
        'localization_rmse_m':rms('fastslam_error_m') if track=='B' else None,'heading_rmse_rad':rms('heading_error_rad') if track=='B' else None,
        'ekf_rmse_m':rms('ekf_error_m') if track=='B' else None,'ekf_heading_rmse_rad':rms('ekf_heading_error_rad') if track=='B' else None,
        'odometry_rmse_m':rms('odometry_error_m'),'final_position_error_m':rows[-1]['fastslam_error_m'],
        'maximum_position_error_m':max((r['fastslam_error_m'] for r in rows if r['fastslam_error_m'] is not None),default=None),
        'landmark_map_rmse_m':float(np.sqrt(np.mean([m['error_m']**2 for m in final_map.values()]))) if final_map else None,'map_coverage':len(final_map)/len(MARKS) if track=='B' and fs_alive else None,
        'mean_ess':mean('pre_neff'),'minimum_ess':min((r['pre_neff'] for r in rows if r['pre_neff'] is not None),default=None),'mean_particle_diversity':mean('particle_diversity'),
        'resampling_count':fs.resamples if fs else None,'low_ess_fraction':sum(r['pre_neff'] is not None and r['pre_neff']<5 for r in rows)/count if track=='B' and fs_alive else None,
        'fs_divergence':divergent(rows,'fastslam_error_m') if track=='B' else None,'ekf_divergence':divergent(rows,'ekf_error_m') if track=='B' else None,
        'fs_numerical_failure':failures['fastslam'] is not None if track=='B' else None,'ekf_numerical_failure':failures['ekf'] is not None if track=='B' else None,
        'ellipse_inside_count':sum(m['mahalanobis_squared'] is not None and m['mahalanobis_squared']<=5.991 for m in final_map.values()) if track=='B' else None,'initialized_landmarks':len(final_map) if track=='B' else None,
        **timings,'total_computation_runtime_s':sum(timings[k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s']) if track=='B' else timings['sensor_generation_runtime_s']+timings['aggregation_runtime_s'],
        'step_count':count,'simulated_duration_s':count*.1}
    temporary=next((u.degradation for u in units if u.degradation.failure_end_s is not None),Degradation())
    if track=='B':metrics.update(recovery_metrics(rows,temporary));metrics.update({'ekf_'+k:v for k,v in recovery_metrics(rows,temporary,'ekf_error_m').items()})
    else:metrics.update(recovery_status='NOT_APPLICABLE_RAW_ONLY',recovery_time_s=None)
    for sid,value in sensor_totals.items():
        errors=value.pop('range_errors');value['range_rmse_m']=float(np.sqrt(np.mean(np.square(errors)))) if errors else None
    if ek is not None and ek_alive:ekf_map={str(i):{'mean':ek.x[j:j+2].tolist(),'covariance':ek.P[j:j+2,j:j+2].tolist()} for i,j in ek.indices.items()}
    cp=DATA/f'{run_id}.csv';jp=DATA/f'{run_id}.json';hp=DATA/f'{run_id}_history.json.gz'
    import json
    with cp.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for r in rows:w.writerow(r|{'sensor_counts':json.dumps(r['sensor_counts'],sort_keys=True)})
    write_gzip(hp,{'track':track,'frames':frames,'native_packets_all_steps':native_history,'sampling':'Raw full packets and particles every8steps plus event boundaries; metrics at every step. Native landmark packets retained at all steps.'})
    meta={'run_id':run_id,'specification':spec,'metrics':metrics,'sensor_metrics':sensor_totals,'csv':relative(cp),'history':relative(hp),'final_map':final_map,'ekf_final_map':ekf_map,
        'numerical_failures':failures,'validation_status':'PASS','input_sha256':spec['input_sha256'],
        'algorithm':'Native extrinsic FastSLAM adapter inherits protected prediction/resampling/finite; extrinsic EKF adapter inherits protected prediction with correlated landmark initialization',
        'independence':'Noise independent by physical sensor ID/channel/timestamp/seed, conditional on true scene. Different sensors may see same landmark; sequential updates preserve map/joint covariance. Exact duplicated source keys are removed, never averaged.',
        'timing_scope':'TrackA total sensor-generation+aggregation; actual raycast subset measured separately; coverage evaluation separate. TrackB total prediction/native-updates/resampling/pose-estimation; sensor generation, aggregation, diagnostics, plots and IO excluded.',
        'null_explanations':'TrackA localization/map/ESS null: raw rays not estimator inputs. MapRMSE null if no initialized map. Full-run RMSE null on numerical failure; failures retained as outcomes.'}
    dump(jp,meta,True);return relative(jp)
