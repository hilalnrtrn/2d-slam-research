"""Final scientific questions answered from accepted saved-data statistics."""
from datetime import datetime,timezone
import json
import platform
from pathlib import Path
import statistics
import sys
import hashlib
import numpy as np
import matplotlib
import PIL
from experiments.stage_10_engine import DATA,load,dump,sha,truth
from experiments.stage_13_reporting import DOCS,STRATEGIES

def verify_document_prefixes(m):
    original=load(m['integrity'])
    for p,length in original['documentation_prefix_bytes'].items():assert hashlib.sha256(Path(p).read_bytes()[:length]).hexdigest()==original['sha256'][p],p

def make_review(m):
    target=DATA/f'stage_13_final_scientific_review_{m["id"]}.json'
    if target.exists():
        m['final_scientific_review']=str(target);return
    report=load(m['report']);audit=load(m['audit']);assert audit['result']=='PASS';stats=report['statistics'];design=load(m['design_path'])
    marker='Stage13 final scientific review — '+m['id']
    for p,h in audit['artifact_sha256'].items():
        if p==m['scientific_report']and marker in Path(p).read_text(encoding='utf-8'):
            content=Path(p).read_bytes();prefix=content.split(('\n\n### '+marker).encode('utf-8'),1)[0];assert hashlib.sha256(prefix).hexdigest()==h,p
        else:assert sha(p)==h,p
    assert sha(audit['raw_diagnostics'])==audit['raw_diagnostics_sha256']
    for p,h in m['source_sha256'].items():assert sha(p)==h,p
    def g(env,s,tr='straight',mode='moderate',condition='clean'):
        return next((r for r in stats if all(r[k]==v for k,v in [('environment',env),('strategy',s),('trajectory',tr),('landmark_mode',mode),('condition',condition)])),None)
    envs=[r['name']for r in design['environments']];baseline=[]
    for env in envs:
        row=dict(environment=env,mean_visible_landmarks=g(env,'fixed_EKF')['mean_visible_landmarks_mean'])
        for s in STRATEGIES:row[s]=dict(mean_m=g(env,s)['position_rmse_m_mean'],sample_SD_m=g(env,s)['position_rmse_m_sample_std'])
        baseline.append(row)
    visibility=[];density={};density_counterexamples=[]
    for s in ['fixed_EKF','PF_fusion','gated_EKF']:
        better=equal=worse=0
        for env in envs:
            moderate=g(env,s);dense=g(env,s,mode='dense');limited=g(env,s,mode='limited_visibility');delta=dense['position_rmse_m_mean']-moderate['position_rmse_m_mean']
            if delta< -1e-12:better+=1
            elif delta>1e-12:
                worse+=1;density_counterexamples.append(dict(environment=env,strategy=s,moderate_m=moderate['position_rmse_m_mean'],dense_m=dense['position_rmse_m_mean'],delta_m=delta))
            else:equal+=1
            visibility.append(dict(environment=env,strategy=s,moderate_mean_visible=moderate['mean_visible_landmarks_mean'],limited_mean_visible=limited['mean_visible_landmarks_mean'],moderate_RMSE_m=moderate['position_rmse_m_mean'],limited_RMSE_m=limited['position_rmse_m_mean']))
        density[s]=dict(dense_lower_mean=better,equal_mean=equal,dense_higher_mean=worse,total_worlds=9)
    nominal=[r for r in stats if r['strategy']=='fixed_EKF'and r['condition']=='clean'and r['landmark_mode']=='moderate'];pf_better=fixed_better=ties=0;algorithm_examples=[]
    for r in nominal:
        pf=g(r['environment'],'PF_fusion',r['trajectory']);delta=pf['position_rmse_m_mean']-r['position_rmse_m_mean']
        if delta< -1e-12:pf_better+=1
        elif delta>1e-12:fixed_better+=1;algorithm_examples.append(dict(environment=r['environment'],trajectory=r['trajectory'],fixed_m=r['position_rmse_m_mean'],PF_m=pf['position_rmse_m_mean']))
        else:ties+=1
    post_path=DATA/f'stage_13_post_restoration_gating_{m["id"]}.csv'
    import csv
    with post_path.open(encoding='utf-8')as f:post=list(csv.DictReader(f))
    post_summary=[]
    for env in envs:
        for condition in ['triple_failure','temporary_multi_recovery','severe_combined']:
            tr='straight'if condition=='severe_combined'else'long_mixed';values=[float(r['healthy_post_restore_landmark_rejection_fraction'])for r in post if r['environment']==env and r['condition']==condition and r['healthy_post_restore_landmark_rejection_fraction']!='']
            f=g(env,'fixed_EKF',tr,condition=condition);gated=g(env,'gated_EKF',tr,condition=condition)
            post_summary.append(dict(environment=env,trajectory=tr,condition=condition,n=len(values),healthy_landmark_post_restore_rejection_mean=statistics.mean(values)if values else None,fixed_RMSE_m=f['position_rmse_m_mean'],gated_RMSE_m=gated['position_rmse_m_mean'],gated_recovery_successes=gated['recovery_already_within_threshold_count']+gated['recovery_recovered_after_restoration_count'],fixed_recovery_successes=f['recovery_already_within_threshold_count']+f['recovery_recovered_after_restoration_count']))
    amplification={}
    for condition in ['encoder_calibration','symmetric_slip']:
        for s in STRATEGIES:
            rows=[]
            for r in stats:
                if r['environment']=='open_sparse'and r['condition']==condition and r['strategy']==s:
                    clean=g('open_sparse',s,r['trajectory']);rows.append(dict(trajectory=r['trajectory'],duration_s=r['duration_s_mean'],fault_RMSE_m=r['position_rmse_m_mean'],clean_RMSE_m=clean['position_rmse_m_mean'],delta_m=r['position_rmse_m_mean']-clean['position_rmse_m_mean'],heading_RMSE_rad=r['heading_rmse_rad_mean']))
            amplification[condition+'/'+s]=sorted(rows,key=lambda x:x['fault_RMSE_m'],reverse=True)
    long_clean=[]
    for env in envs:
        row=dict(environment=env,duration_s=g(env,'fixed_EKF','long_mixed')['duration_s_mean'])
        for s in STRATEGIES:row[s]=g(env,s,'long_mixed')['position_rmse_m_mean']
        long_clean.append(row)
    covariance=[]
    for env in envs:
        for tr,condition in [('straight','clean'),('long_mixed','triple_failure'),('straight','severe_combined')]:
            for s in ['fixed_EKF','gated_EKF']:
                r=g(env,s,tr,condition=condition);covariance.append(dict(environment=env,trajectory=tr,condition=condition,strategy=s,final_pose95_coverage_fraction=r['final_pose_inside95_mean'],accepted_NIS_per_dimension=r['mean_NIS_per_dimension_mean']))
    degeneracy=sorted([dict(environment=r['environment'],trajectory=r['trajectory'],landmark_mode=r['landmark_mode'],condition=r['condition'],mean_update_ESS=r['mean_ESS_at_landmark_packet_mean'],fraction_ESS_below25=r['degenerate_packet_fraction_mean'],RMSE_m=r['position_rmse_m_mean'])for r in stats if r['strategy']=='PF_fusion'and r['mean_ESS_at_landmark_packet_mean']is not None],key=lambda r:r['mean_update_ESS'])
    tradeoff=[dict(environment=r['environment'],strategy=r['strategy'],position_RMSE_m=r['position_rmse_m_mean'],mean_runtime_s=r['runtime_s_mean'],median_runtime_s=r['runtime_s_median'])for r in stats if r['trajectory']=='straight'and r['landmark_mode']=='moderate'and r['condition']=='clean']
    symmetry=[dict(environment=env,strategy=s,moderate_m=g(env,s)['position_rmse_m_mean'],weak_repetitive_m=g(env,s,mode='weak_repetitive')['position_rmse_m_mean'])for env in ['open_sparse','symmetric','narrow_corridor']for s in ['fixed_EKF','PF_fusion','gated_EKF']]
    open_paths=[]
    for c in design['pairings']:
        if c['environment']=='open_sparse'and c['condition']=='clean'and c['landmark_mode']=='moderate':
            p=truth(c['physical']['path']);distance=sum(abs(r['true_ds_m'])for r in p['rows']);r=g('open_sparse','fixed_EKF',c['trajectory']);open_paths.append(dict(trajectory=c['trajectory'],duration_s=r['duration_s_mean'],actual_travel_m=distance,fixed_position_RMSE_m=r['position_rmse_m_mean'],PF_position_RMSE_m=g('open_sparse','PF_fusion',c['trajectory'])['position_rmse_m_mean'],fixed_RMSE_per_actual_meter=r['position_rmse_m_mean']/distance if distance>1e-9 else None))
    now=datetime.now(timezone.utc);start=datetime.strptime(m['id'],'%Y%m%d_%H%M%S_%f').replace(tzinfo=timezone.utc)
    high_post=sorted([r for r in post_summary if r['healthy_landmark_post_restore_rejection_mean']is not None],key=lambda r:r['healthy_landmark_post_restore_rejection_mean'],reverse=True)
    source_paths=[Path('simulator/environment_catalog.py'),Path('simulator/trajectory_catalog.py'),*Path('experiments').glob('stage_13*.py'),Path('experiments/exp_12_environment_trajectory.py')]
    review=dict(result='ACCEPTED_FOR_DECLARED_STAGE13_GENERALIZATION_SCOPE',suite_id=m['id'],finalized_utc=now.isoformat(),elapsed_since_suite_id_creation_s=(now-start).total_seconds(),elapsed_scope='Includes original invocation, quota/user interruption and resume gap,background numerical wall time,development,reporting and validation. Not pure CPU time.',
        accepted_sensor_realizations=len(m['entries']),estimator_evaluations=len(m['entries'])*4,design_cells=m['design_cells'],physical_exclusions=m['invalid_physical_pairings'],
        roadmap=m['roadmap'],software=dict(python=sys.version,numpy=np.__version__,matplotlib=matplotlib.__version__,pillow=PIL.__version__,platform=sys.platform,workers=2,BLAS_threads_per_worker=1),sources={str(p):sha(p)for p in source_paths},
        frozen_thresholds=m['thresholds'],threshold_training=m['threshold_training'],threshold_training_sha256=m['threshold_training_sha256'],
        questions=dict(
          Q1_environment_error=dict(primary_controlled_straight=baseline,worst_fixed=max(baseline,key=lambda r:r['fixed_EKF']['mean_m'])['environment'],worst_PF=max(baseline,key=lambda r:r['PF_fusion']['mean_m'])['environment'],caveat='Pure wall-only effects are not isolated; layouts alter synthetic point positions and occlusion. Other route families use feasible variants.'),
          Q2_visibility=dict(matched_limited_vs_moderate=visibility,caveat='Limited profile changes sensor range/FOV,not point positions or common-ID noise. Visibility is geometric,packet availability separate.'),
          Q3_density=dict(counts_by_strategy=density,higher_density_counterexamples=density_counterexamples,caveat='Observed mean differences over five seeds,not statistical significance or monotonic guarantee.'),
          Q4_symmetry=dict(results=symmetry,caveat='Known IDs remove unknown-association ambiguity; geometry/visibility weakness only.'),
          Q5_trajectory_amplification=amplification,
          Q6_long_drift=dict(long112_by_environment=long_clean,open_world_duration_distance_context=open_paths,caveat='Families have different duration/distance/curvature. These are descriptive comparisons,not a fully time-matched duration-only causal study.'),
          Q7_EKF_vs_PF=dict(nominal_cells=len(nominal),PF_lower_mean=pf_better,fixed_lower_mean=fixed_better,ties=ties,fixed_better_counterexamples=algorithm_examples,caveat='Approximate cascaded PF versus joint EKF;no universal superiority claim.'),
          Q8_gating_transfer=post_summary,
          Q9_post_failure_rejection=dict(highest_cases=high_post[:9],caveat='Healthy post-restoration innovations assessed offline; labels never enter deployment policy. Long feasible variants differ in scale,so geometry alone is not causal attribution.'),
          Q10_covariance=covariance,
          Q11_degeneracy=dict(lowest_update_ESS_cases=degeneracy[:12],caveat='ESS measured at accepted landmark packets before resampling;high all-step ESS can reflect uniform plateaus.'),
          Q12_tradeoff=dict(matched_nominal_straight=tradeoff,caveat='Count-only has no map. Method wall times include OS scheduling and the background/resume setting,not dedicated hardware benchmark or full-suite speedup.'),
          Q13_research_candidates=['Frozen gate transfer under map/visibility changes','Healthy-data re-admission after coupled outages','Temporal process uncertainty and model-mismatch calibration','Finite particle support versus added landmark information'],no_final_thesis_selected=True),
        diagnostic_scope_note='Permanent decoder-calibration mismatch is a design parameter,not included in transient injected-fault truth annotations. Inherited per-run detector FPR/FNR for encoder_calibration must not be interpreted as calibration-detection scores; localization,NIS and covariance metrics remain valid. Primary transfer analyses use timestamped Stage12fault profiles.',
        raw_diagnostics=audit['raw_diagnostics'],raw_diagnostics_sha256=audit['raw_diagnostics_sha256'],historical_integrity='PASS',preserved_original_files=audit['preserved_original_files'],historical_integrity_scope='Full prior-file hashes checked in final acceptance audit; final append step rechecks four original documentation byte prefixes only.',audit=m['audit'],audit_sha256=sha(m['audit']),
        phase_wall_s=m['phase_wall_s'],active_invocations_wall_s=m['active_invocations_wall_s'],png_count=audit['png_count'],gif_count=len(audit['gif_checks']),gif_frames=[r['frames']for r in audit['gif_checks']],
        next_roadmap_stage='Stage14 metrics consolidation, not completed by this task')
    text=f'\n\n### Stage13 final scientific review — {m["id"]}\n\nAccepted{len(m["entries"])}sensor realizations,{len(m["entries"])*4}estimator evaluations,{m["design_cells"]}design cells,physical exclusions={len(m["invalid_physical_pairings"])}. All mandatory117nominal pairings and all calibration/slip trajectory supplement cells executed. FrozenStage12thresholds,paired evaluation seeds101–105,no environment tuning.\n\n'
    text+='Controlled straight-route means(m),ordered counts/fixed/PF/gate:\n'+''.join('- '+r['environment']+': '+', '.join(f'{r[s]["mean_m"]:.6f}'for s in STRATEGIES)+'\n'for r in baseline)
    text+=f'\nAcross{len(nominal)}nominal environment/trajectory cells:PF lower mean{pf_better},fixed lower mean{fixed_better},ties{ties};descriptive,not significance.\n\nNested density24vs12landmarks:\n'+''.join(f'- {s}: {v}\n'for s,v in density.items())
    text+='\nLargest observed count-odometry fault amplification by trajectory:\n'+''.join(f'- {condition}: {amplification[condition+"/encoder_counts"][0]}\n'for condition in ['encoder_calibration','symmetric_slip'])
    text+='\nHighest healthy post-restoration landmark rejection fractions:\n'+''.join('- '+json.dumps(r,ensure_ascii=True)+'\n'for r in high_post[:6])
    text+='\nKnown-ID symmetry/revisitation is not unknown association or loop-closure detection. Straight/spin/return commands match across worlds;other feasible variants confound pooled geometry averages. Information proxies assume known-map geometry and are not full joint observability proofs. Accepted gated NIS is selection-biased. Count-only has no map. Permanent decoder calibration is outside transient fault-label detector scores;localization/NIS metrics stay valid. No evaluation truth tuned gates or selected runtime estimators. No final thesis topic selected.\n\n'
    text+=f'Actual software:Python{sys.version.split()[0]},NumPy{np.__version__},Matplotlib{matplotlib.__version__},Pillow{PIL.__version__}. Final recorded phases `{json.dumps(m["phase_wall_s"])}`. Elapsed since suite-ID creation{review["elapsed_since_suite_id_creation_s"]:.3f}s includes quota interruption/resume/development gaps,not pure compute time. Full13question answers,all numerical counterexamples,source hashes and limits: `{target}`. Stage13 accepted within declared scope;next Stage14 metrics consolidation not started.\n'
    for p in [Path(m['scientific_report']),*(Path('documentation')/name for name in DOCS)]:
        if marker not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8')as f:f.write(text)
    verify_document_prefixes(m);review['final_scientific_report_sha256']=sha(m['scientific_report']);dump(target,review)
    m['final_scientific_review']=str(target)
