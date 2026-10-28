"""Independent saved-data, geometry, preservation and acceptance checks."""
import csv
import hashlib
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image,ImageChops
from experiments.stage_6_engine import ROOT,MARKS,SEEDS,digest,read
from experiments.stage_7_engine import profiles,read_gzip,recovery_metrics
from simulator.sensor_degradation import Degradation,DegradationInjector


def csv_records(meta):
    with (ROOT/meta['csv']).open(encoding='utf-8') as f:
        return [{k:None if v=='' else float(v) for k,v in r.items()} for r in csv.DictReader(f)]


def validate_saved(state,metas,artifacts):
    expected={(track,p['name'],seed) for track in ['A','B'] for p in profiles(track) for seed in SEEDS}
    actual={(m['specification']['track'],m['specification']['name'],m['specification']['seed']) for m in metas}
    assert expected==actual and len(metas)==280 and all(e['status']=='COMPLETED' for e in state['entries'])
    assert hashlib.sha256((ROOT/'algorithms/fastslam.py').read_bytes()).hexdigest()==state['core_sha256']
    clean={};event_count=0;step_count=0;matched_gaussian={};map_checks=0
    for m in metas:
        spec=m['specification'];track=spec['track'];seed=spec['seed'];profile=Degradation(**spec['degradation']);metric=m['metrics'];rows=csv_records(m)
        if seed not in clean:
            clean[seed]=read_gzip(ROOT/spec['input_path']);assert digest(clean[seed])==spec['input_sha256']
        inp=clean[seed];assert spec['input_sha256']==digest(inp)
        assert len(rows)==len(inp['samples'])==232
        history=read_gzip(ROOT/m['sensor_history'])['samples'];assert len(history)==232
        injector=DegradationInjector(profile,seed,track)
        selected={0,78,79,158,159,231};counts={'eligible_returns':0,'total_opportunities':0,'delivered_returns':0,'dropout_selected_count':0,'dropout_missing_count':0,'outlier_selected_count':0,'delivered_outlier_count':0,'failure_missing_count':0,'invalid_range_count':0}
        errors=[]
        for k,(packet,row,s) in enumerate(zip(history,rows,inp['samples'])):
            assert packet['time_s']==row['time_s']==s['time_s']
            assert (row['gt_x'],row['gt_y'],row['gt_theta'])==(s['gt']['x'],s['gt']['y'],s['gt']['theta'])
            assert (row['odo_x'],row['odo_y'])==(s['odometry']['x'],s['odometry']['y'])
            events=packet['events'];valid=[e for e in events if e['status']=='VALID'];eligible=[e for e in events if e['input_range_m'] is not None]
            assert len(valid)==row['delivered_returns'] and len(eligible)==row['eligible_returns']
            counts['total_opportunities']+=len(events);counts['eligible_returns']+=len(eligible);counts['delivered_returns']+=len(valid)
            for key,predicate in [('dropout_selected_count',lambda e:e['is_dropout']),('outlier_selected_count',lambda e:e['is_outlier']),('dropout_missing_count',lambda e:e['status']=='DROPOUT'),('failure_missing_count',lambda e:e['status']=='FAILURE'),('invalid_range_count',lambda e:e['status']=='INVALID_RANGE')]:counts[key]+=sum(predicate(e) for e in eligible)
            counts['delivered_outlier_count']+=sum(e['is_outlier'] for e in valid)
            errors.extend(e['range_m']-e['reference_range_m'] for e in valid)
            if profile.failed(row['time_s']):assert not valid
            # Independently replay adapter only, never rerun a robot/SLAM experiment.
            for e in events:
                replay=injector.apply(e['input_range_m'],e['input_bearing_rad'],row['time_s'],e['id'],e['reference_range_m'],e['reference_bearing_rad'])
                if k in selected:assert replay==e
            if track=='B' and row['pre_neff'] is not None:
                assert abs(math.hypot(row['fastslam_x']-row['gt_x'],row['fastslam_y']-row['gt_y'])-row['fastslam_error_m'])<1e-12
                assert bool(row['resampled'])==(row['pre_neff']<25)
                assert abs(row['post_neff']-(50 if row['resampled'] else row['pre_neff']))<1e-8
                if not valid:assert row['update_runtime_s']==0 and row['map_update_observation_count']==0
                for key in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s']:assert row[key]>=0
            event_count+=len(events)
        for key,value in counts.items():assert metric[key]==value,(m['run_id'],key)
        if errors:assert abs(float(np.sqrt(np.mean(np.square(errors))))-metric['sensor_range_rmse_m'])<1e-12
        else:assert metric['sensor_range_rmse_m'] is None
        if track=='A':
            assert all(metric[k] is None for k in ['localization_rmse_m','heading_rmse_rad','mean_ess','map_coverage'])
        else:
            if not metric['fs_numerical_failure']:
                assert abs(float(np.sqrt(np.mean([r['fastslam_error_m']**2 for r in rows])))-metric['localization_rmse_m'])<1e-12
            expected_recovery=recovery_metrics(rows,profile)
            for key,value in expected_recovery.items():assert metric[key]==value
            method_sum=sum(metric[k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s'])
            assert abs(method_sum-metric['total_computation_runtime_s'])<1e-12
            map_checks+=metric['map_freeze_checks']
            for snap in read_gzip(ROOT/m['particle_history'])['snapshots']:
                w=np.array([p['weight'] for p in snap['particles']]);assert np.isfinite(w).all() and np.all(w>=0) and abs(w.sum()-1)<1e-10
                assert abs(1/np.sum(w*w)-rows[snap['step']]['pre_neff'])<1e-8
            for landmark in m['final_map'].values():
                P=np.array(landmark['covariance']);assert np.isfinite(P).all() and np.allclose(P,P.T) and np.linalg.eigvalsh(P).min()>-1e-10
            if spec['family']=='gaussian':
                key=(seed,profile.range_std_m,profile.bearing_std_rad)
                assert key not in matched_gaussian or matched_gaussian[key]==m['injection_sha256']
                matched_gaussian[key]=m['injection_sha256']
        step_count+=len(rows)
    # Verify actual protected ray-caster reproduces clean reference geometry.
    from simulator.environment import Environment
    from simulator.lidar import Lidar
    from simulator.robot import Pose
    for inp in clean.values():
        env=Environment(walls=inp['world']['walls']);lidar=Lidar(1.5*math.pi,61,12)
        for k in [0,79,159,231]:
            s=inp['samples'][k];scan=lidar.scan(Pose(**s['gt']),env)
            assert scan.ranges==s['lidar_true_ranges_m'] and scan.angles==s['lidar_angles_rad']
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
    assert len(visuals)>=6
    for inp in clean.values():
        samples=inp['samples'];assert math.hypot(samples[-1]['gt']['x']-samples[0]['gt']['x'],samples[-1]['gt']['y']-samples[0]['gt']['y'])>1
        assert max(s['gt']['theta'] for s in samples)-min(s['gt']['theta'] for s in samples)>.5
    env=os.environ.copy();env['MPLBACKEND']='Agg';regressions=[]
    commands=[['-m','experiments.stage_7_validation'],['-m','experiments.stage_5_validation'],['-m','experiments.stage_4_validation']]+[['-m','experiments.exp_00_simulator_validation','--experiment',x] for x in ['0.1','0.2','0.3']]
    for args in commands:
        out=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env=env,text=True,capture_output=True,check=True)
        regressions.append({'arguments':args,'exit_code':out.returncode,'stdout':out.stdout,'stderr':out.stderr})
    original=read(ROOT/state['integrity']);mismatch=[]
    for path,sha in original['sha256'].items():
        blob=(ROOT/path).read_bytes()
        if path in original['documentation_prefix_bytes']:blob=blob[:original['documentation_prefix_bytes'][path]]
        if hashlib.sha256(blob).hexdigest()!=sha:mismatch.append(path)
    assert not mismatch,mismatch
    return {'result':'PASS','required_runs':len(expected),'completed_runs':len(metas),'track_A_runs':sum(m['specification']['track']=='A' for m in metas),'track_B_runs':sum(m['specification']['track']=='B' for m in metas),
        'failed_infrastructure_runs':sum(e['status']=='FAILED' for e in state['entries']),
        'fastslam_numerical_failure_runs':sum(bool(m['metrics']['fs_numerical_failure']) for m in metas),
        'ekf_numerical_failure_runs':sum(bool(m['metrics']['ekf_numerical_failure']) for m in metas),
        'saved_step_checks':step_count,'sensor_event_checks':event_count,'blind_step_map_freeze_checks':map_checks,
        'matched_gaussian_model_pairs':len(matched_gaussian),'clean_input_hashes':'PASS','matched_GT_controls_odometry':'PASS','raw_ray_geometry_reconstruction':'PASS',
        'protected_core_and_historical_integrity':'PASS','integrity_mismatches':mismatch,'preserved_original_file_count':len(original['sha256']),
        'visual_checks':visuals,'regressions':regressions,'framework':state['framework_validation'],
        'png_count':sum(p.endswith('.png') for p in artifacts),'gif_count':len(visuals),'roadmap_mapping':state['roadmap_mapping']}
