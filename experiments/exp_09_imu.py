"""Stage10 isolated physical IMU workflow; never reruns completed metadata."""
import os
for _key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[_key]='1'
import argparse
import cProfile
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import io
import pstats
from pathlib import Path
import time
from experiments.stage_10_engine import DATA,SEEDS,TRAJECTORIES,profiles,cache_trajectories,worker,load,dump,sha

DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
SOURCES=['simulator/physical_imu.py','experiments/stage_10_engine.py']
def checkpoint(m):
    m['counts']={s:sum(e['status']==s for e in m['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']}
    dump(m['path'],m);dump(DATA/'stage_10_progress.json',dict(manifest=m['path'],status=m['status'],counts=m['counts'],next_exact_action='Run .venv/Scripts/python.exe -B -m experiments.exp_09_imu --suite to resume incomplete phase',resume_command='.venv/Scripts/python.exe -B -m experiments.exp_09_imu --suite'))

def new_suite():
    tag=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f');snapshot={};prefix={}
    for folder in ['results/data','results/figures','simulator','algorithms','experiments','documentation']:
        for p in Path(folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                if p.name in DOCS:prefix[str(p)]=p.stat().st_size
                snapshot[str(p)]=sha(p)
    for name in ['README.md','requirements.txt']:
        if Path(name).exists():snapshot[name]=sha(name)
    integrity=DATA/f'stage_10_original_integrity_{tag}.json';dump(integrity,dict(sha256=snapshot,documentation_prefix_bytes=prefix))
    t=time.perf_counter();cache=cache_trajectories(tag)
    entries=[]
    for c in profiles():
        for trajectory in TRAJECTORIES:
            for seed in SEEDS if c['stochastic'] else [None]:
                i=len(entries);entries.append(dict(run_id=f'stage10_{i:04d}_{tag}',configuration=c,trajectory=trajectory,seed=seed,truth_path=cache[trajectory]['path'],status='PENDING'))
    roadmap=next(Path('documentation').glob('*.pdf'))
    return dict(id=tag,path=str(DATA/f'stage_10_manifest_{tag}.json'),status='NUMERICAL',entries=entries,truth_cache=cache,
        integrity=str(integrity),roadmap=dict(path=str(roadmap),sha256=sha(roadmap),pages=46,mapping='Sequential Stage10 normal/noise/bias/drift/dropout; detailed experiments8.1-8.5 page31. User9.1-9.16 adds supplementary sampling,failures,mounting,quantization,slip and profiling. Stage11 fusion not implemented.'),
        source_sha256={p:sha(p) for p in SOURCES},phase_wall_s=dict(truth_cache=time.perf_counter()-t),active_wall_s=0.,performance={})

def numerical(m):
    for p,s in m['source_sha256'].items():assert sha(p)==s,'Numerical source changed: '+p
    todo=[e for e in m['entries'] if e['status']!='COMPLETED']
    if not todo:return
    for e in m['entries']:
        if e['status']=='COMPLETED':
            a=load(e['artifact']);assert sha(a['csv'])==a['csv_sha256']
    probe=dict(todo[0],probe=True);probe['configuration']=next(c for c in profiles() if c['name']=='combined');probe['seed']=101
    t=time.perf_counter();smoke=worker(probe);m['smoke']=smoke
    assert smoke['sample_count']==500
    prof=cProfile.Profile();prof.enable();worker(probe);prof.disable();s=io.StringIO();pstats.Stats(prof,stream=s).sort_stats('cumulative').print_stats(12)
    m['performance']['profile']=s.getvalue()
    t=time.perf_counter();seq=[worker(dict(probe,seed=n)) for n in SEEDS[:4]];seqtime=time.perf_counter()-t
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(worker,[probe,probe]))
        t=time.perf_counter();par=list(pool.map(worker,[dict(probe,seed=n) for n in SEEDS[:4]]));partime=time.perf_counter()-t
        for a,b in zip(seq,par):assert {k:v for k,v in a.items() if 'runtime' not in k}=={k:v for k,v in b.items() if 'runtime' not in k}
        m['performance'].update(sequential_probe_s=seqtime,parallel_warm_probe_s=partime,probe_speedup=seqtime/partime,workers=2,scope='Four probe jobs only; not full sequential-suite speedup. Numerical equality checked excluding runtime.')
        t=time.perf_counter();jobs={}
        for e in todo:
            e['status']='RUNNING';jobs[pool.submit(worker,e.copy())]=e
        checkpoint(m);last=time.perf_counter()
        for f in as_completed(jobs):
            e=jobs[f]
            try:e['artifact']=f.result();e['status']='COMPLETED'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc)
            if time.perf_counter()-last>4:checkpoint(m);last=time.perf_counter()
        m['phase_wall_s']['numerical_matrix']=time.perf_counter()-t
    assert all(e['status']=='COMPLETED' for e in m['entries']), 'Failed jobs saved, inspect manifest'
    m['status']='REPORTING';checkpoint(m)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--suite',action='store_true',required=True);ap.add_argument('--experiments-only',action='store_true');ap.add_argument('--report-only',action='store_true');args=ap.parse_args()
    start=time.perf_counter()
    if (DATA/'stage_10_progress.json').exists():m=load(load(DATA/'stage_10_progress.json')['manifest'])
    else:m=new_suite()
    checkpoint(m)
    if m['status']=='COMPLETED':print('Already complete:',m['counts']);return
    if not args.report_only:numerical(m)
    m['active_wall_s']+=time.perf_counter()-start;checkpoint(m)
    if not args.experiments_only:
        from experiments.stage_10_reporting import finish
        t=time.perf_counter();finish(m);m['active_wall_s']+=time.perf_counter()-t;checkpoint(m)
    print(m['status'],m['counts'])

if __name__=='__main__':main()
