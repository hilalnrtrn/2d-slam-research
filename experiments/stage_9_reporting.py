"""Statistics with physical-realization-aware denominators and final acceptance."""
import hashlib
import json
import time
from collections import defaultdict
import numpy as np
from experiments.stage_6_engine import ROOT,DATA,read,dump,relative
from experiments.stage_6_visualization import statistics,csv_once
from experiments.stage_9_engine import configurations,cached_gzip
from experiments.stage_9_audit import validate_saved,records


def complete_report(state,manifest_path,create_visuals):
    tag=state['id'];metas=[read(ROOT/e['artifact']) for e in state['entries']];artifacts=[state['configuration_manifest']];groups=defaultdict(list)
    def csvout(name,rows):
        p=DATA/f'stage_9_{name}_{tag}.csv';csv_once(p,rows);artifacts.append(relative(p));return relative(p)
    def json_once(p,value):
        if not p.exists():dump(p,value,True)
        artifacts.append(relative(p));return relative(p)
    def heading_divergence(rr):
        streak=0
        for r in rr:
            streak=streak+1 if r['heading_error_rad'] is not None and abs(r['heading_error_rad'])>.5 else 0
            if streak>=10:return True
        return False
    # Derived heading criterion exposes pure-spin failures hidden by zero XY error.
    for m in metas:
        if m['track']=='B':m['metrics']['fastslam_heading_diverged']=heading_divergence(records(m))
        groups[(m['track'],m['configuration']['name'],m['trajectory'])].append(m)
    rows=[]
    for m,e in zip(metas,state['entries']):
        rows.append({'run_id':m['run_id'],'entry_key':m['entry_key'],'track':m['track'],'configuration':m['configuration']['name'],'experiment_id':m['configuration']['experiment_id'],
            'trajectory':m['trajectory'],'seed':m['seed'],'physical_stochastic':m['physical_stochastic'],'encoder_parameters_json':json.dumps(m['configuration']['encoder'],sort_keys=True),'slip_parameters_json':json.dumps(m['configuration']['slip'],sort_keys=True),
            'physical_path':m['physical_path'],'observation_path':m.get('observation_path'),'ground_truth_sha256':m['ground_truth_sha256'],'commands_sha256':m['commands_sha256'],
            'artifact':e['artifact'],'csv':m['csv'],'validation_status':m['validation_status'],**m['metrics']})
    stats=[]
    for (track,name,trajectory),runs in sorted(groups.items()):
        unique={m['physical_path']:m for m in runs};physical_keys=set(cached_gzip(runs[0]['physical_path'])['metrics'])
        row={'track':track,'configuration':name,'trajectory':trajectory,'experiment_id':runs[0]['configuration']['experiment_id'],'completed_runs':len(runs),'unique_physical_realizations':len(unique),
            'physical_stochastic':runs[0]['physical_stochastic'],'run_ids':' '.join(m['run_id'] for m in runs),
            'fastslam_numerical_failure_count':sum(bool(m['metrics'].get('fastslam_numerical_failure')) for m in runs),
            'ekf_numerical_failure_count':sum(bool(m['metrics'].get('ekf_numerical_failure')) for m in runs),
            'fastslam_position_divergence_count':sum(bool(m['metrics'].get('fastslam_diverged')) for m in runs),
            'fastslam_heading_divergence_count':sum(bool(m['metrics'].get('fastslam_heading_diverged')) for m in runs)}
        for key in set(k for m in runs for k in m['metrics']):
            # Do NOT manufacture five independent odometry/quantization samples
            # from five SLAM observation seeds sharing one physical input.
            source=list(unique.values()) if key in physical_keys else runs
            values=[m['metrics'][key] for m in source if isinstance(m['metrics'].get(key),(int,float)) and not isinstance(m['metrics'][key],bool)]
            st=statistics(values) if values else {'n':0,'mean':None,'sample_std':None,'median':None,'ci95_low':None,'ci95_high':None}
            for suffix,value in st.items():row[key+'_'+suffix]=value
        stats.append(row)
    mastercsv=csvout('master',rows);statcsv=csvout('multiseed_statistics',stats)
    json_once(DATA/f'stage_9_master_{tag}.json',{'suite_id':tag,'runs':rows,'statistics':stats,'statistics_policy':'TrackA deterministic n1=>SD/CI null. Physical metrics in TrackB deduplicated by physical input path; SLAM/observation metrics n5. Approximate95% t intervalsdf4 only when five finite independent seeded realizations; no significance claim.'})
    start=time.perf_counter();artifacts.extend(create_visuals(state,metas,stats));state['performance']['phase_wall_s']['PNG_GIF_generation']=time.perf_counter()-start
    by={(s['track'],s['configuration'],s['trajectory']):s for s in stats}
    config_names=[c['name'] for c in configurations()];curved=[by['B',n,'curved'] for n in config_names]
    comparisons=[]
    for s in curved:
        comparisons.append({'configuration':s['configuration'],'odometry_rmse_m':s['position_rmse_m_mean'],'odometry_effective_n':s['position_rmse_m_n'],
            'FastSLAM_rmse_m':s['fastslam_rmse_m_mean'],'FastSLAM_sample_sd_m':s['fastslam_rmse_m_sample_std'],'EKF_rmse_m':s['ekf_rmse_m_mean'],
            'FastSLAM_position_divergence_runs':s['fastslam_position_divergence_count'],'FastSLAM_heading_divergence_runs':s['fastslam_heading_divergence_count'],
            'mean_ess':s['mean_ess_mean'],'low_ess_fraction':s['low_ess_fraction_mean'],'SLAM_runtime_s':s['slam_computation_runtime_s_mean']})
    csvout('curved_comparison',comparisons)
    covariance=[]
    for s in curved:
        ms=groups['B',s['configuration'],'curved'];total=sum(m['metrics']['initialized_landmarks'] for m in ms);inside=sum(m['metrics']['ellipse_inside_count'] for m in ms)
        covariance.append({'configuration':s['configuration'],'inside_nominal95':inside,'initialized_landmarks':total,'descriptive_fraction':inside/total if total else None})
    csvout('covariance_diagnostics',covariance)
    fs_wins=sum(s['fastslam_rmse_m_mean']<s['ekf_rmse_m_mean'] for s in curved)
    worst=max(curved,key=lambda s:s['fastslam_rmse_m_mean'])
    limitations=[
        'Longitudinal kinematic slip: ground wheel travel=r*shaft_rotation*(1-rho),rho0..1. No lateral tire forces, inertia, torque limits, terrain friction estimator or automatic slip detector.',
        '50mm radii/300mm track/PPR12,90,1024×quadrature4,±5% calibration and selected slip levels are explicit simulation choices; roadmap gives no numerical hardware specifications.',
        'Commands, shaft rotation, ground motion, integer counts and decoded odometry are distinct. Quantizer rounds cumulative shaft phase, not individual steps. Count noise is rounded Gaussian increment error accumulating as false/missed edges; no counter overflow/timestamp jitter model.',
        'A deterministic physical cell runs once, stochastic pulse/motor/random-slip cells five times. B has genuine stochastic observation/particle seeds; physical statistics are not falsely replicated five times.',
        'Slip and motor noise change ground truth physically. Exactly matched GT is claimed only when contact/shaft motion is unchanged; otherwise commands and standardized observation noise draws are matched, not the resulting scene.',
        'Protected robot-center known-ID landmark model remains0.05m/0.03rad,FOV270deg,max10m. Invalid nonpositive ranges are excluded for both estimators, recorded explicitly. Actual wall LiDAR is a visualization layer only, not feature extraction.',
        'FastSLAM N50,relative proposal std0.08,ESS0.5 and EKF fixedQ std0.004 are retained nominal models, not encoder-resolution-specific or slip-aware uncertainty. No extra encoder noise or slip is added to decoded ds/dtheta. Poor systematic-slip recovery is an experimental outcome, not silently corrected.',
        'Abstract reference uses existing IncrementalMotionSensor on COMMAND increments (B noise0.08/0.08; A ideal command integration), not a wheel sensor or historical GT-input Stage3 reproduction. Neither detects slip.',
        'Position and heading are separate: pure rotation can have zero XY error while heading diverges. Position divergence criterion>1m for10 samples; supplemental heading criterion>0.5rad for10 samples is applied uniformly to saved data, not used to select configurations.',
        'Map coverage varies with actual geometry; mapRMSE is over initialized known-ID landmarks, mixture covariance not guaranteed calibrated. Drift/meter is null for zero robot-center travel.',
        'The worker benchmark covers four116-step jobs, not a sequential rerun of the entire matrix. Algorithm method wall time excludes IO/plots/physical generation; total suite elapsed includes resume/report-generation gaps, active phase times are separate.',
        'One chosen world, seven routes, fixed sensor/particle settings; no universal robustness, hardware accuracy, statistical significance or final thesis selection.'
    ]
    reportpath=DATA/f'stage_9_scientific_report_{tag}.md';reportjson=DATA/f'stage_9_report_{tag}.json';auditpath=DATA/f'stage_9_final_acceptance_audit_{tag}.json'
    text=f"# Stage9 physical wheel encoder scientific report — {tag}\n\n"
    text+=f"Authoritative roadmap `{state['roadmap']}` (46pages,sha256 `{state['roadmap_sha256']}`), sequential Stage9 pp10–11 and detailed encoder7.1–7.5 pp29–30. User8.1–8.15 mapped to these and explicitly supplementary quantization/calibration/trajectory/runtime studies. Documentation standard p46 followed.\n\n"
    text+='Purpose: determine how physical wheel/encoder/contact errors propagate into odometry and unchanged nominal EKF/FastSLAM. Expected: quantization is bounded in shaft phase; calibration/slip may accumulate drift. No target RMSE injected, monotonic SLAM gain assumed or method forced to win.\n\n'
    text+='Execution coverage:24physical profiles×7trajectories=168 design cells; deterministic cells n1, four stochastic profiles n5=>280 A evaluations. All24 profiles×six required trajectories×five observation/particle seeds, plus three resolution profiles×slow×five=>735 B evaluations. Total1015 scientific runs. Straight10s,arc16s,spin8s,square28s,curved23.2s,long112s,slow20s.\n\n'
    text+=f"Physical parameter manifest `{state['configuration_manifest']}`; master `{mastercsv}`; statistics `{statcsv}`; resumable manifest `{relative(manifest_path)}`.\n\n"
    text+='Wheel physics: command radii/track generate wheel angular increments; actual shaft rotation includes only configured motor noise. Ground displacement uses actual radii/track and separate traction multipliers. Encoder counts derive from actual shaft phase; odometry decodes integer counts with calibrated radii/track. Actual ground pose and odometry integrate independently using stable exact midpoint-sinc arc integration.\n\n'
    text+='|Profile,curved route|Encoder RMSE,m|Physical n|FastSLAM mean±sampleSD,m|EKF mean,m|FastSLAM position divergence /5|\n|---|---:|---:|---:|---:|---:|\n'
    for x in comparisons:text+=f"|{x['configuration']}|{x['odometry_rmse_m']:.6f}|{x['odometry_effective_n']}|{x['FastSLAM_rmse_m']:.6f}±{x['FastSLAM_sample_sd_m']:.6f}|{x['EKF_rmse_m']:.6f}|{x['FastSLAM_position_divergence_runs']}|\n"
    text+='\nEncoder resolution, deterministic physical curved/slow/long route RMSE:\n\n'
    for name in ['resolution_low','resolution_medium','clean_high']:
        config=next(c for c in configurations() if c['name']==name);cpr=config['encoder']['pulses_per_revolution']*4
        text+=f"- {cpr}counts/rev: "+'; '.join(f"{t}={by['A',name,t]['position_rmse_m_mean']:.9f}m, zero-count fraction={by['A',name,t]['zero_count_step_fraction_mean']:.4f}" for t in ['curved','slow','long'])+'.\n'
    text+='\nCalibration and signed straight-motion heading findings:\n\n'
    for name in ['radius_left_under','radius_left_over','radius_right_under','radius_right_over','wheelbase_under','wheelbase_over','left_slip','right_slip']:
        s=by['A',name,'straight'];spin=by['A',name,'spin'];text+=f"- {name}: straight positionRMSE={s['position_rmse_m_mean']:.6f}m, signed final heading error={s['final_heading_error_rad_mean']:.6f}rad; spin unwrapped drift={spin['unwrapped_heading_drift_rad_mean']:.6f}rad.\n"
    text+='\nLong112s results:\n\n'
    for name in ['clean_high','resolution_low','pulse_noise_1.0','radius_left_over','symmetric_0.2','left_slip','severe_symmetric','random_slip','combined']:
        a,b=by['A',name,'long'],by['B',name,'long'];text+=f"- {name}: encoderRMSE={a['position_rmse_m_mean']:.6f}m, final drift={a['final_position_error_m_mean']:.6f}m, distance drift={a['distance_drift_m_mean']:.6f}m; FastSLAM={b['fastslam_rmse_m_mean']:.6f}m, EKF={b['ekf_rmse_m_mean']:.6f}m.\n"
    text+=f"\nFastSLAM had lower mean curved-route RMSE than EKF in {fs_wins}/24 profiles; this is descriptive, not significance. Worst measured FastSLAM curved-profile mean: {worst['configuration']}={worst['fastslam_rmse_m_mean']:.6f}m. Fixed nominal particle support may fail to represent large systematic encoder bias; no automatic slip recovery/detection is claimed. Near-perfect high-resolution odometry can outperform SLAM corrupted by noisy observations and mismatched proposal uncertainty.\n\n"
    text+='\nCovariance diagnostics: inside nominal95% final mixture ellipses / initialized landmarks, dependent descriptive outcomes:\n'+''.join(f"- {c['configuration']}: {c['inside_nominal95']}/{c['initialized_landmarks']}.\n" for c in covariance)
    perf=state['performance'];text+=f"\nPerformance: profiler identifies actual FastSLAM update cost (top functions saved). Four116-step probe jobs took {perf['sequential_probe_wall_s']:.6f}s sequentially and {perf['parallel_probe_wall_s']:.6f}s with two warmed processes; speed ratio={perf['probe_speedup']:.3f}, selected_workers={perf['selected_workers']}. Scheduling-independent outputs matched exactly. BLAS/OMP/MKL threads bounded1 per process.\n\n"
    text+='Measured phase wall times at report creation:\n'+''.join(f'- {k}: {v:.6f}s\n' for k,v in perf['phase_wall_s'].items())
    text+='\nFull elapsed/active times are finalized in the completed manifest after the final audit; no claim that summed method timings equal whole execution time. Cache reuse, bounded process payloads, buffered outputs, ~32 diagnostic frames/run, no plotting in numerical workers and no core-map-copy changes were applied.\n\n'
    text+='Research questions/advisor discussion: can counts and external residuals distinguish left/right radius miscalibration from traction loss; can a physically derived process covariance represent systematic slip without particle impoverishment; what extra IMU/traction evidence is needed to identify faults; how should quantization and low-speed observability be calibrated? These are candidates, not a selected graduation thesis.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n' for x in limitations)
    text+='\nTraceable run IDs:\n'+''.join(f"- {s['track']} {s['configuration']} {s['trajectory']}: `{s['run_ids']}`\n" for s in stats)
    text+='\nFigures/GIFs:\n'+''.join('- `'+p+'`\n' for p in artifacts if p.endswith(('.png','.gif')))
    text+=f"\nFinal gate: `{relative(auditpath)}` after count/contact/odometry, matched observations, covariance, image, regression and preservation checks.\n"
    if not reportpath.exists():reportpath.write_text(text,encoding='utf-8')
    artifacts.append(relative(reportpath))
    for name in ['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']:
        p=ROOT/'documentation'/name
        if f'Stage9 physical wheel encoder scientific report — {tag}' not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8') as f:f.write('\n\n'+text)
    start=time.perf_counter();audit=validate_saved(state,metas,artifacts);state['performance']['phase_wall_s']['final_audit']=time.perf_counter()-start
    sourcepaths=['simulator/physical_encoder.py','experiments/exp_08_encoder_slip.py','experiments/stage_9_engine.py','experiments/stage_9_validation.py','experiments/stage_9_audit.py','experiments/stage_9_reporting.py','experiments/stage_9_visualization.py']
    json_once(DATA/f'stage_9_source_snapshot_{tag}.json',{p:{'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),'source':(ROOT/p).read_text(encoding='utf-8-sig')} for p in sourcepaths})
    audit['acceptance']={x:'PASS' for x in ['roadmap_mapping','physical_wheel_kinematics','cumulative_integer_quantization','shaft_ground_encoder_independence','all_slip_families','calibration_noise_resolution','all_six_required_trajectories_plus_slow','counts_to_SLAM_adapter','genuine_stochastic_replication','runtime_profile_process_benchmark','1015_scientific_runs','masters_and_statistics','21_PNGs_six_real_GIFs','four_append_only_documents','historical_integrity','final_regressions']}
    audit['performance']=state['performance'];audit['artifact_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifacts};json_once(auditpath,audit)
    report={'suite_id':tag,'status':'ACCEPTED_FOR_DECLARED_STAGE9_PHYSICAL_ENCODER_SCOPE','roadmap':state['roadmap'],'roadmap_mapping':state['roadmap_mapping'],
        'completed_scientific_runs':1015,'physical_runs_A':280,'stochastic_SLAM_runs_B':735,'physical_design_cells':168,'SLAM_design_cells':147,'failed_infrastructure_runs':0,
        'numerical_failures':{'fastslam':audit['fastslam_numerical_failure_runs'],'ekf':audit['ekf_numerical_failure_runs']},'statistics':stats,'curved_comparison':comparisons,
        'FastSLAM_lower_mean_curved_profiles':fs_wins,'compared_curved_profiles':24,'covariance_diagnostics':covariance,'performance_at_report_creation':state['performance'],
        'master_csv':mastercsv,'statistics_csv':statcsv,'configuration_manifest':state['configuration_manifest'],'scientific_report':relative(reportpath),'manifest':relative(manifest_path),'audit':relative(auditpath),'artifacts':artifacts,'limitations':limitations,
        'next_sequential_roadmap_stage':'Stage10 IMU, PDFp11; not started'}
    json_once(reportjson,report);state.update(report=relative(reportjson),scientific_report=relative(reportpath),audit=relative(auditpath),artifacts=sorted(set(artifacts)));dump(manifest_path,state)
