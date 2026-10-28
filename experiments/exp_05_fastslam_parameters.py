"""Resumable Stage 6 and corrected Stage 5 workflow.

Execute: .venv/Scripts/python.exe -B -m experiments.exp_05_fastslam_parameters
Resume: same command. No historical experiment module or result is overwritten.
"""
import argparse
import hashlib
import json
import time
from datetime import datetime
from pathlib import Path
from experiments.stage_6_engine import (ROOT,DATA,COUNTS,MOTION,NOISE,SEEDS,
    make_inputs,evaluate,read,dump,relative,digest)
from experiments.stage_6_validation import core_checks

POINTER=DATA/'stage_6_progress.json'


def specification(kind,experiment,seed,n,motion,sigma,threshold=.5,laps=1):
    return {'kind':kind,'experiment_id':experiment,'seed':seed,'particle_count':n,
            'motion_level':next((k for k,v in MOTION.items() if v==motion),'HISTORICAL'),
            'motion_relative_std':motion,'proposal_motion_std':.02 if kind=='corrected_stage5' else motion,
            'observation_std_m':sigma,'bearing_std_rad':.03,'threshold':threshold,'laps':laps,
            'internal_particle_seed':seed+100,'motion_std_units':'dimensionless relative ds and dtheta, with 0.01 rad angular increment floor',
            'pose_estimate_phase':'after_resampling' if kind=='corrected_stage5' else 'before_resampling'}


def new_manifest():
    tag=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    roadmap=next((ROOT/'documentation').glob('*.pdf'))
    state={'id':tag,'status':'RUNNING','created_at':datetime.now().isoformat(),
           'roadmap':relative(roadmap),'roadmap_sha256':hashlib.sha256(roadmap.read_bytes()).hexdigest(),
           'roadmap_pages':46,'roadmap_scope':'Sequential Stage 6 pp.8-9; detailed parameter experiments 4.1-4.3 pp.25-26; user task aliases these as 5.1-5.6. Condensed p.45 uses different numbering.',
           'roadmap_units':'PDF lists sigma values without explicit units; chosen range std in metres, landmark bearing std fixed 0.03 rad. Raw wall-ray LiDAR tested separately at the same metre levels.',
           'seed_requirement':'PDF does not specify repeats; user requires >=5; seeds101-105 used.',
           'original_integrity':relative(sorted(DATA.glob('stage_6_original_integrity_*.json'))[-1]),
           'algorithm_sha256':hashlib.sha256((ROOT/'algorithms/fastslam.py').read_bytes()).hexdigest(),
           'entries':[],'artifacts':[],'input_cache':{},'smoke':None}
    def add(spec):
        idx=len(state['entries']);key=f"{spec['kind']}_{idx:03d}"
        state['entries'].append({'key':key,'status':'PENDING','specification':spec,'attempts':[]})
    for c in 'ABCDEFGH':
        add(specification('corrected_stage5','4.0'+c,ord(c)-64,10 if c=='A' else 50,.08,.08,laps=3 if c=='G' else 1))
    for seed in SEEDS:add(specification('corrected_stage5','4.0H_multiseed',seed,50,.08,.08))
    for label,t in [('disabled',0.),('low',.2),('high',.8)]:
        add(specification('corrected_stage5','4.0E_'+label,5,50,.08,.08,threshold=t))
    for n in [10,50,100]:add(specification('corrected_stage5','functional',21,n,.08,.08))
    pairs={(m,.05) for m in MOTION.values()}|{(.08,s) for s in NOISE}
    for motion,sigma in sorted(pairs):
        for n in COUNTS:
            for seed in SEEDS:
                spec=specification('stage6','5.4' if sigma==.05 else '5.5',seed,n,motion,sigma)
                ids=['5.6']
                if sigma==.05:ids+=['5.4'];ids+=['5.2'] if n==50 else []
                if motion==.08:ids+=['5.5'];ids+=['5.3'] if n==50 else []
                if motion==.08 and sigma==.05:ids+=['5.1']
                spec['experiment_ids']=ids
                spec['experiment_id']='+'.join(ids)
                add(spec)
    assert sum(e['specification']['kind']=='stage6' for e in state['entries'])==210
    return state


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--retry-failed',action='store_true');parser.add_argument('--report-only',action='store_true');a=parser.parse_args()
    if POINTER.exists():
        pointer=read(POINTER);path=ROOT/pointer['manifest'];state=read(path)
    else:
        state=new_manifest();path=DATA/f"stage_6_manifest_{state['id']}.json"
    def persist(next_action='Continue manifest entries, then generate artifacts and validate'):
        counts={s:sum(e['status']==s for e in state['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']}
        state['counts']=counts
        dump(path,state)
        dump(POINTER,{'manifest':relative(path),'status':state['status'],'counts':counts,'next_exact_action':next_action,'resume_command':'.venv/Scripts/python.exe -B -m experiments.exp_05_fastslam_parameters'})
    persist()
    assert hashlib.sha256((ROOT/'algorithms/fastslam.py').read_bytes()).hexdigest()==state['algorithm_sha256'],'Core changed during suite; create a new versioned suite rather than mixing results'
    if state.get('status')=='COMPLETED':
        print('Suite already completed:',state.get('report'));return
    state['core_validation']=core_checks();persist()
    if not state['smoke']:
        inputs=make_inputs(777,.08,.05,steps=8)
        results=[]
        for n in [10,500]:
            spec=specification('smoke','SMOKE',777,n,.08,.05);spec['input_path']='embedded_in_smoke_manifest'
            rid=f"stage6_smoke_n{n}_{state['id']}";results.append(evaluate(spec,inputs,rid,True))
        state['smoke']={'result':'PASS','outputs':results};persist()
        print('Analytical checks and 10/500 particle smoke tests: PASS',flush=True)
    if not a.report_only:
        last_notice=time.monotonic()
        for entry in state['entries']:
            if entry['status']=='COMPLETED':
                meta=read(ROOT/entry['artifact']);assert meta['validation_status']=='PASS';continue
            if entry['status']=='FAILED' and not a.retry_failed:continue
            spec=entry['specification'];historical=spec['kind']=='corrected_stage5'
            input_key=f"{'historical' if historical else 'stage6'}_s{spec['seed']}_m{spec['motion_relative_std']}_o{spec['observation_std_m']}_l{spec['laps']}"
            if input_key not in state['input_cache']:
                inputpath=DATA/f"stage6_inputs_{input_key}_{state['id']}.json"
                inputs=make_inputs(spec['seed'],spec['motion_relative_std'],spec['observation_std_m'],spec['laps'],historical)
                dump(inputpath,inputs,True);state['input_cache'][input_key]={'path':relative(inputpath),'sha256':digest(inputs)};persist()
            cache=state['input_cache'][input_key];spec['input_path']=cache['path'];spec['input_sha256']=cache['sha256']
            inputs=read(ROOT/spec['input_path']);assert digest(inputs)==spec['input_sha256']
            stamp=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            run_id=f"{'stage5_corrected' if historical else 'stage6'}_{entry['key']}_{stamp}"
            entry['status']='RUNNING';entry['run_id']=run_id;entry['attempts'].append({'run_id':run_id,'started_at':datetime.now().isoformat()});persist()
            try:
                representative=(spec['seed']==101 and ((spec['motion_relative_std']==.08 and spec['observation_std_m']==.05 and spec['particle_count'] in [10,50,100,500]) or (spec['particle_count']==50 and ((spec['motion_relative_std']==.15 and spec['observation_std_m']==.05) or (spec['motion_relative_std']==.08 and spec['observation_std_m']==.2)))))
                artifact=evaluate(spec,inputs,run_id,representative)
                entry['artifact']=artifact;entry['status']='COMPLETED';entry['attempts'][-1]['result']='PASS'
            except Exception as exc:
                entry['status']='FAILED';entry['error']=repr(exc);entry['attempts'][-1]['result']='FAILED';persist()
                print('FAILED',entry['key'],repr(exc),flush=True)
                if historical:raise
            persist()
            if time.monotonic()-last_notice>15 or historical:
                print(json.dumps({'counts':state['counts'],'last':entry['key'],'n':spec['particle_count'],'motion':spec['motion_level'],'sigma_m':spec['observation_std_m']}),flush=True);last_notice=time.monotonic()
    if any(e['status']!='COMPLETED' for e in state['entries']):
        state['status']='INCOMPLETE';persist('Run the resume command; add --retry-failed if FAILED entries exist');raise RuntimeError('Required manifest entries remain incomplete')
    state['status']='REPORTING';persist('Generate all figures/GIFs, scientific summaries and final acceptance audit')
    from experiments.stage_6_visualization import complete_reports
    complete_reports(state,path)
    state['status']='COMPLETED';persist('Stage 6 accepted for declared roadmap parameter scope; next sequential roadmap stage is Stage 7 sensor degradation')
    old=read(DATA/'stage_5_progress.json')
    old.update(current_milestone='Corrected Stage 5 baseline validated; pre-correction artifacts retained',corrected_stage5_report=state['corrected_stage5_report'],stage6_report=state['report'],next_exact_action='Stage 6 parameter sweep completed; review measured limitations before Stage 7')
    dump(DATA/'stage_5_progress.json',old)
    print(json.dumps({'status':state['status'],'counts':state['counts'],'report':state['report'],'audit':state['audit']},indent=2),flush=True)


if __name__=='__main__':main()
