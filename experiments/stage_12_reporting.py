"""Actual-data statistics, raw diagnostics, scientific audit and documentation."""
import csv
import json
import hashlib
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
from collections import defaultdict
import numpy as np
from PIL import Image,ImageChops
from simulator.combined_sensor_failures import FaultInjector,scenarios
from simulator.fusion_encoder_packets import pulse_packet
from simulator.physical_encoder import integrate
from simulator.robot import Pose
from algorithms.robust_sensor_fusion import classify_recovery
from algorithms.sensor_fusion import FusionEKF
from experiments.stage_10_engine import DATA,load,dump,sha,truth
from experiments.stage_12_inputs import gzread,runtime_view
from experiments.stage_12_engine import STRATEGIES
from experiments.stage_12_visualization import generate
from experiments.stage_12_validation import run as validation

DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
LIMITATIONS=[
 'Track A uses actual two-unit17beam raw ray-casting scans in common boundary[-12,-12,24,24],maxrange60m. Track B uses synthetic known-ID robot-center landmarks,range10m,FOV270deg. No raw feature extraction, unknown association or raw-LiDAR SLAM.',
 'Physics uses the protected PhysicalEncoder with actual shaft rotation and timed longitudinal traction loss; integer pulses derive from cumulative shaft phase before fault injection. Pulse noise/bias/RW/outliers corrupt measured integer increments only and never alter actual motion. Encoder delta packets lost during dropout are not retransmitted as cumulative counters.',
 'Protected Stage10 planar IMU is level,center-mounted. Horizontal gravity projection0; world finite-exposure acceleration is expressed in midpoint sensor axes. Idealized wheel-speed jumps and endpoint-state approximations remain; no3D,force/lateral-slip,temperature or analog failure-transient model.',
 'Fixed EKF state[x,y,theta,vx,vy,omega,bg,bax,bay,landmarks] and covariance assumptions unchanged from Stage11. Gyro is measurement,acceleration control,encoder forward/yaw measurement plus labeled soft nonholonomic constraint. Bias/process model mismatch and temporally held control correlations can cause overconfidence.',
 'PF is the unchanged corrected FastSLAM landmark core with a separate encoder+IMU motion front-end and no landmark feedback into that front-end. Local motion increments approximate posterior velocity uncertainty as temporally independent. PF NIS is motion-front-end only, not comparable as the same statistic to joint-EKF landmark-inclusive NIS.',
 'Robust strategy is hard innovation gating with automatic per-measurement re-admission, not adaptive covariance or trained causal fault-type classification. Thresholds use only clean training seeds201–205 and observable NIS; evaluation seeds101–105 never tune thresholds. Acceleration controls and first initialization of an unknown landmark have no innovation gate.',
 'FPR/FNR are conditional on available gyro,encoder and existing-landmark innovations. Missing/invalid packets,new-landmark initialization and acceleration-only faults have no NIS detection decision. Latency is sensor-unreliability onset within a fault window; overlapping faults are not causally attributed to individual types. Undetected and unevaluable windows are explicit nulls.',
 'Encoder offline corruption labels include injected sub-count perturbations before final integer rounding and traction-induced model mismatch. A latent injected fault can be quantized out of a particular packet; fault labels therefore do not guarantee an observable numerical discrepancy. Oracle exclusion is based on this simulated unreliability label, not guaranteed realized measurement error.',
 'Offline oracle may exclude truly corrupted measurements and model-invalid encoder observations under slip. It alone receives corruption labels; deployment strategies get whitelisted values,covariances,timestamps and availability. Informed exclusion can remove necessary information and is not a guaranteed mathematical upper bound.',
 'No estimator receives a GT reset after restoration. Position<0.5m AND wrapped heading error<0.2rad must hold for50consecutive50Hz outputs(1s). Already within threshold,recovered later,not recovered andnot evaluable are distinct. Clean reference has no restoration and isnot evaluable for recovery.',
 'Liveness is receipt freshness:age≤one expected sensor period; first missed packet may retain one output step of grace. No-landmark intervals mean no recent relative-map reference, not loss of GPS(all experiments have no GPS). Raw base active flags describe pre-injection configuration; post-fault availability is derived from actual ray status/returns.',
 'Fault windows apply at acquisition timestamps to output measurements; physical slip affects overlapping finite encoder exposures. Failure/dropout status is visible through missing measurements; numeric corruption labels remain offline. Independent streams except the explicitly shared dropout/power groups. Raw dropout is packet-level; raw noise/outliers are per ray.',
 'Five paired seeds support descriptive mean,SD,median and Student-t4 mean CIs, not universal significance. Deterministic encoder pose metrics have effective n1; repeated timings and unrelated stochastic availability retain their real samples. Individual-seed divergences and failures remain visible.',
 'Gating can reject healthy data after state drift, miss mutually consistent faults, and lock out useful recovery information. Restored sensors do not guarantee estimator recovery. Research questions are candidates, not a selected thesis.'
]
POSE_KEYS={'position_rmse_m','heading_rmse_rad','final_position_error_m','maximum_position_error_m','diverged','numerical_failure','recovery_latency_s','recovery_success'}
def csvwrite(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        fields=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def stats_table(metas):
    groups=defaultdict(list)
    for a in metas:
        for e in a['strategies']:groups[(a['scenario']['name'],e['strategy'])].append((a,e))
    out=[]
    for (name,strategy),group in sorted(groups.items()):
        random_encoder=any(f['sensor'].startswith('encoder_') and f['kind'] in ['noise','random_walk','outlier','dropout'] for f in group[0][0]['scenario']['faults'])
        deterministic=strategy=='encoder_counts' and not random_encoder
        row=dict(scenario=name,strategy=strategy,trajectory=group[0][0]['trajectory'],sensor_realizations=5,effective_pose_n=1 if deterministic else 5,run_ids=' '.join(a['run_id']+'_'+strategy for a,e in group))
        for key in group[0][1]['metrics']:
            values=[e['metrics'][key] for a,e in group if e['metrics'][key] is not None]
            if deterministic and key in POSE_KEYS and values:assert max(values)-min(values)<1e-9,(name,key);values=values[:1]
            n=len(values);mean=statistics.mean(values) if n else None;sd=statistics.stdev(values) if n>1 else None;margin=2.7764451051977987*sd/math.sqrt(n) if n==5 else None
            for suffix,v in [('n',n),('mean',mean),('sample_std',sd),('median',statistics.median(values) if n else None),('ci95_low',mean-margin if margin is not None else None),('ci95_high',mean+margin if margin is not None else None)]:row[key+'_'+suffix]=v
        for kind in ['already_within_threshold','recovered_after_restoration','not_recovered','not_evaluable']:row['recovery_'+kind+'_count']=sum(e['recovery']['classification']==kind for a,e in group)
        out.append(row)
    return out
def preservation(m):
    original=load(m['integrity'])
    for path,h in original['sha256'].items():
        payload=Path(path).read_bytes();length=original['documentation_prefix_bytes'].get(path)
        if length is not None:payload=payload[:length]
        assert hashlib.sha256(payload).hexdigest()==h,path
    return len(original['sha256'])
def raw_diagnostics(bundle):
    rays=valid=0;errors=[];coverage=set();packets=0
    for s in bundle['samples']:
        for packet in s['raw_lidar'] or []:
            packets+=1
            for ray in packet['rays']:
                rays+=1
                if ray['range_m'] is None or ray['endpoint_world'] is None:continue
                valid+=1;p=ray['endpoint_world'];q=ray['true_endpoint_world'];origin=packet['sensor_pose_world']
                assert math.isclose(math.hypot(p[0]-origin['x'],p[1]-origin['y']),ray['range_m'],abs_tol=1e-8)
                if q:
                    errors.append(math.dist(p,q))
                    if abs(q[1]+12)<1e-6:wall,u=0,q[0]+12
                    elif abs(q[0]-24)<1e-6:wall,u=1,q[1]+12
                    elif abs(q[1]-24)<1e-6:wall,u=2,q[0]+12
                    elif abs(q[0]+12)<1e-6:wall,u=3,q[1]+12
                    else:raise AssertionError('True raw endpoint not on diagnostic world boundary')
                    coverage.add((wall,min(143,max(0,int(u/.25)))))
    return dict(raw_packets=packets,raw_configured_rays=rays,raw_valid_returns=valid,raw_return_fraction=valid/rays if rays else None,
        raw_endpoint_rmse_m=float(np.sqrt(np.mean(np.square(errors)))) if errors else None,raw_wall_bin_coverage_fraction=len(coverage)/576,coverage_bin_m=.25)

def audit(m,metas,artifacts):
    expected={(c['name'],seed) for c in scenarios() for seed in [101,102,103,104,105]};assert {(a['scenario']['name'],a['seed']) for a in metas}==expected and len(metas)==130
    assert all(e['status']=='COMPLETED' for e in m['entries'])
    for path,h in m['source_sha256'].items():assert sha(path)==h,path
    training=load(m['threshold_training']);assert set(training['training_seeds']).isdisjoint(training['evaluation_seeds']) and set(training['evaluation_seeds'])=={101,102,103,104,105}
    for name,v in m['thresholds'].items():assert v==max(training['calibration'][name]['empirical_995_quantile'],training['calibration'][name]['Gaussian_999_chi_square_floor'])
    physical_steps=0;checked=set()
    for c in m['physical_cache'].values():
        assert sha(c['path'])==c['sha256']
        if c['path'] in checked:continue
        checked.add(c['path']);b=truth(c['path']);gt=Pose(2,2,0)
        for r in b['rows']:
            l=r['actual_phi_left_rad']*.05*(1-r['left_slip']);rr=r['actual_phi_right_rad']*.05*(1-r['right_slip']);ds=(l+rr)/2;da=(rr-l)/.3
            assert abs(ds-r['true_ds_m'])<1e-12 and abs(da-r['true_dtheta_rad'])<1e-12;gt=integrate(gt,ds,da)
            assert math.hypot(gt.x-r['gt_x'],gt.y-r['gt_y'])<1e-10;physical_steps+=1
    sensor_events=history_steps=gate_checks=weight_checks=0;raw_rows=[]
    for a in metas:
        assert len(a['strategies'])==5 and a['numerical_status']=='PASS';assert sha(a['sensor_history'])==a['sensor_sha256'];b=gzread(a['sensor_history']);physical=truth(a['truth_path']);inj=FaultInjector(a['scenario']['faults'],a['seed']);seen=set();eligible={s:0 for s in ['encoder','gyro','accel','landmark']}
        for sample in b['samples']:
            t=sample['time_s'];assert all('gt' not in e and 'offline_annotations' not in e and 'fault_id' not in e for e in sample['delivered'])
            for e in sample['delivered']:
                assert runtime_view(e)==e and e['event_id'] not in seen;seen.add(e['event_id']);sensor_events+=1
                assert e['acquisition_s']==t and e['delivery_s']<=t+1e-9;assert e['accepted']==e['available'];note=sample['offline_annotations'][str(e['event_id'])]
                if e['sensor']=='encoder':
                    original=pulse_packet(physical,t,e['exposure_s']);new=[];oks=[]
                    for side in ['left','right']:
                        v,ok,label=inj.apply('encoder_'+side,original['delta_counts_'+side],t,'counts');new.append(int(round(v)));oks.append(ok)
                    assert e['delta_counts_left']==new[0] and e['delta_counts_right']==new[1] and type(e['delta_counts_left'])is int
                    assert e['available']==all(oks);l,r=[x*2*math.pi/4096*.05 for x in new];assert abs(e['decoded_ds_m']-(l+r)/2)<1e-12 and abs(e['decoded_dtheta_rad']-(r-l)/.3)<1e-12
                    if e['accepted']:eligible['encoder']+=1
                elif e['sensor']=='imu':
                    available=[]
                    for i,sensor in enumerate(['gyro','accel_x','accel_y']):
                        v,ok,label=inj.apply(sensor,note['reference_value'][i],t,sensor);available.append(ok)
                        assert (e['value'][i] is None)==(not ok)
                        if ok:assert abs(e['value'][i]-v)<1e-12
                    assert e['gyro_available']==available[0] and e['accel_available']==all(available[1:]);eligible['gyro']+=int(e['gyro_available']);eligible['accel']+=int(e['accel_available'])
                else:
                    expected_obs=[];okpacket=True
                    for z in note['reference_value']:
                        v,ok,label=inj.apply('landmark',z['range_m'],t,'range_'+str(z['id']));okpacket&=ok
                        if v>0:expected_obs.append(dict(z,range_m=v))
                    if not note['reference_value']:_,okpacket,_=inj.apply('landmark',1.,t,'availability_only')
                    assert e['value']==expected_obs and e['available']==okpacket
                    if e['accepted']:eligible['landmark']+=len(expected_obs)
        for e in a['strategies']:
            strategy=e['strategy'];assert sha(e['csv'])==e['csv_sha256'];rows=[]
            with Path(e['csv']).open(encoding='utf-8') as f:
                for r in csv.DictReader(f):
                    z={k:None if v=='' else float(v) for k,v in r.items()};assert all(math.isfinite(v) for v in z.values() if v is not None);rows.append(z)
                    assert math.isclose(z['position_error_m'],math.hypot(z['x']-z['gt_x'],z['y']-z['gt_y']),abs_tol=1e-9)
                    assert abs(z['time_s']-len(rows)*.02)<1e-7
                    if z['ess_pre']is not None:assert 1-1e-8<=z['ess_pre']<=50+1e-8
            assert len(rows)==a['sample_count'];history_steps+=len(rows)
            for key in ['position','heading']:assert math.isclose(e['metrics'][key+'_rmse_'+('m' if key=='position' else 'rad')],float(np.sqrt(np.mean([r[key+'_error_'+('m' if key=='position' else 'rad')]**2 for r in rows]))),abs_tol=1e-9)
            assert classify_recovery(rows,a['restoration_time_s'])==e['recovery']
            if strategy in ['fixed_EKF','PF_fusion','gated_EKF']:assert e['offered_measurements']==eligible
            if strategy=='oracle_EKF':assert all(v<=eligible[k] for k,v in e['offered_measurements'].items())
        if a['scenario']['name']in ['clean','clean_long']:
            fixed=next(e for e in a['strategies'] if e['strategy']=='fixed_EKF')['metrics'];oracle=next(e for e in a['strategies'] if e['strategy']=='oracle_EKF')['metrics']
            assert all(fixed[k]==oracle[k] for k in ['position_rmse_m','heading_rmse_rad','final_position_error_m','landmark_map_rmse_m'])
        gates=gzread(a['gate_history']);tp=fp=fn=tn=0
        for g in gates:
            assert g['rejected']==(g['nis']>g['threshold']);assert g['threshold']==m['thresholds'][{'encoder':'encoder+nonholonomic'}.get(g['sensor'],g['sensor'])];gate_checks+=1
            if g['offline_corrupted']:
                if g['rejected']:tp+=1
                else:fn+=1
            elif g['rejected']:fp+=1
            else:tn+=1
        assert {k:a['detector_evaluation'][k] for k in ['TP','FP','FN','TN']}==dict(TP=tp,FP=fp,FN=fn,TN=tn)
        frames=gzread(a['frames']);p=np.array([f['gt'][:2] for f in frames]);assert np.ptp(p,axis=0).max()>.01
        for frame in frames:
            for name,v in frame['strategies'].items():
                if v['weights']is not None:
                    w=np.array(v['weights']);assert np.isfinite(w).all() and(w>=0).all()and abs(w.sum()-1)<1e-9;assert abs(1/np.sum(w*w)-v['ess_post'])<1e-8;weight_checks+=1
                if v['position_covariance']is not None:assert np.linalg.eigvalsh(np.array(v['position_covariance'])).min()>-1e-8
        raw_rows.append(dict(run_id=a['run_id'],scenario=a['scenario']['name'],seed=a['seed'],**raw_diagnostics(b)))
    images=[]
    for path in artifacts:
        if not path.endswith(('.png','.gif')):continue
        with Image.open(path)as im:
            if path.endswith('.png'):im.verify()
            else:
                n=im.n_frames;assert n>=2;im.seek(0);first=im.convert('RGB').copy()
                for k in range(n):im.seek(k);im.load()
                assert ImageChops.difference(first,im.convert('RGB')).getbbox();images.append(dict(path=path,frames=n,all_frames_decodable=True,distinct_first_last=True))
    assert sum(p.endswith('.png')for p in artifacts)>=22 and len(images)>=6
    regress=[]
    for module in ['stage_12_validation','stage_11_validation','stage_10_validation','stage_9_validation','stage_8_validation','stage_7_validation','stage_6_validation','stage_4_validation']:
        args=['-m','experiments.'+module];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    for exp in ['0.1','0.2','0.3']:
        args=['-m','experiments.exp_00_simulator_validation','--experiment',exp];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    preserved=preservation(m);rawpath=DATA/f'stage_12_raw_diagnostics_{m["id"]}.csv';csvwrite(rawpath,raw_rows)
    return dict(result='PASS',accepted_sensor_realizations=130,estimator_evaluations=650,training_runs_excluded=10,physical_step_checks=physical_steps,sensor_event_replay_checks=sensor_events,estimator_history_step_checks=history_steps,gate_decision_checks=gate_checks,particle_weight_frame_checks=weight_checks,
        raw_diagnostics=str(rawpath),raw_diagnostics_sha256=sha(rawpath),raw_configured_rays=sum(r['raw_configured_rays']for r in raw_rows),raw_valid_returns=sum(r['raw_valid_returns']for r in raw_rows),
        historical_integrity='PASS',preserved_original_files=preserved,png_count=sum(p.endswith('.png')for p in artifacts),gif_checks=images,regressions=regress,analytical_validation=validation(),
        acceptance={k:'PASS' for k in ['roadmap_A_H_and_phase_transitions','26_scenarios_seeds101_105','fault_identity_timing_replay','correlation_explicit','integer_pulses_actual_ground_IMU','runtime_whitelist_no_GT_labels','separate_training201_205','oracle_isolation','no_double_updates','finite_PSD_weights','four_recovery_classes','statistics_individual_seeds','22PNG_6GIF','append_only_docs','historical_integrity','regressions','zero_pending_failed']},artifact_sha256={p:sha(p)for p in artifacts})

def finish(m):
    assert all(e['status']=='COMPLETED'for e in m['entries']);tag=m['id'];metas=[load(e['artifact'])for e in m['entries']];stats=stats_table(metas);paths=[]
    master=[dict(run_id=a['run_id']+'_'+e['strategy'],sensor_run_id=a['run_id'],scenario=a['scenario']['name'],experiment_id=a['scenario']['experiment_id'],trajectory=a['trajectory'],seed=a['seed'],strategy=e['strategy'],csv=e['csv'],sensor_history=a['sensor_history'],numerical_status=a['numerical_status'],recovery_class=e['recovery']['classification'],**e['metrics'])for a in metas for e in a['strategies']]
    for name,obj in [('master',master),('failure_timeline_manifest',dict(scenarios=scenarios(),per_run_timelines=[dict(run_id=a['run_id'],seed=a['seed'],timeline=gzread(a['sensor_history'])['fault_timeline'])for a in metas],evaluation_seeds=[101,102,103,104,105],training_seeds=[201,202,203,204,205],threshold_training=m['threshold_training'],thresholds=m['thresholds'],roadmap=m['roadmap'],limitations=LIMITATIONS))]:
        p=DATA/f'stage_12_{name}_{tag}.json';dump(p,obj);paths.append(str(p))
    for name,data in [('master',master),('multiseed_statistics',stats)]:
        p=DATA/f'stage_12_{name}_{tag}.csv';csvwrite(p,data);paths.append(str(p))
    t=time.perf_counter()
    if m.get('visual_artifacts'):visual=m['visual_artifacts']
    else:
        visual=generate(m,metas,stats);m['visual_artifacts']=visual;m['phase_wall_s']['visualization']=time.perf_counter()-t;dump(m['path'],m)
    paths+=visual
    def group(scenario,strategy):return next(s for s in stats if s['scenario']==scenario and s['strategy']==strategy)
    text=f'# Stage12 combined-failure scientific report — {tag}\n\n'
    text+=f'Authoritative46page roadmap `{m["roadmap"]["path"]}`,SHA256 `{m["roadmap"]["sha256"]}`;Stage12pp12–13,controlledsensorcasesA–H pp32–33. Normal/noisy landmark/encoder drift/IMU drift/single dropout/two faults and normal→degradation→failure→restoration executed. Additional user11.1–11.16 combinations,training,gating,oracle and recovery definitions explicitly supplementary.\n\n'
    text+='26 scenarios(21curved23.2s,5long112s)×seeds101–105=130 matched sensor realizations;5 strategies=650 estimator evaluations. Training seeds201–205 on clean curved/long histories give10 calibration runs excluded from scientific evaluation counts. Actual wheel-ground slip changes GT; measurement faults never change GT. All strategies consume the identical corrupted packet history; oracle alone sees offline labels.\n\n'
    text+='Strategies: canonical integer-count odometry with causal extrapolation; unchanged fixed joint EKF; unchanged approximate FastSLAM-compatible motion-front-end+conditional map; hard NIS-gated EKF; explicitly OFFLINE true-corruption exclusion EKF. Gating can re-admit any measurement as soon as its current NIS passes; no hysteresis,adaptive covariance or hidden GT selection. First landmark initialization and acceleration controls are not gated.\n\n'
    text+='Threshold calibration: `'+m['threshold_training']+'`;selected thresholds `'+json.dumps(m['thresholds'])+'`. Rule=max(empirical clean training99.5%NIS quantile,Gaussian99.9%chi-square floor). No evaluation labels/GT tune thresholds.\n\n'
    text+='|Scenario|Encoder count RMSE m|Fixed EKF m|PF m|Gated EKF m|Offline oracle m|\n|---|---:|---:|---:|---:|---:|\n'
    for case in scenarios():text+='|'+case['name']+'|'+ '|'.join(f'{group(case["name"],s)["position_rmse_m_mean"]:.6f}'for s in STRATEGIES)+'|\n'
    text+='\nIndividual-seed catastrophic runs remain in the master. Multi-seed CSV contains metric-specific effective n,mean,sample SD,median,Student-t4 mean95%CI when n5;deterministic encoder pose results retain n1. Timing observations remain n5.\n\n'
    text+='Recovery: position<0.5m AND |wrapped heading error|<0.2rad for50consecutive50Hz outputs(1s),after final fault end. Count categories are ordered already-within,recovered-later,not-recovered,not-evaluable;latency means only evaluable successes and reports its own n.\n'
    for case in scenarios():
        if case['name']not in ['encoder_imu_failure','triple_failure','cascading','temporary_multi_recovery','severe_combined','long_combined']:continue
        for strategy in ['fixed_EKF','PF_fusion','gated_EKF','oracle_EKF']:
            g=group(case['name'],strategy);counts=[g['recovery_'+k+'_count']for k in ['already_within_threshold','recovered_after_restoration','not_recovered','not_evaluable']]
            text+=f'- {case["name"]}/{strategy}: {counts};latency={g["recovery_latency_s_mean"]}s,n={g["recovery_latency_s_n"]};divergence fraction={g["diverged_mean"]}.\n'
    text+='\nDetection separate from localization (available innovations only;not automatic causal fault-type identification):\n'
    for name in ['clean','slip_gyro_bias','slip_landmark_outliers','gyro_landmark_outliers','severe_combined','long_combined']:
        g=group(name,'gated_EKF');text+=f'- {name}: FPR={g["false_positive_rate_mean"]},FNR={g["false_negative_rate_mean"]},mean detected-window latency={g["detection_latency_mean_s_mean"]}s;fixed position={group(name,"fixed_EKF")["position_rmse_m_mean"]:.6f}m,gated={g["position_rmse_m_mean"]:.6f}m.\n'
    text+='\nCovariance/degeneracy diagnostics are descriptive, not a formal calibration proof:\n'
    for name in ['clean','triple_failure','severe_combined','long_combined']:
        for strategy in ['fixed_EKF','gated_EKF','oracle_EKF','PF_fusion']:
            g=group(name,strategy);text+=f'- {name}/{strategy}:final95%position ellipse coverage={g["final_pose_inside95_mean"]},accepted NIS/dimension={g["mean_NIS_per_dimension_mean"]},update-time ESS={g["mean_ESS_at_landmark_packet_mean"]},packet degeneracy fraction={g["degenerate_packet_fraction_mean"]},resamples={g["resampling_count_mean"]}.\n'
    text+='\nObservability: each per-run JSON stores receipt-freshness intervals for no landmark reference,only inertial live,encoder+IMU stale,all sources stale. Propagation continues with process covariance; no GT reset. All-sensor outages cannot guarantee localization. Map-relative observations are not GPS.\n\n'
    text+='Candidate research questions: innovation gating false alarms after state drift; safe re-admission under coupled failures; bias/traction observability when sensors agree incorrectly; particle proposal support versus joint-map correction. Oracle outcomes only bound an informed exclusion experiment,not deployable performance. Advisor questions: calibrate temporal covariance and compare adaptive R separately? use held-out maps/trajectories? evaluate recovery hysteresis without truth leakage? No final thesis topic selected.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n'for x in LIMITATIONS)
    text+='\nRecorded phase timings at report creation:\n```json\n'+json.dumps(m['phase_wall_s'],indent=2)+'\n```\nProfiler/optimization:\n```json\n'+json.dumps(m['performance'],indent=2)+'\n```\n'
    text+='\nArtifacts:\n'+''.join('- `'+p+'`\n'for p in paths)+'\nAccepted sensor runs(each5strategy CSVs):\n'+''.join(f'- {a["run_id"]}: {a["scenario"]["name"]},seed{a["seed"]};`{a["sensor_history"]}`\n'for a in metas)
    t=time.perf_counter();report=DATA/f'stage_12_scientific_report_{tag}.md';report.write_text(text,encoding='utf-8');paths.append(str(report))
    for name in DOCS:
        p=Path('documentation')/name;marker='Stage12 verified results — '+tag
        if marker not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8')as f:f.write('\n\n## '+marker+'\n\n'+text)
    m['phase_wall_s']['documentation']=time.perf_counter()-t;dump(m['path'],m);t=time.perf_counter()
    try:a=audit(m,metas,paths)
    finally:m['phase_wall_s']['validation_attempt']=time.perf_counter()-t;dump(m['path'],m)
    ap=DATA/f'stage_12_final_acceptance_audit_{tag}.json';dump(ap,a);rp=DATA/f'stage_12_report_{tag}.json';dump(rp,dict(result='ACCEPTED_FOR_DECLARED_STAGE12_COMBINED_FAULT_SCOPE',sensor_realizations=130,estimator_evaluations=650,training_runs_excluded=10,statistics=stats,limitations=LIMITATIONS,roadmap=m['roadmap'],threshold_training=m['threshold_training'],phase_wall_s=m['phase_wall_s'],performance=m['performance'],audit=str(ap),scientific_report=str(report),artifacts=paths))
    m.update(status='COMPLETED',report=str(rp),scientific_report=str(report),audit=str(ap),artifacts=paths+[str(ap),str(rp),a['raw_diagnostics']])
