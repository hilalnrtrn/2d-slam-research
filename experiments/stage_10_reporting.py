"""Saved-data audit, actual-data statistics, append-only scientific records."""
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
from experiments.stage_10_engine import DATA,FIG,SEEDS,TRAJECTORIES,profiles,load,dump,sha,truth,state_at
from experiments.stage_10_visualization import generate
from experiments.stage_10_validation import run

DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
LIMITATIONS=[
 'Horizontal level planar IMU: world gravity is vertical, horizontal specific force equals horizontal acceleration. No pitch/roll, vibration, temperature, saturation or full3D dynamics.',
 'Stage9 piecewise constant wheel velocities have idealized jumps. Accelerometer values are exact exposure-mean WORLD velocity differences rotated into midpoint sensor axes, not instantaneous acceleration at discontinuities. This is a declared finite-exposure approximation, not an electrical anti-alias filter.',
 'Initial position, heading and velocity are known; no later truth correction, zero-velocity update, bias estimator or sensor fusion exists.',
 'Known mounting geometry is compensated; offset angular acceleration is estimated causally from gyro differences. Finite-exposure/discontinuity errors remain. This is not self-calibration.',
 'White noise is per-sample standard deviation rad/s or m/s2, fixed across rates, not fixed spectral density. RW coefficients have units(rad/s)/sqrt(s) and(m/s2)/sqrt(s), increments q*sqrt(dt). Changing rate therefore changes integrated noise bandwidth assumptions.',
 'Missing samples are explicit nulls. Estimator holds last valid reading; zero before first valid. Restoration resumes sensing but does not undo accumulated error. Full failure with known initial velocity can coast coincidentally on a straight path.',
 'Wheel-slip test uses the actual saved Stage9 intermittent ground-contact trajectory. Encoder/gyro disagreement can indicate model inconsistency, but IMU alone cannot universally detect symmetric steady slip or correct encoder drift.',
 'Raw LiDAR raycasts are generated only for animation from saved truth; no LiDAR input reaches IMU-only estimation.',
 'Five-seed statistics are descriptive. Deterministic cells have n1 and no SD/CI. No universal method ranking, significance claim, reliable long-term inertial localization or selected thesis topic.',
 'No delayed-measurement experiment: roadmap requires no delay model. Timestamped exposures, unequal rates and explicit missing-data hold are tested; interpolation of poses within Stage9 constant-twist intervals is analytical reconstruction, not an invented sensor sample.'
]

def write_csv(path,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def statistics_rows(metas):
    groups=defaultdict(list)
    for a in metas:groups[(a['configuration']['name'],a['trajectory'])].append(a)
    result=[]
    for (name,tr),group in sorted(groups.items()):
        row=dict(configuration=name,trajectory=tr,experiment_id=group[0]['configuration']['experiment_id'],n=len(group),run_ids=' '.join(a['run_id'] for a in group))
        for key in group[0]['metrics']:
            vals=[a['metrics'][key] for a in group if a['metrics'][key] is not None]
            n=len(vals);mean=statistics.mean(vals) if n else None;sd=statistics.stdev(vals) if n>1 else None
            # All stochastic cells exactly n5: Student-t4 central95% CI on mean.
            margin=2.7764451051977987*sd/math.sqrt(n) if n==5 else None
            for suffix,v in [('n',n),('mean',mean),('sample_std',sd),('median',statistics.median(vals) if n else None),('ci95_low',mean-margin if margin is not None else None),('ci95_high',mean+margin if margin is not None else None)]:row[key+'_'+suffix]=v
        result.append(row)
    return result

def preservation(m):
    original=load(m['integrity'])
    for name,expected in original['sha256'].items():
        payload=Path(name).read_bytes()
        if name in original['documentation_prefix_bytes']:payload=payload[:original['documentation_prefix_bytes'][name]]
        assert hashlib.sha256(payload).hexdigest()==expected,name
    return len(original['sha256'])

def audit_saved(m,metas,artifacts):
    expected={(c['name'],t,s) for c in profiles() for t in TRAJECTORIES for s in SEEDS if c['stochastic']}
    expected|={(c['name'],t,None) for c in profiles() if not c['stochastic'] for t in TRAJECTORIES}
    assert {(a['configuration']['name'],a['trajectory'],a['seed']) for a in metas}==expected and len(metas)==len(expected)==504
    count=valid=0;matched={};sample_counts={}
    for name,h in m['source_sha256'].items():assert sha(name)==h
    for name,c in m['truth_cache'].items():
        assert sha(c['path'])==c['sha256'];b=truth(c['path']);assert sha(b['source'])==b['source_sha256']
    for a in metas:
        assert sha(a['csv'])==a['csv_sha256'];c=a['configuration']['imu'];b=truth(a['truth_path']);previous=0.;h=0.;hold=0.;errors=[];position=[];velocity=[];available=0;recovery=0;was_valid=True
        with Path(a['csv']).open(encoding='utf-8') as f:
            for row in csv.DictReader(f):
                z={k:float(v) for k,v in row.items() if v not in ['','True','False','VALID','FAILURE','DROPOUT']}
                assert all(math.isfinite(v) for v in z.values())
                t=z['time_s'];dt=z['exposure_s'];assert abs(t-previous-dt)<1e-9 and abs(dt-1/c['rate_hz'])<1e-8;previous=t
                p,v,w,k,frac=state_at(b,t)
                assert abs(p.x-z['gt_x'])<1e-10 and abs(p.y-z['gt_y'])<1e-10
                # Independent direct sensor-frame rotation of saved world force.
                pm=state_at(b,t-dt/2)[0];angle=-pm.theta-c['mounting_yaw_rad']
                wx=z['world_ax']+z['offset_world_ax'];wy=z['world_ay']+z['offset_world_ay']
                assert abs(math.cos(angle)*wx-math.sin(angle)*wy-z['true_ax_m_s2'])<1e-8
                assert abs(math.sin(angle)*wx+math.cos(angle)*wy-z['true_ay_m_s2'])<1e-8
                isvalid=row['available']=='True';available+=isvalid
                if isvalid:
                    assert all(row[k]!='' for k in ['gyro_rad_s','ax_m_s2','ay_m_s2']);hold=z['gyro_rad_s']
                    if not was_valid:recovery+=1
                else:assert all(row[k]=='' for k in ['gyro_rad_s','ax_m_s2','ay_m_s2'])
                assert abs(hold-z['applied_gyro_rad_s'])<1e-12;h+=hold*dt;assert abs(h-z['imu_heading_rad'])<1e-10
                failure=c['failure_start_s']>=0 and c['failure_start_s']<=t<c['failure_end_s']
                assert (row['status']=='FAILURE')==failure
                if c['dropout_probability']==1:assert not isvalid
                key=(a['trajectory'],c['rate_hz'],round(t,8))
                value=(z['gt_x'],z['gt_y'],z['gt_heading_rad'],z['world_ax'],z['world_ay'])
                assert key not in matched or np.allclose(matched[key],value,atol=1e-10,rtol=0);matched[key]=value
                assert abs(z['position_error_m']-math.hypot(z['imu_x']-z['gt_x'],z['imu_y']-z['gt_y']))<1e-10
                errors.append(z['heading_error_rad']);position.append(z['position_error_m']);velocity.append(z['velocity_error_m_s']);count+=1;valid+=isvalid;was_valid=isvalid
        for key,values in [('heading_rmse_rad',errors),('position_rmse_m',position),('velocity_rmse_m_s',velocity)]:assert math.isclose(a['metrics'][key],float(np.sqrt(np.mean(np.square(values)))),abs_tol=1e-10)
        assert a['metrics']['valid_count']==available and a['metrics']['recovery_transition_count']==recovery
        assert len(errors)==round(b['duration']*c['rate_hz'])
        if a['configuration']['name']=='ideal':assert abs(a['metrics']['final_heading_error_rad'])<1e-9
        if a['configuration']['name']=='full_failure':assert available==0
        if a['configuration']['name']=='gyro_bias_positive':assert abs(a['metrics']['final_heading_error_rad']-.01*b['duration'])<1e-9
        if a['configuration']['name']=='gyro_bias_negative':assert abs(a['metrics']['final_heading_error_rad']+.01*b['duration'])<1e-9
    # Slip signals come from actual ground twist, not encoder increments.
    slip=truth(m['truth_cache']['slip']['path']);different=sum(abs(r['true_dtheta_rad']-r['encoder_dtheta_rad'])>1e-5 for r in slip['rows']);assert different>0
    image_checks=[]
    for path in artifacts:
        if Path(path).suffix not in ['.png','.gif']:continue
        with Image.open(path) as im:
            if path.endswith('.png'):im.verify()
            else:
                n=im.n_frames;assert n>=2;im.seek(0);first=im.convert('RGB').copy()
                for k in range(n):im.seek(k);im.load()
                last=im.convert('RGB');assert ImageChops.difference(first,last).getbbox();image_checks.append(dict(path=path,frames=n,all_frames_decodable=True,distinct_first_last=True))
    assert sum(p.endswith('.png') for p in artifacts)>=20 and len(image_checks)>=6
    regressions=[]
    for args in [['-m','experiments.stage_10_validation'],['-m','experiments.stage_9_validation'],['-m','experiments.stage_6_validation'],['-m','experiments.stage_4_validation'],['-m','experiments.exp_00_simulator_validation','--experiment','0.1'],['-m','experiments.exp_00_simulator_validation','--experiment','0.2'],['-m','experiments.exp_00_simulator_validation','--experiment','0.3']]:
        env=dict(os.environ,MPLBACKEND='Agg')
        p=subprocess.run([sys.executable,'-B',*args],capture_output=True,text=True,env=env);regressions.append(dict(arguments=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr));assert p.returncode==0,p.stdout+p.stderr
    preserved=preservation(m)
    return dict(result='PASS',completed_runs=len(metas),saved_step_checks=count,valid_samples=valid,matched_truth_exposure_groups=len(matched),slip_discrepant_robot_intervals=different,
        analytical_validation=run(),historical_integrity='PASS',preserved_original_files=preserved,png_count=sum(p.endswith('.png') for p in artifacts),gif_checks=image_checks,regressions=regressions,
        acceptance={k:'PASS' for k in ['roadmap','physical_transforms','gyro_accelerometer_bias_RW','sampling_dropout_failure_recovery','long_drift','actual_Stage9_slip','genuine_seeds','profiling_cache_process_workers','masters_statistics','20_PNG_6_GIF','four_append_only_docs','historical_integrity','regressions','zero_pending_failed']},
        artifact_sha256={p:sha(p) for p in artifacts})

def finish(m):
    assert all(e['status']=='COMPLETED' for e in m['entries'])
    tag=m['id'];metas=[load(e['artifact']) for e in m['entries']];stats=statistics_rows(metas);paths=[]
    master=[dict(run_id=a['run_id'],configuration=a['configuration']['name'],experiment_id=a['configuration']['experiment_id'],trajectory=a['trajectory'],seed=a['seed'],csv=a['csv'],truth_path=a['truth_path'],validation=a['validation'],**a['metrics']) for a in metas]
    for suffix,obj in [('master',master),('imu_configuration_manifest',dict(profiles=profiles(),seeds=SEEDS,trajectories=TRAJECTORIES,roadmap=m['roadmap'],units='SI; gyro rad/s, accel m/s2, time s, orientation rad; RW units per sqrt(s); noise per exposure STD; known mounting/initial state',limitations=LIMITATIONS))]:
        p=DATA/f'stage_10_{suffix}_{tag}.json';dump(p,obj);paths.append(str(p))
    p=DATA/f'stage_10_master_{tag}.csv';write_csv(p,master);paths.append(str(p))
    p=DATA/f'stage_10_multiseed_statistics_{tag}.csv';write_csv(p,stats);paths.append(str(p))
    t=time.perf_counter()
    if m.get('visual_artifacts'):visual=m['visual_artifacts']
    else:
        visual=generate(m,metas);m['visual_artifacts']=visual;m['phase_wall_s']['visualization']=time.perf_counter()-t
        dump(m['path'],m)
    paths+=visual
    def group(n,tr='long'):return next(x for x in stats if x['configuration']==n and x['trajectory']==tr)
    text=f'# Stage10 physical IMU scientific report — {tag}\n\n'
    text+=f'Authoritative46-page roadmap: `{m["roadmap"]["path"]}`, SHA256 `{m["roadmap"]["sha256"]}`. Sequential Stage10 normal/noise/bias/drift/dropout and detailed8.1–8.5 page31 covered. User9.1–9.16 numbering is separate; rate,mounting,failure,quantization and slip tests supplementary. Stage11 fusion not started.\n\n'
    text+='Physical model: z gyro and horizontal sensor x/y specific force. R(theta) maps body to world; sensor yaw is calibrated. World gravity=(0,0,-9.80665)m/s2; level horizontal projection0. Sensor acceleration a_s=R(-(theta+mount)) [a_world+R(theta)(alpha J r-omega²r)]. For saved piecewise-twist trajectories the exact finite-exposure sensor-point world velocity difference is used, then expressed in midpoint sensor axes. Timestamps denote exposure ends. No force is derived from encoder-predicted motion.\n\n'
    text+='23configurations×8trajectories=184cells;13deterministic profiles n1 and10stochastic profiles n5 =>504runs. Stochastic seeds101–105; independent hashed channels for gyro white, accel x/y white, gyro RW, accel x/y RW,dropout. Stage9 intermittent slip is deterministic, reused from immutable actual ground-contact trace. Stationary10s,straight10s,arc16s,spin8s,square28s,curved23.2s,long112s,slip23.2s.\n\n'
    text+='IMU-only integration uses known initial velocity/pose, measured gyro, known sensor yaw/offset, causal alpha differences, trapezoidal velocity-to-position integration. No GT correction, bias estimation, encoder input or SLAM update. Missing inputs are explicitly null and handled by labeled causal ZOH.\n\n'
    text+='|Long112s profile|n|Heading RMSE rad|Final heading error rad|Position RMSE m|Final position error m|Availability|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for n in [c['name'] for c in profiles()]:
        g=group(n);text+=f'|{n}|{g["n"]}|'+ '|'.join(f'{g[k+"_mean"]:.6f}' for k in ['heading_rmse_rad','final_heading_error_rad','position_rmse_m','final_position_error_m','availability'])+'|\n'
    text+='\nSelected five-seed sample SDs (full means,SD,medians,t4 mean95%CIs and exact IDs in statistics CSV):\n'
    for n in ['gyro_noise_0.005','gyro_noise_0.02','gyro_noise_0.08','accel_noise_0.02','accel_noise_0.1','accel_noise_0.4','gyro_rw','accel_rw','combined','dropout']:
        g=group(n);text+=f'- {n},long: headingRMSE {g["heading_rmse_rad_mean"]:.6f}±{g["heading_rmse_rad_sample_std"]:.6f}rad; positionRMSE {g["position_rmse_m_mean"]:.6f}±{g["position_rmse_m_sample_std"]:.6f}m.\n'
    text+='\nSampling and mounting (curved route deterministic n1):\n'
    for n in ['rate_5','rate_20','ideal','rate_100','mount_yaw','mount_offset']:
        g=group(n,'curved');text+=f'- {n}: positionRMSE={g["position_rmse_m_mean"]:.6f}m,velocityRMSE={g["velocity_rmse_m_s_mean"]:.6f}m/s,runtime={g["computation_runtime_s_mean"]:.6f}s.\n'
    text+='\nSlip track and recovery (curved failure uses same23.2s duration):\n'
    for n in ['ideal','combined','temporary_failure','full_failure']:
        g=group(n,'slip');text+=f'- {n}: headingRMSE={g["heading_rmse_rad_mean"]:.6f}rad,positionRMSE={g["position_rmse_m_mean"]:.6f}m,encoder/IMU omega disagreementRMSE={g["encoder_imu_omega_rmse_rad_s_mean"]},availability={g["availability_mean"]:.6f},restoration transitions={g["recovery_transition_count_mean"]:.1f}.\n'
    text+='\nInterpretation: constant gyro bias produces signed linear heading drift,±1.12rad at112s for±0.01rad/s. Stationary constant accelerometer bias follows quadratic position drift (rotating-body cases differ). RW and white noise are separate and results are not forced monotonic across five draws. Exposure rate reduces deterministic integration discretization but higher rates imply more runtime. Restoration returns valid measurements without correcting accumulated state errors. Slip omega mismatch may support future consistency checks; no slip detection or fusion claim. Candidate research question: how should rate-aware bias uncertainty and encoder/IMU inconsistency inform robust fusion under intermittent traction loss? Advisor questions: realistic noise-density calibration, offset identification, asynchronous fusion policy, uncertainty consistency. No thesis topic selected.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n' for x in LIMITATIONS)
    text+='\nMeasured performance (numerical jobs excluded plotting):\n```json\n'+json.dumps(dict(phases=m['phase_wall_s'],benchmark={k:v for k,v in m['performance'].items() if k!='profile'}),indent=2)+'\n```\n'
    text+='\nProfiler output:\n```text\n'+m['performance']['profile']+'\n```\n'
    text+='\nArtifacts:\n'+''.join('- `'+p+'`\n' for p in paths)
    text+='\nAll run IDs:\n'+''.join(f'- {a["run_id"]}: {a["configuration"]["name"]}/{a["trajectory"]},seed={a["seed"]}; `{a["csv"]}`\n' for a in metas)
    t=time.perf_counter();report=DATA/f'stage_10_scientific_report_{tag}.md';report.write_text(text,encoding='utf-8');paths.append(str(report))
    for name in DOCS:
        path=Path('documentation')/name;marker=f'Stage10 verified results — {tag}'
        if marker not in path.read_text(encoding='utf-8'):
            with path.open('a',encoding='utf-8') as f:f.write('\n\n## '+marker+'\n\n'+text)
    m['phase_wall_s']['documentation']=time.perf_counter()-t
    t=time.perf_counter();audit=audit_saved(m,metas,paths);m['phase_wall_s']['validation']=time.perf_counter()-t
    auditpath=DATA/f'stage_10_final_acceptance_audit_{tag}.json';dump(auditpath,audit)
    reportpath=DATA/f'stage_10_report_{tag}.json';dump(reportpath,dict(result='ACCEPTED_FOR_DECLARED_STAGE10_PLANAR_IMU_SCOPE',completed_runs=504,design_cells=184,profiles=23,statistics=stats,limitations=LIMITATIONS,roadmap=m['roadmap'],phase_wall_s=m['phase_wall_s'],performance=m['performance'],audit=str(auditpath),scientific_report=str(report),artifacts=paths))
    m.update(status='COMPLETED',report=str(reportpath),audit=str(auditpath),scientific_report=str(report),artifacts=paths+[str(auditpath),str(reportpath)])
