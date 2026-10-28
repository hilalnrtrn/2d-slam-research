"""Stage13 end-to-end environment/route generalization, resumable process suite."""
import os
for _k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[_k]='1'
import argparse
import cProfile
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import io
import pstats
import subprocess
import sys
from pathlib import Path
import time
from experiments.stage_10_engine import DATA,load,dump,sha,SEEDS
from experiments.stage_13_inputs import prepare
from experiments.stage_13_engine import run
from experiments.stage_13_validation import run as validate

SOURCES=['simulator/environment_catalog.py','simulator/trajectory_catalog.py','experiments/stage_13_inputs.py','experiments/stage_13_engine.py']
DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
def checkpoint(m):
    m['counts']={s:sum(e['status']==s for e in m['entries'])for s in ['PENDING','RUNNING','COMPLETED','FAILED']};dump(m['path'],m)
    dump(DATA/'stage_13_progress.json',dict(manifest=m['path'],status=m['status'],counts=m['counts'],preparation_progress=m.get('preparation_progress'),next_exact_action='Resume .venv/Scripts/python.exe -B -m experiments.exp_12_environment_trajectory --suite',resume_command='.venv/Scripts/python.exe -B -m experiments.exp_12_environment_trajectory --suite'))
def create():
    tag=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f');files={};prefix={}
    for folder in ['simulator','algorithms','experiments','documentation','results/data','results/figures']:
        for p in Path(folder).rglob('*'):
            if not p.is_file()or'__pycache__'in p.parts or any(s in p.name for s in ['stage_13','stage13','environment_catalog','trajectory_catalog','exp_12_environment_trajectory']):continue
            files[str(p)]=sha(p)
            if p.name in DOCS:prefix[str(p)]=p.stat().st_size
    for p in ['README.md','requirements.txt']:
        if Path(p).exists():files[p]=sha(p)
    ip=DATA/f'stage_13_original_integrity_{tag}.json';dump(ip,dict(sha256=files,documentation_prefix_bytes=prefix));roadmap=next(Path('documentation').glob('*.pdf'))
    training=DATA/'stage_12_threshold_training_20261024_200250_700636.json'
    return dict(id=tag,path=str(DATA/f'stage_13_manifest_{tag}.json'),status='PREPARING',entries=[],integrity=str(ip),source_sha256={p:sha(p)for p in SOURCES},threshold_training=str(training),threshold_training_sha256=sha(training),thresholds=load(training)['thresholds'],phase_wall_s={},performance={},active_invocations_wall_s=0.,
        roadmap=dict(path=str(roadmap),sha256=sha(roadmap),pages=46,mapping='SequentialStage13p13:open/corridor/many corners/symmetric/loop;short/long/square/loop/random. Detailedenvironment level11pp34–35 androute level12p35. User adds9environment types,12families plus roadmaprandom13th,landmark7profiles,fault transfer and frozen gating. No genuine loop-closure detector.'),design_path=str(DATA/f'stage_13_design_{tag}.json'))
def inputs(m):
    if m['status']!='PREPARING':return
    t=time.perf_counter()
    def progress(i,total):m['preparation_progress']=dict(cells_done=i,total=total);checkpoint(m)
    design=prepare(m['id'],progress);dump(m['design_path'],design);m['design_sha256']=sha(m['design_path']);m['design_cells']=len(design['pairings']);m['invalid_physical_pairings']=[dict(index=i,reason=c['invalid_reason'])for i,c in enumerate(design['pairings'])if not c['valid']]
    for i,case in enumerate(design['pairings']):
        if not case['valid']:continue
        for seed in SEEDS:m['entries'].append(dict(run_id=f'stage13_{len(m["entries"]):04d}_{m["id"]}',case_index=i,seed=seed,status='PENDING'))
    m['phase_wall_s']['physics_geometry_visibility_preparation']=time.perf_counter()-t;m['status']='NUMERICAL';checkpoint(m)
def task_for(e,design,m,probe=False):
    case=design['pairings'][e['case_index']];name='/'.join(case[k]for k in ['environment','trajectory','landmark_mode','condition'])
    return dict(e,case=case,scenario=dict(name=name,faults=case['faults']),trajectory=case['trajectory'],truth_path=case['physical']['path'],thresholds=m['thresholds'],probe=probe)
def numerical(m):
    assert validate()['result']=='PASS'
    for p,h in m['source_sha256'].items():assert sha(p)==h,p
    assert sha(m['threshold_training'])==m['threshold_training_sha256'];inputs(m);design=load(m['design_path']);assert sha(m['design_path'])==m['design_sha256']
    todo=[e for e in m['entries']if e['status']!='COMPLETED']
    if not todo:return
    for e in m['entries']:
        if e['status']=='COMPLETED':
            a=load(e['artifact']);assert sha(a['sensor_history'])==a['sensor_sha256']
    probe=task_for(todo[0],design,m,True);t=time.perf_counter();smoke=run(probe);seq=time.perf_counter()-t;assert smoke['numerical_status']=='PASS'
    prof=cProfile.Profile();prof.enable();run(probe);prof.disable();stream=io.StringIO();pstats.Stats(prof,stream=stream).sort_stats('cumulative').print_stats(12)
    m['performance'].update(single_probe_s=seq,profile=stream.getvalue(),workers=2,BLAS_threads=1,optimizations=['Cached feasible physical routes','Cached ideal wall occlusion/raw rays with bounded8-entry caches','ID/time keyed common noise across landmark densities','All4estimators share same realization','Buffered CSV/gzip output','Parallel independent seed tasks','Plots/GIFs after numerical runs','Completed hashes checked, no completed-run repeats'])
    with ProcessPoolExecutor(max_workers=2)as pool:
        t=time.perf_counter();probes=list(pool.map(run,[probe,probe]));m['performance']['two_cold_parallel_probes_s']=time.perf_counter()-t;m['performance']['benchmark_scope']='One sequential vs two parallel probes including spawn, not full-suite speedup.'
        for a,b in zip(probes[0]['strategies'],probes[1]['strategies']):assert {k:v for k,v in a['metrics'].items()if k!='runtime_s'}=={k:v for k,v in b['metrics'].items()if k!='runtime_s'}
        jobs={};t=time.perf_counter()
        for e in todo:e['status']='RUNNING';jobs[pool.submit(run,task_for(e,design,m))]=e
        checkpoint(m);last=time.perf_counter()
        for future in as_completed(jobs):
            e=jobs[future]
            try:e['artifact']=future.result();e['status']='COMPLETED'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc)
            if time.perf_counter()-last>6:checkpoint(m);last=time.perf_counter()
        m['phase_wall_s']['numerical_matrix']=time.perf_counter()-t
    assert all(e['status']=='COMPLETED'for e in m['entries']),'Inspect saved failed entries'
    m['status']='REPORTING';checkpoint(m)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--suite',action='store_true',required=True);ap.add_argument('--experiments-only',action='store_true');ap.add_argument('--report-only',action='store_true');args=ap.parse_args();start=time.perf_counter()
    m=load(load(DATA/'stage_13_progress.json')['manifest'])if(DATA/'stage_13_progress.json').exists()else create();checkpoint(m)
    if m['status']=='COMPLETED':
        if not m.get('final_scientific_review'):
            from experiments.stage_13_review import make_review
            make_review(m);checkpoint(m)
        print('Already complete',m['counts']);return
    if not args.report_only:numerical(m)
    m['active_invocations_wall_s']+=time.perf_counter()-start;checkpoint(m)
    if not args.report_only and not m.get('trajectory_fault_supplement_complete'):
        t=time.perf_counter();subprocess.run([sys.executable,'-B','-m','experiments.stage_13_supplement'],check=True);m=load(m['path']);m['active_invocations_wall_s']+=time.perf_counter()-t;checkpoint(m)
    if not args.experiments_only:
        from experiments.stage_13_reporting import finish
        t=time.perf_counter();finish(m);m['active_invocations_wall_s']+=time.perf_counter()-t
        from experiments.stage_13_review import make_review
        make_review(m);checkpoint(m)
    print(m['status'],m['counts'])
if __name__=='__main__':main()
