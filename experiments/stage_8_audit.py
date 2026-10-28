"""Saved data, mount geometry, native interfaces and preservation acceptance."""
import csv
import hashlib
import json
import math
import os
import subprocess
import sys
import numpy as np
from PIL import Image,ImageChops
from simulator.multi_lidar import LidarUnit,scan_unit,landmark_packet,aggregate_packets,fov_union_deg,coverage_metrics
from simulator.robot import Pose
from simulator.environment import Environment
from experiments.stage_6_engine import ROOT,MARKS,SEEDS,read,digest
from experiments.stage_7_engine import read_gzip,recovery_metrics
from experiments.stage_8_engine import configurations


def records(meta):
    with (ROOT/meta['csv']).open(encoding='utf-8') as f:
        return [{k:json.loads(v) if k=='sensor_counts' else None if v=='' else float(v) for k,v in row.items()} for row in csv.DictReader(f)]


def validate_saved(state,metas,artifacts):
    expected={(track,c['name'],seed) for track in ['A','B'] for c in configurations() for seed in SEEDS}
    assert {(m['specification']['track'],m['specification']['name'],m['specification']['seed']) for m in metas}==expected and len(metas)==310
    assert all(e['status']=='COMPLETED' for e in state['entries'])
    inputs={int(seed):read_gzip(ROOT/x['path']) for seed,x in state['inputs'].items()}
    for seed,value in inputs.items():assert digest(value)==state['inputs'][str(seed)]['sha256']
    step_count=0;checked_rays=0;checked_native=0;healthy={};budget={};temporary={}
    for m in metas:
        spec=m['specification'];track=spec['track'];seed=spec['seed'];inp=inputs[seed];rr=records(m);metric=m['metrics'];history=read_gzip(ROOT/m['history'])
        units=[LidarUnit.deserialize(v) for v in spec['units']];lookup={u.sensor_id:u for u in units};world=Environment(walls=inp['world']['walls'])
        assert spec['input_sha256']==digest(inp) and len(rr)==len(inp['samples'])==232
        assert metric['valid_returns']==sum(r['valid_returns'] for r in rr) and metric['fused_measurement_count']==sum(r['fused_measurements'] for r in rr)
        for row,s in zip(rr,inp['samples']):
            assert (row['gt_x'],row['gt_y'],row['gt_theta'])==(s['gt']['x'],s['gt']['y'],s['gt']['theta']) and (row['odo_x'],row['odo_y'])==(s['odometry']['x'],s['odometry']['y'])
            active=[u for u in units if u.active(row['time_s']) and u.sensor_id not in spec['excluded_sensor_ids']]
            assert abs(row['active_union_fov_deg']-fov_union_deg(active))<1e-10
            for u in units:
                count=row['sensor_counts'][u.sensor_id];assert bool(count['active'])==u.active(row['time_s'])
                if not count['active'] or count['excluded']:assert count['used']==0
            if track=='B' and row['pre_neff'] is not None:
                assert abs(math.hypot(row['fastslam_x']-row['gt_x'],row['fastslam_y']-row['gt_y'])-row['fastslam_error_m'])<1e-12
                assert bool(row['resampled'])==(row['pre_neff']<25)
                assert abs(row['post_neff']-(50 if row['resampled'] else row['pre_neff']))<1e-8
        if track=='A':assert all(metric[k] is None for k in ['localization_rmse_m','heading_rmse_rad','mean_ess','map_coverage'])
        elif not metric['fs_numerical_failure']:
            assert abs(np.sqrt(np.mean([r['fastslam_error_m']**2 for r in rr]))-metric['localization_rmse_m'])<1e-12
            assert abs(sum(metric[k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s'])-metric['total_computation_runtime_s'])<1e-12
        for frame in history['frames']:
            k=frame['step'];robot=Pose(**inp['samples'][k]['gt']);t=rr[k]['time_s']
            for packet in frame['packets']:
                u=lookup[packet['sensor_id']];actual=u.pose(robot);assert np.allclose(list(packet['sensor_pose_world'].values()),[actual.x,actual.y,actual.theta],rtol=0,atol=1e-12)
                if track=='A':
                    assert packet['sensor_origin_robot']==[u.offset_x_m,u.offset_y_m] and len(packet['rays'])==u.beam_count
                    for e in packet['rays']:
                        if e['status']=='VALID':
                            local=[e['range_m']*math.cos(e['reported_angle_sensor_rad']),e['range_m']*math.sin(e['reported_angle_sensor_rad'])]
                            assert np.allclose(local,e['endpoint_sensor']) and np.allclose(u.point_robot(*local),e['endpoint_robot'])
                            expected_point=[actual.x+e['range_m']*math.cos(actual.theta+e['reported_angle_sensor_rad']),actual.y+e['range_m']*math.sin(actual.theta+e['reported_angle_sensor_rad'])]
                            assert np.allclose(expected_point,e['endpoint_world'],rtol=0,atol=1e-10)
                        checked_rays+=1
                    if k in {0,79,159,231}:
                        replay=scan_unit(u,robot,world,t,seed,k);assert replay['rays']==packet['rays']
                else:
                    if k in {0,79,159,231}:assert landmark_packet(u,robot,world,MARKS,t,seed,k,spec['assumption_mode'])==packet
                    checked_native+=len(packet['observations'])
            fused,duplicates=aggregate_packets(frame['packets'],track,spec['excluded_sensor_ids']);assert len(fused)==rr[k]['fused_measurements'] and duplicates==0
            if track=='A' and k in {0,79,159,231}:
                cov=coverage_metrics(fused,world.walls);assert abs(cov['wall_bin_fraction']-rr[k]['wall_bin_fraction'])<1e-12
            if track=='B' and 'particles' in frame:
                w=np.array([p['weight'] for p in frame['particles']]);assert np.isfinite(w).all() and np.all(w>=0) and abs(w.sum()-1)<1e-10
                assert abs(1/sum(w*w)-rr[k]['pre_neff'])<1e-8
        if track=='B':
            for lm in m['final_map'].values():
                P=np.array(lm['covariance']);assert np.allclose(P,P.T) and np.linalg.eigvalsh(P).min()>-1e-10
            native=history['native_packets_all_steps'];assert len(native)==232
            for packetrow,row in zip(native,rr):
                fused,_=aggregate_packets(packetrow['packets'],'B',spec['excluded_sensor_ids']);assert len(fused)==row['fused_measurements']
            # Native data of unaffected left/right units must match healthy reference.
            if spec['name']=='triple_front_left_right' or spec['name'].startswith('fault_') and spec['name']!='fault_distributed_disabled':
                signature=digest([[p for p in x['packets'] if p['sensor_id'] in ['left','right']] for x in native])
                assert seed not in healthy or healthy[seed]==signature
                healthy[seed]=signature
            if spec['name']=='fault_temporary':
                from simulator.sensor_degradation import Degradation
                for key,value in recovery_metrics(rr,Degradation(failure_start_s=8.,failure_end_s=16.)).items():assert metric[key]==value
                during=[x for x in rr if 8<=x['time_s']<16]
                assert all(not x['sensor_counts']['front']['active'] and x['sensor_counts']['left']['active'] and x['sensor_counts']['right']['active'] for x in during)
                temporary[seed]='PASS'
        if spec['family']=='budget':
            assert spec['nominal_beam_budget']==120 and abs(spec['nominal_union_fov_deg']-360)<1e-10
            budget[(track,spec['name'],seed)]='PASS'
        step_count+=len(rr)
    assert len(budget)==30 and len(temporary)==5
    visual=[]
    for path in artifacts:
        p=ROOT/path;assert p.stat().st_size>0
        if p.suffix=='.png':
            with Image.open(p) as im:im.verify()
        if p.suffix=='.gif':
            with Image.open(p) as im:
                n=im.n_frames;first=im.convert('RGB')
                for i in range(n):im.seek(i);im.load()
                assert n>1 and ImageChops.difference(first,im.convert('RGB')).getbbox() is not None
                visual.append({'path':path,'frames':n,'all_frames_decodable':True,'different_first_last':True})
    assert len(visual)>=6
    env=os.environ.copy();env['MPLBACKEND']='Agg';regressions=[]
    commands=[['-m','experiments.stage_8_validation'],['-m','experiments.stage_7_validation'],['-m','experiments.stage_4_validation']]+[['-m','experiments.exp_00_simulator_validation','--experiment',x] for x in ['0.1','0.2','0.3']]
    for args in commands:
        out=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env=env,capture_output=True,text=True,check=True)
        regressions.append({'arguments':args,'exit_code':out.returncode,'stdout':out.stdout,'stderr':out.stderr})
    original=read(ROOT/state['integrity'])
    for path,sha in original['sha256'].items():
        data=(ROOT/path).read_bytes()
        if path in original['documentation_prefix_bytes']:data=data[:original['documentation_prefix_bytes'][path]]
        assert hashlib.sha256(data).hexdigest()==sha,path
    return {'result':'PASS','required_runs':310,'completed_runs':len(metas),'track_A_runs':155,'track_B_runs':155,'saved_step_checks':step_count,'stored_ray_geometry_checks':checked_rays,'stored_native_observation_checks':checked_native,
        'matched120beam_cases':len(budget),'healthy_sibling_streams':'PASS','temporary_failure_sensors_independent':'PASS','source_key_deduplication':'PASS via analytical tests and zero duplicated source records',
        'protected_original_files':len(original['sha256']),'protected_sources_and_historical_integrity':'PASS','validation':state['validation'],'regressions':regressions,
        'visual_checks':visual,'png_count':sum(p.endswith('.png') for p in artifacts),'gif_count':len(visual),
        'fs_numerical_failures':sum(bool(m['metrics']['fs_numerical_failure']) for m in metas),'ekf_numerical_failures':sum(bool(m['metrics']['ekf_numerical_failure']) for m in metas)}
