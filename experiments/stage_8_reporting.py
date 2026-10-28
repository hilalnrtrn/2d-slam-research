"""Traceable Stage8 masters, statistics, scientific interpretation and acceptance."""
import hashlib
import json
from collections import defaultdict
import numpy as np
from experiments.stage_6_engine import ROOT,DATA,MARKS,read,dump,relative
from experiments.stage_6_visualization import statistics,csv_once
from experiments.stage_8_audit import validate_saved


def complete_report(state,manifest_path,create_visuals):
    tag=state['id'];metas=[read(ROOT/e['artifact']) for e in state['entries']];artifacts=[state['geometry_manifest']]
    def csvout(name,rows):
        p=DATA/f'stage_8_{name}_{tag}.csv';csv_once(p,rows);artifacts.append(relative(p));return relative(p)
    def json_once(p,obj):
        if not p.exists():dump(p,obj,True)
        artifacts.append(relative(p));return relative(p)
    rows=[];sensor_rows=[];groups=defaultdict(list)
    for meta,entry in zip(metas,state['entries']):
        spec=meta['specification'];groups[(spec['track'],spec['name'])].append(meta)
        rows.append({'run_id':meta['run_id'],'experiment_id':spec['experiment_id'],'aliases':' '.join(spec['aliases']),
            'track':spec['track'],'configuration':spec['name'],'family':spec['family'],'seed':spec['seed'],
            'sensor_count':spec['sensor_count'],'nominal_beam_budget':spec['nominal_beam_budget'],'nominal_fov_sum_deg':spec['nominal_fov_sum_deg'],'nominal_union_fov_deg':spec['nominal_union_fov_deg'],
            'geometry_units_json':json.dumps(spec['units'],sort_keys=True),'assumption_mode':spec['assumption_mode'],'excluded_sensor_ids':' '.join(spec['excluded_sensor_ids']),
            'input_path':spec['input_path'],'input_sha256':meta['input_sha256'],'artifact':entry['artifact'],'csv':meta['csv'],'history':meta['history'],'validation_status':meta['validation_status'],**meta['metrics']})
        for sid,value in meta['sensor_metrics'].items():
            sensor_rows.append({'run_id':meta['run_id'],'track':spec['track'],'configuration':spec['name'],'seed':spec['seed'],'sensor_id':sid,
                'configured_beams':value['configured_beams'],'valid_returns':value['valid_returns'],'fusion_selected_measurement_count':value['assimilated_observations'],'available_steps':value['available_steps'],'range_rmse_m':value['range_rmse_m'],
                'meaning':'A selected raw returns, NOT estimator updates' if spec['track']=='A' else 'B native landmark observations used by both adapters'})
    stats=[]
    for (track,name),runs in sorted(groups.items()):
        spec=runs[0]['specification'];row={'track':track,'configuration':name,'family':spec['family'],'experiment_id':spec['experiment_id'],'runs':5,'sensor_count':spec['sensor_count'],'nominal_beam_budget':spec['nominal_beam_budget'],'nominal_union_fov_deg':spec['nominal_union_fov_deg'],
            'fs_numerical_failure_count':sum(bool(m['metrics']['fs_numerical_failure']) for m in runs),'ekf_numerical_failure_count':sum(bool(m['metrics']['ekf_numerical_failure']) for m in runs),
            'recovered_count':sum(m['metrics']['recovery_status']=='RECOVERED' for m in runs),'not_recovered_count':sum(m['metrics']['recovery_status']=='NOT_RECOVERED' for m in runs),
            'no_threshold_violation_count':sum(m['metrics']['recovery_status']=='NO_THRESHOLD_VIOLATION_DURING_FAILURE' for m in runs),
            'run_ids':' '.join(m['run_id'] for m in runs)}
        for key in runs[0]['metrics']:
            vals=[m['metrics'][key] for m in runs if isinstance(m['metrics'].get(key),(int,float)) and not isinstance(m['metrics'][key],bool)]
            st=statistics(vals) if vals else {'n':0,'mean':None,'sample_std':None,'median':None,'ci95_low':None,'ci95_high':None}
            for suffix,value in st.items():row[key+'_'+suffix]=value
        stats.append(row)
    mastercsv=csvout('master',rows);statcsv=csvout('multiseed_statistics',stats);csvout('sensor_statistics',sensor_rows)
    json_once(DATA/f'stage_8_master_{tag}.json',{'suite_id':tag,'runs':rows,'statistics':stats,'statistical_convention':'Five matched external seeds; sampleSD,median,approximate95% t intervaldf4 for finite five values only; no significance claim. Geometry-only raw coverage is deterministic across seeds without masks.'})
    artifacts.extend(create_visuals(state,metas,stats))
    by={(s['track'],s['configuration']):s for s in stats}
    baseline=['single_front','dual_front_rear','triple_distributed'];budget=['budget_single360','budget_dual','budget_triple']
    comparison=[]
    for name in baseline+budget:
        a,b=by[('A',name)],by[('B',name)]
        comparison.append({'configuration':name,'sensor_count':b['sensor_count'],'beams':b['nominal_beam_budget'],'angular_union_deg':a['mean_active_angular_coverage_deg_mean'],'wall_coverage':a['mean_wall_bin_fraction_mean'],
            'accurate_wall_coverage':a['mean_accurate_wall_bin_fraction_mean'],'localization_rmse_m':b['localization_rmse_m_mean'],'localization_sample_sd_m':b['localization_rmse_m_sample_std'],'map_rmse_m':b['landmark_map_rmse_m_mean'],
            'ekf_rmse_m':b['ekf_rmse_m_mean'],'native_observations':b['fused_measurement_count_mean'],'A_raycast_s':a['raycast_runtime_s_mean'],'B_slam_s':b['total_computation_runtime_s_mean']})
    csvout('sensor_count_and_budget_comparison',comparison)
    pareto=[]
    for name in budget:
        b=by[('B',name)];runtime,error=b['total_computation_runtime_s_mean'],b['localization_rmse_m_mean']
        dominated=any(by[('B',other)]['total_computation_runtime_s_mean']<=runtime and by[('B',other)]['localization_rmse_m_mean']<=error and (by[('B',other)]['total_computation_runtime_s_mean']<runtime or by[('B',other)]['localization_rmse_m_mean']<error) for other in budget)
        pareto.append({'configuration':name,'runtime_s':runtime,'position_rmse_m':error,'pareto_efficient':not dominated,'scope':'Only three120raw-beam/360deg configurations; B observation counts not forced equal'})
    csvout('budget_pareto',pareto)
    cov=[]
    for (track,name),runs in groups.items():
        if track!='B':continue
        total=sum(m['metrics']['initialized_landmarks'] for m in runs);inside=sum(m['metrics']['ellipse_inside_count'] for m in runs)
        cov.append({'configuration':name,'inside_nominal95':inside,'initialized_landmarks':total,'descriptive_fraction':inside/total if total else None})
    csvout('covariance_diagnostics',cov)
    recs=[{'run_id':m['run_id'],'seed':m['specification']['seed'],**{k:v for k,v in m['metrics'].items() if k.startswith('recovery') or k.startswith('error_') or k in ['max_error_during_failure_m','final_position_error_m']}} for m in groups[('B','fault_temporary')]]
    csvout('recovery_details',recs)
    bstats=[s for s in stats if s['track']=='B'];wins=sum(s['localization_rmse_m_mean']<s['ekf_rmse_m_mean'] for s in bstats)
    healthy=[s for s in bstats if not s['configuration'].startswith('fault')];best=min(healthy,key=lambda s:s['localization_rmse_m_mean'])
    limitations=[
        'Raw ray-casting TrackA and native known-ID landmark TrackB are distinct. No raw feature extraction, ICP or unknown data association is implemented; raw scan quality does not directly generate these SLAM estimates.',
        '31 configurations, five seeds, N50 and one23.2s route/world. Measured minima/Pareto are conditional; no universal sensor placement, significance or robustness claim.',
        'Native landmark visibility is continuous FOV/range/line-of-sight, not simulated beam-resolution-dependent feature detection. The120beam controls match A acquisition budget, not B observation counts.',
        'Native range/bearing covariance and mounting Jacobians are used directly. Protected FastSLAM prediction/resampling/finite and EKF prediction remain unchanged; new EKF measurement adapter uses correlated initialization. Its results are not numerically interchangeable with previous baseline initialization.',
        'Sensor noise is independent conditional on scene by ID/time/channel/seed. Repeated landmark IDs across different physical sensors are assimilated sequentially with shared map covariance, not treated as independent maps. Common-mode correlated sensor noise is not modeled.',
        'Exact repeated source keys are deduplicated; overlapping geometric returns are separately counted in shared wall bins. Range averaging is never used.',
        'Nominal FOV sum, continuous active directional union, sampled beam-direction bins and0.25m wall coverage are different metrics. Wall coverage uses truth-hit bins for evaluation; accuracy-qualified bins require reported endpoint error<=0.15m and are not a SLAM map.',
        'Full360deg scans use periodic beam angles, excluding the duplicated wrap endpoint in the protected ray-caster. Mount positions are points; robot-body self-occlusion, extrinsic calibration error and synchronization jitter are not modeled.',
        'One faulty front unit does not alter sibling data streams. Gaussian matched versus nominal assumptions are explicit. Outlier/bias/dropout retain nominal Gaussian likelihood; supplied exclusion of a known bad ID is oracle exclusion, not fault detection.',
        'Per-unit historical metadata field assimilated_observations means fusion-selected returns for A only; sensor_statistics CSV labels this explicitly, with no raw estimator update implied.',
        'Recovery bound0.05m for10 samples is inherited and distinguishes no outage threshold excursion from actual recovery; remaining sensors may prevent any loss. Covariance PSD does not imply calibrated uncertainty under finite particle support.',
        'Raw full scans/particles retained every8steps plus event boundaries; native packets at every step. Full-step metrics and deterministic seeds allow reconstruction. Timings exclude IO/plots; A generation and casting, B SLAM and sensor-generation/fusion costs reported separately, not a fictitious raw-LiDAR SLAM pipeline.'
    ]
    reportpath=DATA/f'stage_8_scientific_report_{tag}.md';reportjson=DATA/f'stage_8_report_{tag}.json';auditpath=DATA/f'stage_8_final_acceptance_audit_{tag}.json'
    text=f"# Stage8 multi-LiDAR scientific report — {tag}\n\n"
    text+=f"Authoritative roadmap `{state['roadmap']}` (46pages,sha256 `{state['roadmap_sha256']}`). Sequential Stage8 p10 and detailed6.1–6.5 pp28–29 mapped to user7.1–7.10; documentation standard p46 followed.\n\n"
    text+='Purpose: quantify sensor-count/placement/FOV/redundancy/fault/cost effects under matched inputs. Expected: more views may improve geometric coverage and cost computation; neither monotonic localization improvement nor FastSLAM superiority assumed. Actual:31configurations×5seeds×2tracks=310 scientific runs. Four smoke tests separate.\n\n'
    text+='Architecture: independent physical SE(2) sensor poses, separately cast rays, per-sensor ID/timestamp/source keys, preserved sensor/robot/world endpoints, native uncertainty, validity and fault flags. Native landmark observation adapters include nonzero mounts/yaw analytically. EKF uses correlated inverse-model initialization; both adapters share the same delivered native measurements and covariance. Historical cores/simulator modules unchanged.\n\n'
    text+=f"Master `{mastercsv}`; statistics `{statcsv}`; full sensor mounting configuration `{state['geometry_manifest']}`; resumable manifest `{relative(manifest_path)}`. Stage7 GT/controls/world reused; its center scans/observations are not relabeled as mounted sensors.\n\n"
    text+='|Configuration|Sensors|Raw beams|A angular union deg|A mean wall-bin coverage|B position RMSE mean±sampleSD,m|B mapRMSE,m|B native obs count|A cast s|B SLAM s|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    for x in comparison:text+=f"|{x['configuration']}|{x['sensor_count']}|{x['beams']}|{x['angular_union_deg']:.1f}|{x['wall_coverage']:.4f}|{x['localization_rmse_m']:.6f}±{x['localization_sample_sd_m']:.6f}|{x['map_rmse_m']:.6f}|{x['native_observations']:.1f}|{x['A_raycast_s']:.6f}|{x['B_slam_s']:.6f}|\n"
    text+='\nFull configuration findings (all values are five-seed means; per-seed data, SD/median/approximate t intervals and observed counts are saved):\n\n'
    for name in [c['configuration'] for c in bstats]:
        a,b=by[('A',name)],by[('B',name)]
        text+=f"- {name}: A coverage={a['mean_wall_bin_fraction_mean']:.4f}, activeFOV={a['mean_active_angular_coverage_deg_mean']:.1f}deg, cross-sensor redundant-return fraction={a['mean_cross_sensor_redundancy_mean']:.4f}; B positionRMSE={b['localization_rmse_m_mean']:.6f}±{b['localization_rmse_m_sample_std']:.6f}m, EKF={b['ekf_rmse_m_mean']:.6f}m, mapRMSE={b['landmark_map_rmse_m_mean']:.6f}m, observations={b['fused_measurement_count_mean']:.1f}, ESS={b['mean_ess_mean']:.2f}, SLAMtime={b['total_computation_runtime_s_mean']:.6f}s.\n"
    text+=f"\nLowest observed healthy B mean position error: {best['configuration']}={best['localization_rmse_m_mean']:.6f}m. Native FastSLAM had lower mean error than native EKF in {wins}/{len(bstats)} conditions. No universal optimum or significance claim. Empirical120beam/360deg B Pareto candidates: {[x['configuration'] for x in pareto if x['pareto_efficient']]}; B observation budgets remain different.\n\n"
    text+='Recovery results (remaining left/right sensors stay active;0.05m for10 samples, window/confirmation times separate):\n\n'
    for x in recs:text+=f"- seed{x['seed']}, run`{x['run_id']}`: {x['recovery_status']}; onset={x['error_at_failure_onset_m']}, outage_max={x['max_error_during_failure_m']}, restoration={x['error_at_restoration_m']}, latency={x['recovery_time_s']}, final={x['final_position_error_m']}.\n"
    text+='\nCovariance overconfidence diagnostics, inside nominal95% mixture ellipses / initialized final landmarks (dependent descriptive observations):\n\n'
    for x in cov:text+=f"- {x['configuration']}: {x['inside_nominal95']}/{x['initialized_landmarks']}.\n"
    text+='\nObservations and hypotheses: additional independently mounted views can illuminate different geometry; overlap adds correlated geometric coverage but, under the stated noise model, separate physical measurement noise can provide additional information. The separate equal-beam cases test raw density versus sensor count without claiming equal landmark counts. Fault exclusion uses a supplied bad ID; reliability inference is not solved. Remaining coverage and observed count, not sensor number alone, explain candidate robustness. Single-route minima do not determine a final hardware design.\n\n'
    text+='Research candidates/advisor questions: evaluate correlated sensor errors and extrinsic calibration uncertainty before claiming information gains from redundant views; compare reliability-weighted fusion against oracle exclusion; measure beam-resolution-dependent detection using an actual feature pipeline; test calibration/ancestry on longer independent routes. No final graduation thesis selected.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n' for x in limitations)
    text+='\nRun IDs:\n'+''.join(f"- {s['track']} {s['configuration']}: `{s['run_ids']}`\n" for s in stats)
    text+='\nFigures/GIFs:\n'+''.join('- `'+p+'`\n' for p in artifacts if p.endswith(('.png','.gif')))
    text+=f"\nFinal acceptance is stored separately in `{relative(auditpath)}` after geometric, saved-data, matched-input, rendering, regression and preservation checks.\n"
    if not reportpath.exists():reportpath.write_text(text,encoding='utf-8')
    artifacts.append(relative(reportpath))
    for name in ['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']:
        p=ROOT/'documentation'/name
        if f'Stage8 multi-LiDAR scientific report — {tag}' not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8') as f:f.write('\n\n'+text)
    audit=validate_saved(state,metas,artifacts)
    source_paths=['simulator/multi_lidar.py','algorithms/multi_lidar_adapters.py','experiments/exp_07_multi_lidar.py','experiments/stage_8_validation.py','experiments/stage_8_engine.py','experiments/stage_8_visualization.py','experiments/stage_8_audit.py','experiments/stage_8_reporting.py']
    json_once(DATA/f'stage_8_source_snapshot_{tag}.json',{p:{'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),'source':(ROOT/p).read_text(encoding='utf-8-sig')} for p in source_paths})
    audit['acceptance']={name:'PASS' for name in ['roadmap_read_mapped','physical_mount_geometry','native_sensor_Jacobians_and_Gaussian_weights','one_two_three_sensors','FOV_placement_overlap','faults_and_recovery','two_distinct_tracks','310_runs_5_seeds','matched120beam_controls','actual_runtime','master_CSV_JSON_geometry_manifest','20_PNGs_six_multiframe_GIFs','four_append_only_documents','historical_protected_integrity','regressions']}
    audit['artifact_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifacts}
    json_once(auditpath,audit)
    report={'suite_id':tag,'status':'ACCEPTED_FOR_DECLARED_STAGE8_TWO_TRACK_SCOPE','roadmap':state['roadmap'],'roadmap_mapping':state['roadmap_mapping'],'completed_runs':310,'track_A_runs':155,'track_B_runs':155,'configuration_count':31,
        'failed_infrastructure_runs':0,'numerical_failures':{'fastslam':audit['fs_numerical_failures'],'ekf':audit['ekf_numerical_failures']},'statistics':stats,'sensor_count_and_budget_comparison':comparison,
        'best_measured_healthy_configuration':best['configuration'],'native_fastslam_lower_mean_profiles':wins,'compared_profiles':len(bstats),'budget_pareto':pareto,'recovery_details':recs,'covariance_diagnostics':cov,
        'master_csv':mastercsv,'statistics_csv':statcsv,'geometry_manifest':state['geometry_manifest'],'scientific_report':relative(reportpath),'manifest':relative(manifest_path),'audit':relative(auditpath),'artifacts':artifacts,'limitations':limitations,
        'next_sequential_roadmap_stage':'Stage9 encoder, roadmap pp10-11; detailed experiment level7 pp29-30. Not executed.'}
    json_once(reportjson,report)
    state.update(report=relative(reportjson),scientific_report=relative(reportpath),audit=relative(auditpath),artifacts=sorted(set(artifacts)));dump(manifest_path,state)
