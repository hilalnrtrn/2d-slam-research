"""Saved physical-count algebra, matched SLAM inputs and final preservation audit."""
import csv
import hashlib
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image,ImageChops
from simulator.physical_encoder import EncoderConfig,integrate
from simulator.robot import Pose
from experiments.stage_6_engine import ROOT,read,digest
from experiments.stage_9_engine import configurations,TRAJECTORIES,SEEDS,cached_gzip,build_physical


def records(meta):
    with (ROOT/meta['csv']).open(encoding='utf-8') as f:
        return [{k:None if v=='' else float(v) for k,v in row.items()} for row in csv.DictReader(f)]


def validate_saved(state,metas,artifacts):
    expectedA={(c['name'],t,s) for c in configurations() for t in TRAJECTORIES for s in (SEEDS if c['physical_stochastic'] else [None])}
    expectedB={(c['name'],t,s) for c in configurations() for t in TRAJECTORIES if t!='slow' or c['name'] in ['clean_high','resolution_low','resolution_medium'] for s in SEEDS}
    aa=[m for m in metas if m['track']=='A'];bb=[m for m in metas if m['track']=='B']
    assert {(m['configuration']['name'],m['trajectory'],m['seed']) for m in aa}==expectedA and len(aa)==280
    assert {(m['configuration']['name'],m['trajectory'],m['seed']) for m in bb}==expectedB and len(bb)==735
    assert all(e['status']=='COMPLETED' for e in state['entries'])
    stepA=stepB=0;controls={};noncontact_truth={};physical_rows_checked=0
    for m in aa:
        b=cached_gzip(m['physical_path']);c=EncoderConfig(**m['configuration']['encoder']);rows=b['rows'];gt=odo=Pose(2,2,0);previous_counts=[0,0];previous_ideal=[0,0]
        assert m['ground_truth_sha256']==b['ground_truth_sha256'] and m['commands_sha256']==b['commands_sha256']
        assert m['trajectory'] not in controls or controls[m['trajectory']]==b['commands_sha256'];controls[m['trajectory']]=b['commands_sha256']
        if c.motor_relative_std==0 and m['configuration']['slip']=={'kind':'constant','left':0.,'right':0.}:
            assert m['trajectory'] not in noncontact_truth or noncontact_truth[m['trajectory']]==b['ground_truth_sha256']
            noncontact_truth[m['trajectory']]=b['ground_truth_sha256']
        for r in rows:
            assert type(r['delta_counts_left']) is int and type(r['delta_counts_right']) is int
            for i,side in enumerate(['left','right']):
                assert r[f'total_counts_{side}']==previous_counts[i]+r[f'delta_counts_{side}'];previous_counts[i]=r[f'total_counts_{side}']
                ideal=int(round(r[f'shaft_total_{side}_rad']*c.counts_per_revolution/(2*math.pi)))
                assert r[f'ideal_total_counts_{side}']==ideal
                assert r[f'delta_counts_{side}']==ideal-previous_ideal[i]+r[f'pulse_noise_{side}_counts'];previous_ideal[i]=ideal
                assert abs(r[f'quantization_{side}_rad'])<=math.pi/c.counts_per_revolution+1e-10
            l=c.left_radius_m*r['actual_phi_left_rad']*(1-r['left_slip']);rr=c.right_radius_m*r['actual_phi_right_rad']*(1-r['right_slip'])
            assert abs(r['ground_left_m']-l)<1e-12 and abs(r['ground_right_m']-rr)<1e-12
            assert abs(r['true_ds_m']-(l+rr)/2)<1e-12 and abs(r['true_dtheta_rad']-(rr-l)/c.actual_wheelbase_m)<1e-12
            dl=r['delta_counts_left']*2*math.pi/c.counts_per_revolution*c.calibrated_left_radius_m
            dr=r['delta_counts_right']*2*math.pi/c.counts_per_revolution*c.calibrated_right_radius_m
            assert abs(r['encoder_ds_m']-(dl+dr)/2)<1e-12 and abs(r['encoder_dtheta_rad']-(dr-dl)/c.calibrated_wheelbase_m)<1e-12
            gt=integrate(gt,r['true_ds_m'],r['true_dtheta_rad']);odo=integrate(odo,r['encoder_ds_m'],r['encoder_dtheta_rad'])
            assert np.allclose([gt.x,gt.y,gt.theta],[r['gt_x'],r['gt_y'],r['gt_theta']],rtol=0,atol=1e-11)
            assert np.allclose([odo.x,odo.y,odo.theta],[r['odometry_x'],r['odometry_y'],r['odometry_theta']],rtol=0,atol=1e-11)
            physical_rows_checked+=1
        assert abs(np.sqrt(np.mean([r['odometry_error_m']**2 for r in rows]))-m['metrics']['position_rmse_m'])<1e-12
        if m['configuration']['name'] in ['clean_high','pulse_noise_1.0','random_slip','intermittent_severe'] and m['trajectory']=='curved':
            replay=build_physical(m['configuration'],m['trajectory'],m['seed'] or 0)
            assert replay['rows']==rows,'Physical deterministic replay changed'
        stepA+=len(rows)
    matched={};obs_checked=0;particle_frames=0
    for m in bb:
        b=cached_gzip(m['physical_path']);obs=cached_gzip(m['observation_path']);rows=records(m)
        assert digest(obs)==m['observation_sha256'] and obs['ground_truth_sha256']==b['ground_truth_sha256']
        key=(b['ground_truth_sha256'],m['seed'])
        assert key not in matched or matched[key]==m['observation_sha256'];matched[key]=m['observation_sha256']
        assert len(rows)==len(b['rows'])==len(obs['packets'])
        for r,p,zs in zip(rows,b['rows'],obs['packets']):
            for key in ['gt_x','gt_y','gt_theta','encoder_ds_m','encoder_dtheta_rad','delta_counts_left','delta_counts_right']:assert r[key]==p[key]
            assert r['observation_count']==sum(z['status']=='VALID' for z in zs)
            if r['pre_neff'] is not None:
                assert abs(math.hypot(r['fastslam_x']-r['gt_x'],r['fastslam_y']-r['gt_y'])-r['fastslam_error_m'])<1e-12
                assert bool(r['resampled'])==(r['pre_neff']<25)
                assert abs(r['post_neff']-(50 if r['resampled'] else r['pre_neff']))<1e-8
                assert all(r[k]>=0 for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s'])
            obs_checked+=len(zs)
        if not m['metrics']['fastslam_numerical_failure']:
            assert abs(np.sqrt(np.mean([r['fastslam_error_m']**2 for r in rows]))-m['metrics']['fastslam_rmse_m'])<1e-12
        assert abs(sum(m['metrics'][k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s'])-m['metrics']['slam_computation_runtime_s'])<1e-12
        for f in cached_gzip(m['history'])['frames']:
            weights=np.array([p['weight'] for p in f['particles']]);assert np.isfinite(weights).all() and np.all(weights>=0) and abs(weights.sum()-1)<1e-10
            assert abs(1/np.sum(weights**2)-rows[f['step']]['pre_neff'])<1e-8;particle_frames+=1
            for mark in f['map'].values():
                P=np.array(mark['covariance']);assert np.isfinite(P).all() and np.allclose(P,P.T) and np.linalg.eigvalsh(P).min()>-1e-10
        stepB+=len(rows)
    visuals=[]
    for path in artifacts:
        p=ROOT/path;assert p.exists() and p.stat().st_size>0
        if p.suffix=='.png':
            with Image.open(p) as im:im.verify()
        if p.suffix=='.gif':
            with Image.open(p) as im:
                n=im.n_frames;first=im.convert('RGB')
                for k in range(n):im.seek(k);im.load()
                assert n>1 and ImageChops.difference(first,im.convert('RGB')).getbbox() is not None
                visuals.append({'path':path,'frames':n,'all_frames_decodable':True,'distinct_first_last':True})
    assert len(visuals)>=6 and sum(p.endswith('.png') for p in artifacts)>=20
    env=os.environ.copy();env['MPLBACKEND']='Agg';regressions=[]
    commands=[['-m','experiments.stage_9_validation'],['-m','experiments.stage_6_validation'],['-m','experiments.stage_4_validation']]+[['-m','experiments.exp_00_simulator_validation','--experiment',v] for v in ['0.1','0.2','0.3']]
    for args in commands:
        out=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env=env,text=True,capture_output=True,check=True)
        regressions.append({'arguments':args,'exit_code':out.returncode,'stdout':out.stdout,'stderr':out.stderr})
    original=read(ROOT/state['integrity'])
    for path,h in original['sha256'].items():
        data=(ROOT/path).read_bytes()
        if path in original['documentation_prefix_bytes']:data=data[:original['documentation_prefix_bytes'][path]]
        assert hashlib.sha256(data).hexdigest()==h,path
    for path,h in state['source_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,path
    return {'result':'PASS','completed_scientific_runs':1015,'A_physical_runs':280,'B_stochastic_SLAM_runs':735,'physical_design_cells':168,'physical_realizations':len(expectedA),'stochastic_SLAM_design_cells':147,
        'physical_step_checks':stepA,'SLAM_step_checks':stepB,'total_saved_step_checks':stepA+stepB,'observation_checks':obs_checked,'particle_frame_checks':particle_frames,
        'count_sign_quantization_slip_input_algebra':'PASS','ground_truth_independence_from_encoder_calibration_and_pulse_noise':'PASS','matched_observation_groups':len(matched),
        'fastslam_numerical_failure_runs':sum(m['metrics']['fastslam_numerical_failure'] for m in bb),'ekf_numerical_failure_runs':sum(m['metrics']['ekf_numerical_failure'] for m in bb),
        'visual_checks':visuals,'png_count':sum(p.endswith('.png') for p in artifacts),'gif_count':len(visuals),
        'preserved_original_files':len(original['sha256']),'historical_integrity':'PASS','regressions_once_at_final_gate':regressions}
