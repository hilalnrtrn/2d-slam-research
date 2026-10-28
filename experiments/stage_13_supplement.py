"""Predeclare all-family calibration/slip sweep; no completed-run repeats.

Reuse the offline preparation kernel with an explicit24-cell input provider.
FunctionType gives a fresh globals mapping, never mutates protected modules.
All estimator parameters remain frozen. Collision-invalid prototypes are
reported as physical exclusions, not algorithm failures.
"""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from types import FunctionType
import time
from experiments.stage_10_engine import DATA,load,dump,sha,SEEDS
from experiments.stage_13_inputs import prepare
from simulator.trajectory_catalog import FAMILIES
from experiments.stage_13_engine import run
from experiments.exp_12_environment_trajectory import checkpoint,task_for

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--plan-only',action='store_true');args=ap.parse_args();m=load(load(DATA/'stage_13_progress.json')['manifest']);tag=m['id']
    cases=[dict(environment='open_sparse',trajectory=family,landmark_mode='moderate',condition=condition)for family in FAMILIES if family!='straight'for condition in ['encoder_calibration','symmetric_slip']]
    pp=DATA/f'stage_13_fault_trajectory_plan_{tag}.json'
    if not pp.exists():dump(pp,dict(cells=cases,purpose='Required trajectory amplification question; full13family calibration/slip sweep including existing straight cells, not selected by estimator performance.',frozen_estimator_source_sha256=m['source_sha256'],threshold_training=m['threshold_training']))
    if args.plan_only:print('Predeclared',len(cases),'supplemental cells:',pp);return
    if m.get('trajectory_fault_supplement_complete'):print('Already complete');return
    assert all(e['status']=='COMPLETED'for e in m['entries'])
    if m.get('supplementary_protocol')and m['design_cells']>216:
        m['trajectory_fault_supplement_complete']=True;m['status']='REPORTING';checkpoint(m);print('Resumed supplemental tasks already completed');return
    t=time.perf_counter();old=load(m['design_path']);factory=FunctionType(prepare.__code__,dict(prepare.__globals__,cells=lambda:cases),'prepare_explicit_supplement',prepare.__defaults__);extra=factory(tag)
    ep=DATA/f'stage_13_fault_trajectory_design_{tag}.json';dump(ep,extra)
    merged=dict(old,pairings=old['pairings']+extra['pairings'],supplementary_design=str(ep),supplementary_protocol=str(pp));np=DATA/f'stage_13_complete_design_{tag}.json';dump(np,merged)
    m['prior_design_version']=dict(path=m['design_path'],sha256=m['design_sha256']);m.update(design_path=str(np),design_sha256=sha(np),design_cells=len(merged['pairings']),supplementary_protocol=str(pp),supplementary_protocol_sha256=sha(pp))
    additions=[]
    for i,case in enumerate(extra['pairings']):
        index=len(old['pairings'])+i
        if not case['valid']:continue
        for seed in SEEDS:
            e=dict(run_id=f'stage13_{len(m["entries"]):04d}_{tag}',case_index=index,seed=seed,status='PENDING');m['entries'].append(e);additions.append(e)
    m['invalid_physical_pairings']=[dict(index=i,environment=c['environment'],trajectory=c['trajectory'],condition=c['condition'],reason=c['invalid_reason'])for i,c in enumerate(merged['pairings'])if not c['valid']]
    m['phase_wall_s']['trajectory_fault_supplement_preparation']=time.perf_counter()-t;m['status']='NUMERICAL_SUPPLEMENT';checkpoint(m);t=time.perf_counter()
    with ProcessPoolExecutor(max_workers=2)as pool:
        jobs={}
        for e in additions:e['status']='RUNNING';jobs[pool.submit(run,task_for(e,merged,m))]=e
        checkpoint(m)
        for future in as_completed(jobs):
            e=jobs[future]
            try:e['artifact']=future.result();e['status']='COMPLETED'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc)
            checkpoint(m)
    assert all(e['status']=='COMPLETED'for e in m['entries'])
    m['phase_wall_s']['trajectory_fault_supplement_numeric']=time.perf_counter()-t;m['trajectory_fault_supplement_complete']=True;m['status']='REPORTING';checkpoint(m)
    print('Supplement complete',len(additions),'runs;invalid physical pairings:',m['invalid_physical_pairings'])
if __name__=='__main__':main()
