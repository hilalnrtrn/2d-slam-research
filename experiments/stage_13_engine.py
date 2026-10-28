"""Stage13 isolated copy of validated Stage12 event kernel; variable known-ID catalogs."""
import csv
import math
import time
from pathlib import Path
import numpy as np
from algorithms.sensor_fusion import FusionEKF,FusionFastSLAM
from algorithms.robust_sensor_fusion import GatedFusionEKF,classify_recovery
from simulator.physical_encoder import integrate,seed_for
from simulator.landmark_observations import LandmarkObservation,Landmark,wrap
from simulator.robot import Pose
from experiments.stage_11_engine import local_motion

from experiments.stage_10_engine import DATA,dump,sha
from experiments.stage_13_inputs import build
from experiments.stage_12_inputs import gzwrite

STRATEGIES=['encoder_counts','fixed_EKF','PF_fusion','gated_EKF']
DT=.02

def run(task):
    started=time.perf_counter();bundle=build(task);sensor_time=time.perf_counter()-started;v0=bundle['initial_velocity'];seed=task['seed'];thresholds=task.get('thresholds');MARKS=[Landmark(**z)for z in bundle['landmark_spec']['landmarks']]
    training=task.get('training',False)
    filters={'fixed_EKF':FusionEKF(*v0)}
    if not training:filters.update(PF_fusion=FusionEKF(*v0),gated_EKF=GatedFusionEKF(thresholds,*v0))
    modes=['fixed_EKF'] if training else STRATEGIES
    pf=FusionFastSLAM(Pose(2,2,0),50,seed_for(seed,'stage12_PF'),range_std=.05,bearing_std=.03) if not training else None
    held={n:None for n in filters};anchor=Pose(2,2,0);at=0.;ev=math.hypot(*v0);ew=0.;hist={n:[] for n in modes};frames=[];timings={n:0. for n in modes};used={n:{s:0 for s in ['encoder','gyro','accel','landmark']} for n in modes};gate_rows=[];last_seen={s:-100. for s in ['encoder','gyro','accel','landmark']};intervals={k:[] for k in ['no_landmark_reference','only_inertial_live','encoder_and_imu_stale','all_sources_stale']};pending_interval={k:None for k in intervals};training_nis=[];obs_ess=[];all_ess=[];nis_cursor=0
    restoration=max([f['end_s'] for f in task['scenario']['faults']]+[0.]) or None
    samples=bundle['samples'];steps=len(samples)
    for k,sample in enumerate(samples):
        t=sample['time_s'];gt=sample['gt'];events={e['sensor']:e for e in sample['delivered'] if e['accepted']};annotations=sample['offline_annotations'];capture=sample['raw_lidar'] is not None and (k//10)%max(1,steps//240)==0 or k==steps-1
        if 'encoder' in events:last_seen['encoder']=t
        if 'imu' in events:
            if events['imu']['gyro_available']:last_seen['gyro']=t
            if events['imu']['accel_available']:last_seen['accel']=t
        if 'landmark' in events and events['landmark']['value']:last_seen['landmark']=t
        live={s:t-last_seen[s]<=({'encoder':.1,'landmark':.2}.get(s,.02))+1e-8 for s in last_seen}
        conditions=dict(no_landmark_reference=not live['landmark'],only_inertial_live=not live['encoder'] and not live['landmark'] and(live['gyro'] or live['accel']),encoder_and_imu_stale=not live['encoder'] and not live['gyro'] and not live['accel'],all_sources_stale=not any(live.values()))
        for key,yes in conditions.items():
            if yes and pending_interval[key] is None:pending_interval[key]=t
            elif not yes and pending_interval[key] is not None:intervals[key].append([pending_interval[key],t]);pending_interval[key]=None
        if not training:
            tick=time.perf_counter()
            if 'encoder' in events:
                e=events['encoder'];anchor=integrate(anchor,e['decoded_ds_m'],e['decoded_dtheta_rad']);at=t;ev,ew=e['value'];used['encoder_counts']['encoder']+=1
            encoder=integrate(anchor,ev*(t-at),ew*(t-at));timings['encoder_counts']+=time.perf_counter()-tick
        pf_pre=pf.neff() if pf else None;gate_before=len(filters['gated_EKF'].decisions) if not training else 0
        for name,f in filters.items():
            tick=time.perf_counter()
            if name=='oracle_EKF':
                for e0 in sample['delivered']:
                    if e0['sensor']=='imu' and annotations[str(e0['event_id'])]['accel_unreliable']:held[name]=None
            f.predict(DT,held[name],.05)
            if 'imu' in events:
                e=events['imu'];label=annotations[str(e['event_id'])];oracle=name=='oracle_EKF'
                if e['gyro_available'] and not(oracle and label['gyro_unreliable']):
                    if name=='gated_EKF':f.context=(t,e['event_id'],'gyro',None)
                    f.gyro(e['value'][0]);used[name]['gyro']+=1
                if e['accel_available'] and not(oracle and label['accel_unreliable']):held[name]=e['value'][1:];used[name]['accel']+=1
                elif oracle:held[name]=None
            if 'encoder' in events:
                e=events['encoder'];label=annotations[str(e['event_id'])]
                if not(name=='oracle_EKF' and label['encoder_unreliable']):
                    if name=='gated_EKF':f.context=(t,e['event_id'],'encoder',None)
                    f.encoder(*e['value']);used[name]['encoder']+=1
            if name=='PF_fusion':
                mean,C=local_motion(f,DT);pf.predict_local(mean,C)
            if 'landmark' in events:
                e=events['landmark'];label=annotations[str(e['event_id'])]
                obs=[]
                for z in e['value']:
                    corrupt=label['landmark_labels'].get(str(z['id']),{}).get('corrupted',False)
                    if name=='oracle_EKF' and corrupt:continue
                    obs.append(LandmarkObservation(**z))
                    if name!='PF_fusion':
                        if name=='gated_EKF':f.context=(t,e['event_id'],'landmark',z['id'])
                        f.landmark(obs[-1]);used[name]['landmark']+=1
                if name=='PF_fusion':pf.update(obs);pf_pre=pf.neff();obs_ess.append(pf_pre);pf.resample();used[name]['landmark']+=len(obs)
            timings[name]+=time.perf_counter()-tick
        if training:
            f=filters['fixed_EKF'];training_nis.extend(f.nis[nis_cursor:]);nis_cursor=len(f.nis)
            continue
        for decision in filters['gated_EKF'].decisions[gate_before:]:
            tt,eid,sensor,identifier=decision['context'];label=annotations[str(eid)]
            corrupt=label['encoder_unreliable'] if sensor=='encoder' else label['gyro_unreliable'] if sensor=='gyro' else label['landmark_labels'].get(str(identifier),{}).get('corrupted',False)
            gate_rows.append(dict(time_s=tt,event_id=eid,sensor=sensor,landmark_id=identifier,nis=decision['nis'],threshold=decision['threshold'],dof=decision['dof'],rejected=not decision['accepted'],offline_corrupted=corrupt))
        all_ess.append(pf_pre);snapshot={}
        for name in modes:
            f=filters.get(name)
            if name=='encoder_counts':pose=encoder;P=None
            elif name=='PF_fusion':pose=pf.estimate_pose();P=None
            else:pose=Pose(*f.x[:3]);P=f.P[:3,:3]
            pe=math.hypot(pose.x-gt[0],pose.y-gt[1]);he=wrap(pose.theta-gt[2]);row=dict(time_s=t,gt_x=gt[0],gt_y=gt[1],gt_theta=gt[2],x=pose.x,y=pose.y,theta=pose.theta,position_error_m=pe,heading_error_rad=he,
                encoder_live=int(live['encoder']),gyro_live=int(live['gyro']),accel_live=int(live['accel']),landmark_live=int(live['landmark']),**{key:int(v) for key,v in conditions.items()},
                ess_pre=pf_pre if name=='PF_fusion' else None,landmark_packet_event=int('landmark'in events),resamplings=pf.resamples if name=='PF_fusion' else None,
                pose_covariance_trace=float(np.trace(P)) if P is not None else None)
            geometry=sample['observation_geometry']
            row.update(visible_landmarks=geometry['visible_count'] if geometry else None,geometry_min_eigenvalue_proxy=geometry['minimum_information_eigenvalue_proxy']if geometry else None,delivered_observations=len(events['landmark']['value'])if 'landmark'in events else 0)
            assert all(math.isfinite(v) for v in row.values() if isinstance(v,(float,np.floating))),name
            hist[name].append(row)
            if capture:
                if name=='PF_fusion':
                    assert pf.finite();weights=[p.weight for p in pf.particles];assert abs(sum(weights)-1)<1e-9;maps={str(i):v.tolist() for i,v in pf.estimate_map().items()}
                elif f is not None:
                    assert f.finite(),name;weights=None;maps={str(i):f.x[j:j+2].tolist() for i,j in f.ids.items()}
                else:maps={};weights=None
                snapshot[name]=dict(pose=[pose.x,pose.y,pose.theta],map=maps,weights=weights,ess_post=pf.neff() if name=='PF_fusion' else None,position_covariance=P[:2,:2].tolist() if P is not None else None)
        if capture:frames.append(dict(time_s=t,gt=gt,strategies=snapshot,delivered=sample['delivered'],offline_annotations=annotations,raw_lidar=sample['raw_lidar'],live=live))
    if training:
        return dict(seed=seed,scenario=task['scenario']['name'],nis=training_nis,threshold_training_uses='Observable measurement residuals and covariance only; no ground truth or fault labels',sensor_runtime_s=sensor_time)
    for key,start in pending_interval.items():
        if start is not None:intervals[key].append([start,samples[-1]['time_s']+DT])
    results=[]
    tp=sum(r['rejected'] and r['offline_corrupted'] for r in gate_rows);fp=sum(r['rejected'] and not r['offline_corrupted'] for r in gate_rows);fn=sum(not r['rejected'] and r['offline_corrupted'] for r in gate_rows);tn=len(gate_rows)-tp-fp-fn
    detection=dict(TP=tp,FP=fp,FN=fn,TN=tn,false_positive_rate=fp/(fp+tn) if fp+tn else None,false_negative_rate=fn/(fn+tp) if fn+tp else None,
        definition='Conditional on available gyro/encoder/existing-landmark measurement innovations. Missing packets, new-map initialization and accelerometer control faults have no NIS decision and are not counted as successful detection.',new_landmark_initialization_ungated=True)
    latencies=[]
    for fault in task['scenario']['faults']:
        sensor='encoder' if fault['sensor'].startswith(('encoder','wheel')) else 'gyro' if fault['sensor']=='gyro' else 'landmark' if fault['sensor']=='landmark' else None
        if sensor is None:continue
        decisions=[r for r in gate_rows if r['sensor']==sensor and fault['start_s']<=r['time_s']<fault['end_s'] and r['offline_corrupted']]
        detected=next((r['time_s'] for r in decisions if r['rejected']),None)
        latencies.append(dict(fault_id=fault['fault_id'],sensor=sensor,latency_s=detected-fault['start_s'] if detected is not None else None,detected=detected is not None,evaluable=bool(decisions)))
    for name in modes:
        h=hist[name];f=filters.get(name);rms=lambda key:float(np.sqrt(np.mean([r[key]**2 for r in h])))
        maps=pf.estimate_map() if name=='PF_fusion' else {i:f.x[j:j+2] for i,j in f.ids.items()} if f else {}
        maperr=[float(np.sum((maps[z.id]-[z.x,z.y])**2)) for z in MARKS if z.id in maps];recovery=classify_recovery(h,restoration)
        nis=[v/d for sensor,v,d in f.nis] if f else [];cover=None
        if f and name!='PF_fusion':
            err=np.array([h[-1]['x']-h[-1]['gt_x'],h[-1]['y']-h[-1]['gt_y']]);cover=int(err@np.linalg.solve(f.P[:2,:2],err)<=5.991464547)
        metrics=dict(position_rmse_m=rms('position_error_m'),heading_rmse_rad=rms('heading_error_rad'),final_position_error_m=h[-1]['position_error_m'],maximum_position_error_m=max(r['position_error_m'] for r in h),landmark_map_rmse_m=math.sqrt(sum(maperr)/len(maperr)) if maperr else None,map_coverage=len(maperr)/len(MARKS),
            runtime_s=timings[name],diverged=int(any(all(z['position_error_m']>1 for z in h[j:j+10]) for j in range(len(h)-9))),numerical_failure=0,
            final_pose_inside95=cover,mean_NIS_per_dimension=sum(nis)/len(nis) if nis else None,mean_ESS_all_steps=float(np.mean(all_ess)) if name=='PF_fusion' else None,
            mean_ESS_at_landmark_packet=float(np.mean(obs_ess)) if name=='PF_fusion' and obs_ess else None,degenerate_packet_fraction=sum(v<25 for v in obs_ess)/len(obs_ess) if name=='PF_fusion' and obs_ess else None,resampling_count=pf.resamples if name=='PF_fusion' else None,
            recovery_latency_s=recovery['latency_s'],recovery_success=int(recovery['classification'] in ['already_within_threshold','recovered_after_restoration']) if recovery['classification']!='not_evaluable' else None,
            false_positive_rate=detection['false_positive_rate'] if name=='gated_EKF' else None,false_negative_rate=detection['false_negative_rate'] if name=='gated_EKF' else None,
            detection_latency_mean_s=float(np.mean([z['latency_s'] for z in latencies if z['latency_s'] is not None])) if name=='gated_EKF' and any(z['latency_s'] is not None for z in latencies) else None,
            **{s+'_availability':sum(r[s+'_live'] for r in h)/len(h) for s in ['encoder','gyro','accel','landmark']},
            no_landmark_reference_s=sum(r['no_landmark_reference'] for r in h)*DT,all_sources_stale_s=sum(r['all_sources_stale'] for r in h)*DT)
        visible=[r['visible_landmarks']for r in h if r['visible_landmarks']is not None];geom=[r['geometry_min_eigenvalue_proxy']for r in h if r['geometry_min_eigenvalue_proxy']is not None];gt_return=math.hypot(h[-1]['gt_x']-2,h[-1]['gt_y']-2)
        metrics.update(landmark_count=len(MARKS),mean_visible_landmarks=float(np.mean(visible)),geometric_visibility_fraction=float(np.mean(visible))/len(MARKS),mean_min_information_eigenvalue_proxy=float(np.mean(geom)),delivered_observations=sum(r['delivered_observations']for r in h),gt_final_distance_from_start_m=gt_return,
            return_to_start_error_m=math.hypot(h[-1]['x']-2,h[-1]['y']-2)if gt_return<.05 else None,duration_s=samples[-1]['time_s'])
        p=DATA/f'{task["run_id"]}_{name}.csv'
        if not task.get('probe'):
            with p.open('w',newline='',encoding='utf-8') as out:
                w=csv.DictWriter(out,fieldnames=list(h[0]));w.writeheader();w.writerows(h)
        results.append(dict(strategy=name,csv=str(p),csv_sha256=sha(p) if not task.get('probe') else None,metrics=metrics,recovery=recovery,offered_measurements=used[name],accepted_sensor_updates=f.updates if f else {}))
    meta=dict(task,strategies=results,sample_count=steps,sensor_generation_runtime_s=sensor_time,observability_intervals=intervals,detector_evaluation=detection,detection_latencies=latencies,validation='PASS',numerical_status='PASS',oracle_scope='No oracle strategy evaluated in Stage13; no deployable strategy receives fault labels',restoration_time_s=restoration)
    if task.get('probe'):return meta
    sp=DATA/f'{task["run_id"]}_sensors.json.gz';fp=DATA/f'{task["run_id"]}_frames.json.gz';gp=DATA/f'{task["run_id"]}_gating.json.gz';gzwrite(sp,bundle);gzwrite(fp,frames);gzwrite(gp,gate_rows)
    meta.update(sensor_history=str(sp),sensor_sha256=sha(sp),frames=str(fp),gate_history=str(gp));p=DATA/f'{task["run_id"]}.json';dump(p,meta);return str(p)
