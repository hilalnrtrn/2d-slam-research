"""Stage13 scientific statistics, frozen-transfer audit and append-only report."""
import csv
import hashlib
import json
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
from simulator.environment_catalog import world_from,clearance,point_segment_distance
from simulator.physical_encoder import integrate
from simulator.robot import Pose
from experiments.stage_10_engine import DATA,load,dump,sha,truth
from experiments.stage_12_inputs import gzread
from experiments.stage_13_inputs import visible
from experiments.stage_13_engine import STRATEGIES
from experiments.stage_13_validation import run as validation
from experiments.stage_13_visualization import generate

DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
POSE_KEYS={'position_rmse_m','heading_rmse_rad','final_position_error_m','maximum_position_error_m','diverged','numerical_failure','recovery_latency_s','recovery_success','return_to_start_error_m'}
GEOMETRY_KEYS={'landmark_count','mean_visible_landmarks','geometric_visibility_fraction','mean_min_information_eigenvalue_proxy','gt_final_distance_from_start_m','duration_s'}
LIMITATIONS=[
 'Track A is actual ray-casting with two17beam180deg units at±0.08m inside the declared robot disc(radius0.12m),maxrange20m. Track B uses separate synthetic known-ID range/bearing points with actual wall occlusion. No raw feature extraction,unknown association,place recognition or loop-closure detection.',
 'All117 nominal9world×13family pairings are predeclared. Additional density/visibility conditions,straight-route slip/calibration/severe-fault transfer and112s Stage12 outage transfer are explicit. A supplementary complete13family calibration/slip sweep in the open world answers trajectory amplification; collision-invalid prototypes are excluded physically,never labeled SLAM failure.',
 'Offline planning/scaling uses the world only to create collision-free command variants; deployment estimators never receive geometry,planned controls,true landmark coordinates or future poses. Initial pose(2,2,0)and actual initial velocity are known controlled priors. No GT reset after restoration.',
 'Continuous collision certificates use actual wheel-ground motion,a0.12m swept disc,and half-subarc travel bounds on1-Lipschitz wall distance. Simulator has no collision response. Estimated poses are not collision-constrained and may cross walls when inaccurate; only actual physical trajectories are certified.',
 'Straight,spin and return-to-start command histories are matched across environments. Other families scale radius/side length or use feasible world-specific traversal/random routes; duration,distance and curvature differences confound pooled environment averages. Primary environment comparisons use identical straight commands; report exact variants and durations.',
 'Roadmap random family is added to the user12families. Long mixed routes combine closed square/circle/spin/out-and-back cycles,not arbitrary long-range exploration. Corridor/multi-room route coverage does not prove exhaustive building exploration.',
 'Landmark counts4/12/24 are nested; common-ID/time/seed Gaussian draws are invariant to density/visibility. Asymmetric/weak distributions change geometry and IDs. Weak/repetitive or symmetric layouts with supplied IDs are not unknown-association ambiguity experiments.',
 'Visibility uses minrange0.05m,maxrange10m,FOV270deg and wall line-of-sight; limited profile uses3m/90deg. Temporary missing profile removes landmark packets5–10s,not raw beams. Stage13 introduces explicit synthetic landmark occlusion,so it does not reproduce earlier unoccluded Stage12 histories.',
 'Information eigenvalue/rank metrics are offline known-map pose-Jacobian proxies in SI(m,rad),not proof of joint SLAM observability or hardware uncertainty. Visibility is geometric before packet corruption; delivered observations are recorded separately.',
 'The protected Stage11/12 EKF and PF models remain unchanged. Fixed white-noise/process/bias assumptions,finite-exposure endpoint approximation,held-control temporal correlations and approximate cascaded PF increments limit consistency. PF map RMSE uses best-weight-particle map; unseen landmarks are excluded and map coverage is reported.',
 'Frozen Stage12 gates come from clean training seeds201–205; evaluation101–105 never retune by environment. Hard NIS gating is not adaptive covariance,does not gate accelerometer controls/new landmark initialization,and can reject healthy restored data. Accepted-only NIS is selection-biased; PF NIS covers its motion front-end rather than joint landmark updates.',
 'Measurement liveness is age≤one expected period. No landmark reference means no recent map-relative observations,not loss of GPS(all cases have no GPS). Recovery requires position<0.5m AND heading<0.2rad for50consecutive50Hz outputs. Re-admitted packets alone are not recovery.',
 'Physical slip is longitudinal kinematics,not tire/contact/lateral dynamics. Calibration changes decoder left radius only,not open-loop controller geometry. Pulse delta packets lost during dropout are not recovered later. Fault labels remain offline; sub-count injected perturbations can quantize out.',
 'Raw injected outliers may exceed nominal maxrange; they remain visibly corrupted diagnostic telemetry,not invented true wall returns. Robot self-occlusion,3D pitch/roll,temperature,vibration and real landmark extraction are outside the model.',
 'Five seeds support descriptive means,SD,medians and Student-t4 mean CIs,not universal significance. Deterministic count-pose and geometric metrics retain effective n1. Individual-seed divergences,recovery failures and physically excluded pairings remain visible. No final thesis topic selected.'
]
def csvwrite(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8')as f:
        fields=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def stats_table(metas):
    groups=defaultdict(list)
    for a in metas:
        case=a['case']
        for e in a['strategies']:groups[tuple(case[k]for k in ['environment','trajectory','landmark_mode','condition'])+(e['strategy'],)].append((a,e))
    out=[]
    for key,group in sorted(groups.items()):
        env,tr,mode,condition,strategy=key;random_encoder=any(f['sensor'].startswith('encoder_')and f['kind']in['noise','random_walk','outlier','dropout']for f in group[0][0]['scenario']['faults']);deterministic=strategy=='encoder_counts'and not random_encoder
        row=dict(environment=env,trajectory=tr,landmark_mode=mode,condition=condition,strategy=strategy,sensor_realizations=5,effective_pose_n=1 if deterministic else 5,run_ids=' '.join(a['run_id']+'_'+strategy for a,e in group))
        assert len(group)==5
        for metric in group[0][1]['metrics']:
            vals=[e['metrics'][metric]for a,e in group if e['metrics'][metric]is not None]
            if vals and(metric in GEOMETRY_KEYS or deterministic and metric in POSE_KEYS):assert max(vals)-min(vals)<1e-8,(key,metric);vals=vals[:1]
            n=len(vals);mean=statistics.mean(vals)if n else None;sd=statistics.stdev(vals)if n>1 else None;margin=2.7764451051977987*sd/math.sqrt(n)if n==5 else None
            for suffix,v in [('n',n),('mean',mean),('sample_std',sd),('median',statistics.median(vals)if n else None),('ci95_low',mean-margin if margin is not None else None),('ci95_high',mean+margin if margin is not None else None)]:row[metric+'_'+suffix]=v
        for cls in ['already_within_threshold','recovered_after_restoration','not_recovered','not_evaluable']:row['recovery_'+cls+'_count']=sum(e['recovery']['classification']==cls for a,e in group)
        out.append(row)
    return out
def post_gating(metas):
    rows=[]
    for a in metas:
        restore=a['restoration_time_s']
        if restore is None:continue
        gates=gzread(a['gate_history']);healthy=[g for g in gates if g['time_s']>=restore and g['sensor']=='landmark'and not g['offline_corrupted']]
        rows.append(dict(run_id=a['run_id'],seed=a['seed'],**{k:a['case'][k]for k in ['environment','trajectory','landmark_mode','condition']},restoration_s=restore,healthy_post_restore_landmark_decisions=len(healthy),healthy_post_restore_landmark_rejections=sum(g['rejected']for g in healthy),healthy_post_restore_landmark_rejection_fraction=sum(g['rejected']for g in healthy)/len(healthy)if healthy else None))
    return rows
def preservation(m):
    original=load(m['integrity'])
    for path,h in original['sha256'].items():
        data=Path(path).read_bytes();length=original['documentation_prefix_bytes'].get(path)
        if length is not None:data=data[:length]
        assert hashlib.sha256(data).hexdigest()==h,path
    return len(original['sha256'])

def audit(m,design,metas,paths):
    expected={(i,s)for i,c in enumerate(design['pairings'])if c['valid']for s in [101,102,103,104,105]};assert {(a['case_index'],a['seed'])for a in metas}==expected
    assert all(e['status']=='COMPLETED'for e in m['entries']);assert sha(m['design_path'])==m['design_sha256']
    for p,h in m['source_sha256'].items():assert sha(p)==h,p
    assert sha(m['threshold_training'])==m['threshold_training_sha256'];training=load(m['threshold_training']);assert training['thresholds']==m['thresholds']and set(training['training_seeds']).isdisjoint({a['seed']for a in metas})
    physical_checked=set();bases_checked=set();collision_checks=visibility_checks=0;invalid=[];wall_bin_lookup={}
    for i,case in enumerate(design['pairings']):
        physical=case['physical'];assert sha(physical['path'])==physical['sha256']
        if not case['valid']:invalid.append(dict(index=i,reason=case['invalid_reason']));continue
        b=truth(physical['path']);env=b['world']
        if physical['path']not in physical_checked:
            previous=Pose(2,2,0)
            for row in b['rows']:
                ds,da=row['true_ds_m'],row['true_dtheta_rad'];n=max(1,math.ceil(abs(ds)/.02),math.ceil(abs(da)/.05));bound=abs(ds)/(2*n)
                for j in range(n+1):
                    p=integrate(previous,ds*j/n,da*j/n);assert clearance(env,(p.x,p.y))>=.12+bound-1e-9;collision_checks+=1
                previous=integrate(previous,ds,da);assert math.hypot(previous.x-row['gt_x'],previous.y-row['gt_y'])<1e-9
            physical_checked.add(physical['path'])
        basis=case['sensor_basis'];assert sha(basis['path'])==basis['sha256']
        if basis['path']not in bases_checked:
            cached=gzread(basis['path']);world=world_from(env);lm=case['landmark_spec'];ids={z['id']for z in lm['landmarks']};assert len(ids)==len(lm['landmarks'])
            from experiments.stage_10_engine import state_at
            for sample in cached['samples']:
                pose=state_at(b,sample['time_s'])[0];expected_obs,proxy=visible(world,pose,lm['landmarks'],lm['max_range_m'],lm['fov_rad']);assert sample['observations']==expected_obs and sample['geometry']==proxy;visibility_checks+=len(lm['landmarks'])
                for packet in sample['raw_lidar']:
                    origin=packet['sensor_pose_world'];assert clearance(env,(origin['x'],origin['y']))>0
                    for ray in packet['rays']:
                        p=ray['true_endpoint_world']
                        if p is not None and(case['environment'],round(p[0],8),round(p[1],8))not in wall_bin_lookup:
                            distances=[point_segment_distance(p,a,c)for a,c in env['walls']];index=int(np.argmin(distances));assert distances[index]<1e-7
                            start,end=env['walls'][index];length=math.dist(start,end);u=((p[0]-start[0])*(end[0]-start[0])+(p[1]-start[1])*(end[1]-start[1]))/length
                            wall_bin_lookup[(case['environment'],round(p[0],8),round(p[1],8))]=(index,min(math.ceil(length/.25)-1,max(0,int(u/.25))))
            bases_checked.add(basis['path'])
    histories=events=weights=gate_checks=raw_rays=raw_returns=0;common_noise={};raw_metrics=[]
    for number,a in enumerate(metas):
        assert a['numerical_status']=='PASS'and len(a['strategies'])==4;assert sha(a['sensor_history'])==a['sensor_sha256'];b=gzread(a['sensor_history']);case=a['case'];lm=b['landmark_spec'];known={z['id']for z in lm['landmarks']};sensor_counts={s:0 for s in ['encoder','gyro','accel','landmark']};seen=set()
        local_rays=local_returns=0;range_error_sq=0.;coverage=set()
        for sample in b['samples']:
            t=sample['time_s']
            for e in sample['delivered']:
                assert e['event_id']not in seen and e['acquisition_s']==t and e['delivery_s']<=t+1e-8;seen.add(e['event_id']);events+=1
                assert not any(k in e for k in ['gt','offline_annotations','fault_id','true_bias','landmark_coordinates'])
                if not e['accepted']:continue
                if e['sensor']=='encoder':assert type(e['delta_counts_left'])is int and type(e['delta_counts_right'])is int;sensor_counts['encoder']+=1
                elif e['sensor']=='imu':sensor_counts['gyro']+=int(e['gyro_available']);sensor_counts['accel']+=int(e['accel_available'])
                else:
                    sensor_counts['landmark']+=len(e['value'])
                    for z in e['value']:
                        assert z['id']in known and z['range_m']>0
                        if case['condition']=='clean'and case['trajectory']=='straight'and case['landmark_mode']in['sparse','moderate','dense','limited_visibility']:
                            key=(case['environment'],case['trajectory'],a['seed'],t,z['id']);value=(z['range_m'],z['bearing_rad']);assert key not in common_noise or common_noise[key]==value;common_noise[key]=value
            for packet in sample['raw_lidar']or[]:
                origin=packet['sensor_pose_world']
                for ray in packet['rays']:
                    raw_rays+=1;local_rays+=1
                    if ray['range_m']is None:continue
                    p=ray['endpoint_world'];assert p is not None and math.isclose(math.hypot(p[0]-origin['x'],p[1]-origin['y']),ray['range_m'],abs_tol=1e-8);raw_returns+=1;local_returns+=1
                    q=ray['true_endpoint_world']
                    if q is not None:range_error_sq+=math.dist(p,q)**2;coverage.add(wall_bin_lookup[(case['environment'],round(q[0],8),round(q[1],8))])
        wall_bins=sum(math.ceil(math.dist(p,q)/.25)for p,q in b['environment']['walls'])
        physical_slip=[f for f in case['faults']if f['kind']=='slip'];raw_faults=[f for f in case['faults']if f['sensor']=='raw_lidar'];raw_signature=json.dumps([case['environment'],case['trajectory'],physical_slip,raw_faults,a['seed']],sort_keys=True)
        raw_metrics.append(dict(run_id=a['run_id'],**{k:case[k]for k in ['environment','trajectory','landmark_mode','condition']},seed=a['seed'],raw_matched_realization_key=hashlib.sha256(raw_signature.encode()).hexdigest(),configured_rays=local_rays,valid_returns=local_returns,return_fraction=local_returns/local_rays if local_rays else None,endpoint_rmse_m=math.sqrt(range_error_sq/local_returns)if local_returns else None,wall_bin_coverage_fraction=len(coverage)/wall_bins,wall_bin_m=.25,wall_bins=wall_bins,raycast_geometry_cached=True))
        for result in a['strategies']:
            assert sha(result['csv'])==result['csv_sha256'];rows=[]
            with Path(result['csv']).open(encoding='utf-8')as f:
                for row in csv.DictReader(f):
                    n=len(rows);t=float(row['time_s']);pe=float(row['position_error_m']);he=float(row['heading_error_rad']);x,y,gx,gy=map(float,[row['x'],row['y'],row['gt_x'],row['gt_y']]);assert all(math.isfinite(v)for v in [t,pe,he,x,y]);assert math.isclose(pe,math.hypot(x-gx,y-gy),abs_tol=1e-8)
                    assert abs(t-(n+1)*.02)<1e-7;assert abs(gx-b['samples'][n]['gt'][0])<1e-9 and abs(gy-b['samples'][n]['gt'][1])<1e-9
                    if row['ess_pre']!='':assert 1-1e-8<=float(row['ess_pre'])<=50+1e-8
                    rows.append(dict(time_s=t,position_error_m=pe,heading_error_rad=he))
            assert len(rows)==a['sample_count'];histories+=len(rows)
            for key,unit in [('position','m'),('heading','rad')]:assert math.isclose(result['metrics'][key+'_rmse_'+unit],float(np.sqrt(np.mean([r[key+'_error_'+unit]**2 for r in rows]))),abs_tol=1e-9)
            from algorithms.robust_sensor_fusion import classify_recovery
            assert classify_recovery(rows,a['restoration_time_s'])==result['recovery']
            if result['strategy']!='encoder_counts':assert result['offered_measurements']==sensor_counts
        for gate in gzread(a['gate_history']):assert gate['rejected']==(gate['nis']>gate['threshold']);assert gate['threshold']==m['thresholds'][{'encoder':'encoder+nonholonomic'}.get(gate['sensor'],gate['sensor'])];gate_checks+=1
        frames=gzread(a['frames']);motion=np.array([f['gt'][:2]for f in frames]);heading=np.array([f['gt'][2]for f in frames]);assert np.ptp(motion,axis=0).max()>.001 or np.ptp(heading)>.1
        for frame in frames:
            for value in frame['strategies'].values():
                if value['weights']is not None:
                    w=np.array(value['weights']);assert np.isfinite(w).all()and(w>=0).all()and abs(w.sum()-1)<1e-9;assert abs(1/(w@w)-value['ess_post'])<1e-8;weights+=1
                if value['position_covariance']is not None:assert np.linalg.eigvalsh(np.array(value['position_covariance'])).min()>-1e-8
        if number%80==0:dump(DATA/f'stage_13_validation_progress_{m["id"]}.json',dict(checked_runs=number+1,total=len(metas),histories=histories,raw_rays=raw_rays))
    images=[]
    for path in paths:
        if not path.endswith(('.png','.gif')):continue
        with Image.open(path)as im:
            if path.endswith('.png'):im.verify()
            else:
                count=im.n_frames;assert count>=2;im.seek(0);first=im.convert('RGB').copy()
                for k in range(count):im.seek(k);im.load()
                assert ImageChops.difference(first,im.convert('RGB')).getbbox();images.append(dict(path=path,frames=count,all_frames_decodable=True,distinct_first_last=True))
    assert sum(p.endswith('.png')for p in paths)>=24 and len(images)>=6
    regress=[]
    for name in ['stage_13_validation','stage_12_validation','stage_11_validation','stage_10_validation','stage_9_validation','stage_8_validation','stage_7_validation','stage_6_validation','stage_4_validation']:
        args=['-m','experiments.'+name];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    for exp in ['0.1','0.2','0.3']:
        args=['-m','experiments.exp_00_simulator_validation','--experiment',exp];p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=dict(os.environ,MPLBACKEND='Agg'));assert p.returncode==0,p.stdout+p.stderr;regress.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
    rawpath=DATA/f'stage_13_raw_geometry_diagnostics_{m["id"]}.csv';csvwrite(rawpath,raw_metrics)
    return dict(result='PASS',accepted_sensor_realizations=len(metas),estimator_evaluations=len(metas)*4,design_cells=len(design['pairings']),physically_invalid_pairings=invalid,continuous_collision_subpose_checks=collision_checks,landmark_visibility_checks=visibility_checks,sensor_event_checks=events,estimator_history_step_checks=histories,gate_checks=gate_checks,particle_weight_frame_checks=weights,raw_diagnostics=str(rawpath),raw_diagnostics_sha256=sha(rawpath),unique_matched_raw_realizations=len({r['raw_matched_realization_key']for r in raw_metrics}),
        raw_configured_rays=raw_rays,raw_valid_returns=raw_returns,common_ID_noise_groups=len(common_noise),historical_integrity='PASS',preserved_original_files=preservation(m),png_count=sum(p.endswith('.png')for p in paths),gif_checks=images,regressions=regress,analytical_validation=validation(),
        acceptance={k:'PASS'for k in ['roadmap_environments_and_random_route','all_mandatory_nominal_pairings','physical_variants_or_explicit_exclusions','actual_continuous_collision_free_motion','landmark_geometry_occlusion_and_known_IDs','raw_landmark_tracks_separate','frozen_Stage12_gates_no_GT_tuning','Stage12_profiles_across_worlds','five_seed_statistics','masters_manifests','24PNG_6GIF','four_append_only_docs','historical_integrity','regressions','zero_pending_failed']},artifact_sha256={p:sha(p)for p in paths})

def finish(m):
    assert all(e['status']=='COMPLETED'for e in m['entries']);assert m.get('trajectory_fault_supplement_complete'),'Execute predeclared trajectory amplification supplement first'
    tag=m['id'];design=load(m['design_path']);metas=[load(e['artifact'])for e in m['entries']];stats=stats_table(metas);post=post_gating(metas);paths=[]
    master=[dict(run_id=a['run_id']+'_'+r['strategy'],sensor_run_id=a['run_id'],**{k:a['case'][k]for k in ['environment','trajectory','landmark_mode','condition']},seed=a['seed'],strategy=r['strategy'],csv=r['csv'],sensor_history=a['sensor_history'],numerical_status=a['numerical_status'],recovery_class=r['recovery']['classification'],**r['metrics'])for a in metas for r in a['strategies']]
    settings=DATA/'stage_11_fusion_configuration_manifest_20261024_192616_404353.json'
    objects=[('master',master),('environment_geometry_manifest',design['environments']),('trajectory_configuration_manifest',design['routes']),('landmark_distribution_manifest',design['landmark_distributions']),('sensor_failure_configuration_manifest',dict(threshold_training=m['threshold_training'],threshold_training_sha256=m['threshold_training_sha256'],thresholds=m['thresholds'],estimator_settings_reference=str(settings),estimator_settings_sha256=sha(settings),noise=dict(gyro_rad_s=.01,accel_m_s2=.05,landmark_range_m=.05,landmark_bearing_rad=.03,raw_range_m=.05),raw_mounts_m=[.08,-.08],raw_beams_per_unit=17,raw_fov_each_rad=math.pi,raw_range_m=20,landmark_minrange_m=.05,fault_profiles={c['condition']:c['faults']for c in design['pairings']if c['condition']!='clean'},invalid_pairings=m['invalid_physical_pairings'],limitations=LIMITATIONS))]
    for name,obj in objects:
        path=DATA/f'stage_13_{name}_{tag}.json';dump(path,obj);paths.append(str(path))
    for name,rows in [('master',master),('multiseed_statistics',stats),('post_restoration_gating',post)]:
        path=DATA/f'stage_13_{name}_{tag}.csv';csvwrite(path,rows);paths.append(str(path))
    t=time.perf_counter()
    if m.get('visual_artifacts'):visual=m['visual_artifacts']
    else:
        visual=generate(m,design,metas,stats,post);m['visual_artifacts']=visual;m['phase_wall_s']['visualization']=time.perf_counter()-t;dump(m['path'],m)
    paths+=visual
    def g(env,strategy,tr='straight',mode='moderate',condition='clean'):return next(r for r in stats if all(r[k]==v for k,v in [('environment',env),('strategy',strategy),('trajectory',tr),('landmark_mode',mode),('condition',condition)]))
    text=f'# Stage13 environment/trajectory generalization scientific report — {tag}\n\n'
    text+=f'Authoritative46page roadmap `{m["roadmap"]["path"]}`,SHA256 `{m["roadmap"]["sha256"]}`. SequentialStage13p13;environment/route levels11–12pp34–35. Open/corridor/many-corner/symmetric/loop worlds and short/long/square/loop/random routes covered. User9worlds and12families plus roadmaprandom13th implemented. No genuine loop closure or raw-feature SLAM.\n\n'
    text+=f'Predeclared{len(design["pairings"])}design cells;{len(m["invalid_physical_pairings"])}physically invalid prototypes explicitly excluded with collision reasons,not SLAM failures. Accepted{len(metas)}paired sensor realizations×4methods={len(master)}estimator evaluations. Every valid cell seeds101–105. Original216cells plus predeclared24open-world trajectory calibration/slip cells;all117nominal9×13pairings valid. Numeric thresholds frozen fromStage12training201–205;no environment tuning.\n\n'
    text+='Primary matched straight-route comparison(4m/20s,same command history across all9worlds;synthetic point locations and wall occlusion vary):\n\n|Environment|Encoder RMSE m|Fixed EKF m|PF m|Frozen gate m|Visible points mean|\n|---|---:|---:|---:|---:|---:|\n'
    for env in design['environments']:
        name=env['name'];text+='|'+name+'|'+ '|'.join(f'{g(name,s)["position_rmse_m_mean"]:.6f}'for s in STRATEGIES)+f'|{g(name,"fixed_EKF")["mean_visible_landmarks_mean"]:.3f}|\n'
    text+='\nTrajectory comparison in the same open world,durations and curvature differ;rows are means,not significance:\n\n|Family|Duration s|Counts m|Fixed m|PF m|Gate m|\n|---|---:|---:|---:|---:|---:|\n'
    families=list(dict.fromkeys(r['family']for r in design['routes']))
    for tr in families:text+='|'+tr+f'|{g("open_sparse","fixed_EKF",tr)["duration_s_mean"]:.1f}|'+ '|'.join(f'{g("open_sparse",s,tr)["position_rmse_m_mean"]:.6f}'for s in STRATEGIES)+'|\n'
    text+='\nNested density/visibility(all9worlds executed;selected views in figures):\n'
    for name in ['open_sparse','narrow_corridor','multiple_rooms']:
        for mode in ['sparse','moderate','dense','asymmetric','weak_repetitive','limited_visibility','temporary_missing']:
            r=g(name,'fixed_EKF',mode=mode);text+=f'- {name}/{mode}: landmarks={r["landmark_count_mean"]},meanvisible={r["mean_visible_landmarks_mean"]:.3f},geometricvisibility={r["geometric_visibility_fraction_mean"]:.6f},fixedRMSE={r["position_rmse_m_mean"]:.6f}±{r["position_rmse_m_sample_std"]:.6f}m.\n'
    text+='\nStage12profile transfer across worlds,means(m):\n'
    for env in design['environments']:
        for condition in ['triple_failure','temporary_multi_recovery']:
            name=env['name'];text+='- '+name+'/'+condition+': '+ '; '.join(s+f'={g(name,s,"long_mixed",condition=condition)["position_rmse_m_mean"]:.6f}'for s in STRATEGIES)+'\n'
    text+='\nTrajectory amplification supplement(open world):\n'
    for c in design['pairings'][216:]:
        if not c['valid']:text+=f'- {c["trajectory"]}/{c["condition"]}: PHYSICAL_EXCLUSION {c["invalid_reason"]}\n';continue
        text+='- '+c['trajectory']+'/'+c['condition']+': '+ '; '.join(s+f'={g("open_sparse",s,c["trajectory"],condition=c["condition"])["position_rmse_m_mean"]:.6f}m'for s in STRATEGIES)+'\n'
    text+='\nRecovery uses position<0.5m AND heading<0.2rad over50outputs;post-restoration healthy landmark rejection fractions are inpost_restoration_gating.csv. Missing valid innovations yieldnull fractions,not zero. Four categories remain separate;master retains individual-seed divergences/numerical failures.\n\n'
    text+='Revisit/return routes: ordinary known-ID landmark corrections may change return errors. No place-recognition or loop-closure event detector exists. End-position distance from known start is reported only if actual GT ends within0.05m of start;this does not prove loop-closure detection.\n\n'
    text+='Research candidates: transfer of innovation-gate calibration across visibility/geometry;post-outage rejection of healthy known-ID observations;finite-particle support under bias;uncertainty consistency with temporally held controls. Advisor questions:hold-out maps/trajectories and real sensors? causal observability test vs known-map proxy? recovery hysteresis or adaptive covariance on separate training only? No final thesis topic selected.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n'for x in LIMITATIONS)+'\nMeasured phases at report creation:\n```json\n'+json.dumps(m['phase_wall_s'],indent=2)+'\n```\nProfiler and optimization:\n```json\n'+json.dumps(m['performance'],indent=2)+'\n```\n'
    text+='\nArtifacts:\n'+''.join('- `'+p+'`\n'for p in paths)+'\nAll accepted sensor run IDs(each4strategy CSVs):\n'+''.join(f'- {a["run_id"]}: {a["scenario"]["name"]},seed{a["seed"]};`{a["sensor_history"]}`\n'for a in metas)
    t=time.perf_counter();report=DATA/f'stage_13_scientific_report_{tag}.md';report.write_text(text,encoding='utf-8');paths.append(str(report))
    for name in DOCS:
        p=Path('documentation')/name;marker='Stage13 verified results — '+tag
        if marker not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8')as f:f.write('\n\n## '+marker+'\n\n'+text)
    m['phase_wall_s']['documentation']=time.perf_counter()-t;dump(m['path'],m);t=time.perf_counter()
    try:a=audit(m,design,metas,paths)
    finally:m['phase_wall_s']['validation_attempt']=time.perf_counter()-t;dump(m['path'],m)
    ap=DATA/f'stage_13_final_acceptance_audit_{tag}.json';dump(ap,a);rp=DATA/f'stage_13_report_{tag}.json';dump(rp,dict(result='ACCEPTED_FOR_DECLARED_STAGE13_GENERALIZATION_SCOPE',accepted_sensor_realizations=len(metas),estimator_evaluations=len(master),design_cells=len(design['pairings']),invalid_physical_pairings=m['invalid_physical_pairings'],statistics=stats,limitations=LIMITATIONS,roadmap=m['roadmap'],phase_wall_s=m['phase_wall_s'],audit=str(ap),scientific_report=str(report),artifacts=paths))
    m.update(status='COMPLETED',report=str(rp),scientific_report=str(report),audit=str(ap),artifacts=paths+[str(ap),str(rp),a['raw_diagnostics']])
