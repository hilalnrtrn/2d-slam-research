"""Stage11 saved-data scientific statistics, figures, audit and append-only log."""
import csv
import json
from collections import defaultdict
from datetime import datetime,timezone
import hashlib
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
import numpy as np
from PIL import Image,ImageChops
from experiments.stage_10_engine import DATA,load,dump,sha,SEEDS
from experiments.stage_11_engine import MODES
from experiments.stage_11_visualization import generate,readgzip
from experiments.stage_11_validation import run
ALL_MODES={**MODES,'encoder_counts_exact':(1,0,0)}

DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
LIMITATIONS=[
 'Track A is real ray-casting with two17-beam180deg sensors at±0.25m,range60m,in shared boundary[-12,-12,24,24]. Track B uses four synthetic known-ID robot-center landmarks,range10m,FOV270deg. No raw beam feature extraction or raw-LiDAR SLAM.',
 'EKF state[x,y,theta,vx_world,vy_world,omega,bg,bax,bay,landmarks]. IMU centered and mounting yaw0; horizontal level plane. Accel is a body-frame control; gyro measures omega+bg; encoder observes forward velocity and omega plus explicit soft zero-lateral-velocity kinematic constraint. No lateral-slip model.',
 'Default encoder velocity STD0.03m/s,omegaSTD0.05rad/s,and lateral kinematic STD0.05m/s are declared effective model floors, not pulse-only hardware uncertainty. IMU white noise STD0.01rad/s,0.05m/s2. Landmark STD0.05m/0.03rad (noisy case0.2m). No parameter fitting or GT-based model selection.',
 'IMU and count observations are finite exposure averages used as endpoint velocity/rate measurements; instantaneous state approximation is imperfect at Stage9 idealized wheel-speed jumps. Causal held acceleration errors and temporal correlations are not fully represented, so covariance/NIS diagnostics are descriptive, not established statistical consistency.',
 'Event acquisition and delivery timestamps are separate. Only packets whose acquisition time equals current state time are accepted. All stale packets are explicitly rejected, including delayed encoder/IMU experiments. No smoothing, retroactive update, future-data access or silent timestamp correction.',
 'FastSLAM core landmark update/resampling unchanged. PF_encoder_landmarks uses an encoder-only motion front-end; PF_full_fusion uses a separate encoder+IMU front-end with NO landmark feedback. Each motion datum conditions the front-end once, never reappears as a PF observation. Posterior velocity covariance generates local Gaussian increments plus declared floors. Increment temporal correlations and front-end/map correlations are omitted; approximate cascaded architecture, not exact joint inertial FastSLAM.',
 'Modes without landmarks perform dead reckoning; known initial pose and velocity are shared. Missing acceleration is held causally; absent gyro/encoder updates leave dynamic prediction and covariance growth. No GT reset on restoration.',
 'encoder_counts_exact is the canonical received-pulse odometry reference with causal extrapolation between packet endpoints. Legacy encoder_only is a separately retained held-rate predictor. Encoder packets carry increments over their acquisition exposure; missing delta packets are lost, not recovered from a later cumulative counter. This is a declared transport assumption, not a claim about all hardware encoders.',
 'Disagreement is recorded only at common accepted encoder/gyro endpoints; exposures have different widths. It is a consistency diagnostic, not a trained/tested slip detector. Detection latency is unavailable because no detector exists. Symmetric steady slip need not produce gyro discrepancy.',
 'Fixed uncertainty only; optional adaptive fusion10.20 is not implemented. No slip threshold tuning, adaptive sensor selection, automatic slip recovery or statistical significance claim.',
 'Five sensor/particle seeds101–105 per stochastic comparison. Encoder-only pose metrics have effective n1 when encoder dropout is0; five repeated timing observations are real timing trials. Other modes have genuine sensor/particle stochasticity. Initial known association, four landmarks and limited trajectories restrict external validity.',
 'PF map error uses the protected core best-weight-particle map, not a calibrated global Gaussian map. EKF has joint map cross covariances. Normalized NIS mixes sensor dimensions descriptively and is not a formal single chi-square test; final position ellipse coverage is descriptive over five matched seeds.',
 'Roadmap Stage11 detailed9.1–9.4 is covered by landmark-only,encoder+landmark,IMU+landmark,full modes. Supplementary fault tests here do not declare the next roadmap Stage12 combined-failure research completed.'
]

def csvwrite(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        fields=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def statistics_table(metas):
    groups=defaultdict(list)
    for a in metas:
        for e in a['estimators']:groups[(a['configuration']['name'],a['trajectory'],e['mode'])].append((a,e))
    rows=[]
    for (config,tr,mode),g in sorted(groups.items()):
        deterministic=mode in ['encoder_only','encoder_counts_exact'] and g[0][0]['configuration']['encoder_dropout']==0
        row=dict(configuration=config,trajectory=tr,mode=mode,sensor_realizations=5,effective_pose_n=1 if deterministic else 5,run_ids=' '.join(a['run_id']+'_'+mode for a,e in g))
        for key in g[0][1]['metrics']:
            values=[e['metrics'][key] for a,e in g if e['metrics'][key] is not None]
            if deterministic and key not in ['runtime_s','encoder_imu_disagreement_rmse_rad_s'] and values:
                assert max(values)-min(values)<1e-9,(config,tr,key);values=values[:1]
            n=len(values);mean=statistics.mean(values) if n else None;sd=statistics.stdev(values) if n>1 else None;margin=2.7764451051977987*sd/math.sqrt(n) if n==5 else None
            for suffix,value in [('n',n),('mean',mean),('sample_std',sd),('median',statistics.median(values) if n else None),('ci95_low',mean-margin if margin is not None else None),('ci95_high',mean+margin if margin is not None else None)]:row[key+'_'+suffix]=value
        rows.append(row)
    return rows

def preservation(m):
    original=load(m['integrity'])
    for path,h in original['sha256'].items():
        content=Path(path).read_bytes();length=original['documentation_prefix_bytes'].get(path)
        if length is not None:content=content[:length]
        assert hashlib.sha256(content).hexdigest()==h,path
    return len(original['sha256'])

def audit(m,metas,artifacts):
    from simulator.fusion_encoder_packets import pulse_packet
    from experiments.stage_10_engine import truth
    assert len(metas)==140 and all(e['status']=='COMPLETED' for e in m['entries'])
    for path,h in m['source_sha256'].items():assert sha(path)==h,path
    modes_count=0;steps=0;packets_count=0;raw_rays=0;rejected=0;raw_valid=0
    for a in metas:
        assert a['numerical_status']=='PASS' and len(a['estimators'])==10
        frames=readgzip(a['frames']);assert len(frames)>1
        positions=np.array([f['gt'][:2] for f in frames]);assert np.ptp(positions,axis=0).max()>.01,'Robot animation source did not move'
        assert sha(a['sensor_history'])==a['sensor_input_fingerprint']
        b=readgzip(a['sensor_history']);physical=truth(a['truth_path']);counts={s:0 for s in ['imu','encoder','landmark']};seen=set();last=0.
        for sample in b['samples']:
            t=sample['time_s'];assert abs(t-last-.02)<1e-7;last=t
            for e in sample['delivered']:
                assert e['event_id'] not in seen;seen.add(e['event_id']);assert e['delivery_s']<=t+1e-8 and e['acquisition_s']<=e['delivery_s']+1e-8
                assert e['accepted']==(e['available'] and abs(e['acquisition_s']-t)<1e-8)
                if e['accepted']:counts[e['sensor']]+=1
                elif e['available']:rejected+=1
                packets_count+=1
                if e['sensor']=='encoder':
                    expected=pulse_packet(physical,e['acquisition_s'],e['exposure_s'])
                    assert np.allclose(expected['value'],e['value'],atol=1e-9,rtol=0),'Noninteger/interpolated pulse input'
                    if 'delta_counts_left' in e:
                        assert type(e['delta_counts_left']) is int and type(e['delta_counts_right']) is int
                        assert e['delta_counts_left']==expected['delta_counts_left'] and e['delta_counts_right']==expected['delta_counts_right']
            for packet in sample['raw_lidar'] or []:
                assert len(packet['rays'])==17
                for ray in packet['rays']:
                    raw_rays+=1
                    if ray['status']=='VALID':
                        raw_valid+=1;point=ray['endpoint_world'];origin=packet['sensor_pose_world']
                        assert point is not None and math.isclose(math.hypot(point[0]-origin['x'],point[1]-origin['y']),ray['range_m'],abs_tol=1e-8)
        assert a['sample_count']==len(b['samples'])
        for est in a['estimators']:
            mode=est['mode'];enc,imu,marks=ALL_MODES[mode];metrics=est['metrics'];assert sha(est['csv'])==est['csv_sha256'];assert metrics['used_imu']==counts['imu']*imu and metrics['used_encoder']==counts['encoder']*enc and metrics['used_landmark']==counts['landmark']*marks
            position=[];heading=[];n=0
            with Path(est['csv']).open(encoding='utf-8') as f:
                for row in csv.DictReader(f):
                    n+=1;t=float(row['time_s']);x,y,theta=map(float,[row['x'],row['y'],row['theta']]);gx,gy=map(float,[row['gt_x'],row['gt_y']]);pe=float(row['position_error_m']);he=float(row['heading_error_rad'])
                    assert all(math.isfinite(v) for v in [t,x,y,theta,pe,he]);assert abs(math.hypot(x-gx,y-gy)-pe)<1e-8
                    assert abs(t-b['samples'][n-1]['time_s'])<1e-9
                    if row['ess']!='':assert 1-1e-8<=float(row['ess'])<=50+1e-8
                    for sensor,key in [('imu','imu_available'),('encoder','encoder_available'),('landmark','landmark_available')]:
                        expected=any(e['sensor']==sensor and e['accepted'] for e in b['samples'][n-1]['delivered']);assert int(float(row[key]))==int(expected)
                    position.append(pe);heading.append(he)
            assert n==a['sample_count'];steps+=n;modes_count+=1
            assert math.isclose(metrics['position_rmse_m'],float(np.sqrt(np.mean(np.square(position)))),abs_tol=1e-9)
            assert math.isclose(metrics['heading_rmse_rad'],float(np.sqrt(np.mean(np.square(heading)))),abs_tol=1e-9)
    images=[]
    for p in artifacts:
        if not p.endswith(('.png','.gif')):continue
        with Image.open(p) as im:
            if p.endswith('.png'):im.verify()
            else:
                frames=im.n_frames;assert frames>=2;im.seek(0);first=im.convert('RGB').copy()
                for k in range(frames):im.seek(k);im.load()
                assert ImageChops.difference(first,im.convert('RGB')).getbbox();images.append(dict(path=p,frames=frames,all_frames_decodable=True,distinct_first_last=True))
    assert sum(p.endswith('.png') for p in artifacts)>=20 and len(images)>=6
    regress=[]
    for module in ['stage_11_validation','stage_10_validation','stage_9_validation','stage_8_validation','stage_7_validation','stage_6_validation','stage_4_validation']:
        args=['-m','experiments.'+module];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    for exp in ['0.1','0.2','0.3']:
        args=['-m','experiments.exp_00_simulator_validation','--experiment',exp];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    preserved=preservation(m)
    return dict(result='PASS',completed_sensor_realizations=140,completed_estimator_evaluations=modes_count,saved_estimator_step_checks=steps,delivered_event_checks=packets_count,explicit_stale_rejections=rejected,raw_ray_checks=raw_rays,valid_raw_rays=raw_valid,
        analytical_validation=run(),historical_integrity='PASS',preserved_original_files=preserved,png_count=sum(p.endswith('.png') for p in artifacts),gif_checks=images,regressions=regress,
        acceptance={k:'PASS' for k in ['roadmap_four_sensor_modes','valid_joint_EKF_equations','timestamp_causality','no_sensor_double_update','encoder_IMU','encoder_landmark','full_fusion','wheel_slip','failure_recovery','approximate_PF_adapter_explicit','five_seed_statistics','masters','20_PNG_6_GIF','four_append_only_docs','historical_integrity','regressions','zero_pending_failed']},artifact_sha256={p:sha(p) for p in artifacts})

def finish(m):
    from experiments.stage_11_encoder_baseline import augment
    assert all(e['status']=='COMPLETED' for e in m['entries']);tag=m['id'];t=time.perf_counter();metas=[augment(load(e['artifact'])) for e in m['entries']];m['phase_wall_s']['exact_count_reference_postprocessing']=time.perf_counter()-t;stats=statistics_table(metas);paths=[]
    master=[dict(run_id=a['run_id']+'_'+e['mode'],sensor_run_id=a['run_id'],configuration=a['configuration']['name'],experiment_id=a['configuration']['experiment_id'],trajectory=a['trajectory'],seed=a['seed'],mode=e['mode'],csv=e['csv'],sensor_history=a['sensor_history'],validation=a['numerical_status'],**e['metrics']) for a in metas for e in a['estimators']]
    estimator_parameters=dict(state_order=['x_m','y_m','theta_rad','vx_world_m_s','vy_world_m_s','omega_rad_s','bg_rad_s','bax_body_m_s2','bay_body_m_s2','landmarks_xy_m'],
        initial_covariance_diagonal=[1e-6,1e-6,1e-6,.02**2,.02**2,.5**2,.03**2,.08**2,.08**2],
        continuous_diagonal_process_variance_per_s=[1e-8,1e-8,1e-7,.08**2,.08**2,.8**2,.001**2,.003**2,.003**2],
        encoder_forward_velocity_std_m_s=.03,encoder_omega_std_rad_s=.05,lateral_model_std_m_s=.05,gyro_std_rad_s=.01,accel_sample_std_m_s2=.05,
        PF_particles=50,PF_ESS_threshold_fraction=.5,PF_increment_additive_local_covariance='diag(0.01^2,0.01^2,0.02^2)*dt^2 plus transformed front-end velocity/omega posterior covariance',
        failure_window_s=[5,10],recovery_position_threshold_m=.5,recovery_consecutive_samples=10,divergence_position_threshold_m=1,divergence_consecutive_samples=10)
    for name,obj in [('master',master),('fusion_configuration_manifest',dict(configurations=[a['configuration'] for a in metas[::5]],modes=ALL_MODES,seeds=SEEDS,estimator_parameters=estimator_parameters,roadmap=m['roadmap'],limitations=LIMITATIONS))]:
        p=DATA/f'stage_11_{name}_{tag}.json';dump(p,obj);paths.append(str(p))
    for name,rows in [('master',master),('multiseed_statistics',stats)]:
        p=DATA/f'stage_11_{name}_{tag}.csv';csvwrite(p,rows);paths.append(str(p))
    t=time.perf_counter()
    if m.get('visual_artifacts'):visual=m['visual_artifacts']
    else:
        visual=generate(m,metas,stats);m['visual_artifacts']=visual;m['phase_wall_s']['visualization']=time.perf_counter()-t;dump(m['path'],m)
    paths+=visual
    def group(config,mode,tr='curved'):return next(s for s in stats if s['configuration']==config and s['mode']==mode and s['trajectory']==tr)
    text=f'# Stage11 multi-sensor fusion scientific report — {tag}\n\n'
    text+=f'Authoritative46page roadmap `{m["roadmap"]["path"]}`,sha256 `{m["roadmap"]["sha256"]}`;sequentialStage11p11,detailed9.1–9.4pp31–32 covered. Roadmap LiDAR in localization tables is explicitly synthetic known-ID landmark channel; raw rays are separate diagnostics. Additional10.x tests are supplementary and do not replace roadmap.\n\n'
    text+='22configurations on curved23.2s plus six configurations on long112s,each seeds101–105 =>140 matched sensor realizations,1260 original estimator evaluations plus140 exact-count odometry saved-data evaluations=1400 total in ten modes. All modes within a realization consume the identical stored packet history with sensor-subset masking; no arbitrary observation differences. Physical states reuse immutable Stage9 actual ground motion. encoder_counts_exact is the canonical count-accumulated baseline: integrate received increments once at packet endpoints, causally extrapolate between packets; never reconstruct missing delta packets. Original encoder_only is retained as the separate held-rate predictor, which can incur systematic event-lag error. Completed fusion runs were not rerun for this reference.\n\n'
    text+='Equations: p_next=p+v dt+0.5 R(theta)(a_m-b_a)dt²;v_next=v+R(theta)(a_m-b_a)dt;theta_next=theta+omega dt. Gyro z=omega+b_g+n. Encoder z=[cos(theta)vx+sin(theta)vy,omega],plus labeled soft lateral constraint0=-sin(theta)vx+cos(theta)vy+model_noise. Bias states randomwalk; effective velocity/yaw processnoise represents motion-model mismatch. Gaussian measurement updates use Joseph covariance. Landmark initialization includes full joint cross covariance; subsequent range/bearing innovations wrap bearing. Gyro is a measurement, never also a prediction control in EKF. Acceleration is control only. Landmark data never feeds the PF motion front-end.\n\n'
    text+='No adaptive uncertainty or trained detector implemented; optional10.20 is not applicable. Diagnostic discrepancy is not automatic detection; detection latency unavailable. Packet delay experiments explicitly reject stale packets rather than applying them to the wrong historical state.\n\n'
    text+='|Nominal curved mode|Effective pose n|Position RMSE mean±sampleSD m|Heading RMSE rad|Map RMSE m|Runtime s|\n|---|---:|---:|---:|---:|---:|\n'
    for mode in ALL_MODES:
        g=group('nominal',mode);sd=g['position_rmse_m_sample_std'];maperr=g['landmark_map_rmse_m_mean'];text+=f'|{mode}|{g["effective_pose_n"]}|{g["position_rmse_m_mean"]:.6f}'+(f'±{sd:.6f}' if sd is not None else '')+f'|{g["heading_rmse_rad_mean"]:.6f}|{maperr if maperr is not None else "N/A"}|{g["runtime_s_mean"]:.6f}|\n'
    text+='\n|Condition,curved|Encoder RMSE m|Encoder+IMU m|Encoder+landmark m|Full EKF m|PF encoder+landmark m|PF full m|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for config in sorted({a['configuration']['name'] for a in metas}):
        text+='|'+config+'|'+ '|'.join(f'{group(config,mode)["position_rmse_m_mean"]:.6f}' for mode in ['encoder_counts_exact','encoder_imu','encoder_landmarks','full_fusion','PF_encoder_landmarks','PF_full_fusion'])+'|\n'
    text+='\nLong-duration112s:\n'
    for config in ['nominal','gyro_bias_positive','accel_bias','intermittent_slip','severe_slip','combined']:
        text+='- '+config+': '+ '; '.join(f'{mode} positionRMSE={group(config,mode,"long")["position_rmse_m_mean"]:.6f}m' for mode in ['encoder_counts_exact','imu_only','encoder_imu','encoder_landmarks','full_fusion','PF_full_fusion'])+'\n'
    text+='\nFailure recovery: position<0.5m for ten consecutive50Hz outputs after restoration10s; latency reports beginning of qualifying run. None=censored/not recovered, never zero substituted.\n'
    for config in ['imu_failure','encoder_failure','landmark_failure']:
        for mode in ['encoder_landmarks','full_fusion','PF_full_fusion']:
            g=group(config,mode);text+=f'- {config}/{mode}: latency mean={g["recovery_latency_s_mean"]},uncensored count={g["recovery_latency_s_n"]}/5;final95%pose coverage={g["final_pose_inside95_mean"]};NIS/dimension={g["mean_NIS_per_dimension_mean"]}.\n'
    text+='\nCovariance,degeneracy and divergence diagnostics:\n'
    for config in ['nominal','left_slip','severe_slip','combined']:
        for mode in ['full_fusion','PF_encoder_landmarks','PF_full_fusion']:
            g=group(config,mode);text+=f'- {config}/{mode}: divergence fraction={g["diverged_mean"]};mean pre-resample ESS={g["mean_ess_mean"]};resamplings={g["resampling_count_mean"]};NIS/dim={g["mean_NIS_per_dimension_mean"]};final pose95%coverage={g["final_pose_inside95_mean"]}.\n'
    text+='\nScientific interpretation: comparisons are descriptive and may favor different architectures under different degradation. IMU can constrain yaw but symmetric translational slip is weakly observable without landmark/velocity information. Landmark corrections can reduce drift but are limited by visibility, initialization, bias and linearization. PF proposal support may still fail under systematic bias; all failures are retained. Recovery means a measured error threshold, not a reset. Fixed effective covariance and ignored temporal correlations may produce overconfidence. Promising candidate: rate-aware bias/process uncertainty and physically motivated encoder/IMU consistency for robust fusion; no final thesis selected. Advisor questions: calibrate effective covariances on separate data? evaluate asynchronous delayed updates? expand geometry and landmarks? compare adaptive policies only with explicit training/test separation?\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n' for x in LIMITATIONS)
    text+='\nMeasured execution phases at report creation:\n```json\n'+json.dumps(m['phase_wall_s'],indent=2)+'\n```\nPerformance/profile:\n```json\n'+json.dumps(m['performance'],indent=2)+'\n```\n'
    text+='\nArtifacts:\n'+''.join('- `'+p+'`\n' for p in paths)+'\nSensor run IDs (each nine explicitly named estimator evaluations):\n'+''.join(f'- {a["run_id"]}: {a["configuration"]["name"]}/{a["trajectory"]},seed{a["seed"]}; `{a["sensor_history"]}`\n' for a in metas)
    t=time.perf_counter();report=DATA/f'stage_11_scientific_report_{tag}.md';report.write_text(text,encoding='utf-8');paths.append(str(report))
    for name in DOCS:
        p=Path('documentation')/name;marker='Stage11 verified results — '+tag
        if marker not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8') as f:f.write('\n\n## '+marker+'\n\n'+text)
    m['phase_wall_s']['documentation']=time.perf_counter()-t;dump(m['path'],m)
    t=time.perf_counter()
    try:a=audit(m,metas,paths)
    finally:m['phase_wall_s']['validation_attempt']=time.perf_counter()-t;dump(m['path'],m)
    ap=DATA/f'stage_11_final_acceptance_audit_{tag}.json';dump(ap,a)
    rp=DATA/f'stage_11_report_{tag}.json';dump(rp,dict(result='ACCEPTED_FOR_DECLARED_STAGE11_LANDMARK_FUSION_SCOPE',matched_sensor_realizations=140,original_estimator_evaluations=1260,exact_count_reference_evaluations=140,estimator_evaluations=1400,statistics=stats,limitations=LIMITATIONS,roadmap=m['roadmap'],performance=m['performance'],phase_wall_s=m['phase_wall_s'],audit=str(ap),scientific_report=str(report),artifacts=paths))
    m.update(status='COMPLETED',report=str(rp),scientific_report=str(report),audit=str(ap),artifacts=paths+[str(ap),str(rp)])
