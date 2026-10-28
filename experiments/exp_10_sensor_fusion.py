"""Single resumable Stage11 entry point, independent Windows process workers."""
import os
for _k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[_k]='1'
import argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import cProfile
import io
import pstats
from pathlib import Path
import time
from simulator.fusion_observations import configurations,cache_truth
from experiments.stage_11_engine import evaluate,MODES
from experiments.stage_10_engine import DATA,load,dump,sha,SEEDS
from experiments.stage_11_validation import run

DOCS=['EXPERIMENT_LOG.md','MEETING_NOTES.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md']
SOURCES=['algorithms/sensor_fusion.py','simulator/fusion_observations.py','experiments/stage_11_engine.py']
def checkpoint(m):
    m['counts']={s:sum(e['status']==s for e in m['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']};dump(m['path'],m)
    dump(DATA/'stage_11_progress.json',dict(manifest=m['path'],status=m['status'],counts=m['counts'],next_exact_action='Resume .venv/Scripts/python.exe -B -m experiments.exp_10_sensor_fusion --suite',resume_command='.venv/Scripts/python.exe -B -m experiments.exp_10_sensor_fusion --suite'))
def create():
    tag=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f');files={};prefix={}
    for folder in ['simulator','algorithms','experiments','documentation','results/data','results/figures']:
        for p in Path(folder).rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            if any(s in p.name for s in ['stage_11','stage11','sensor_fusion','fusion_observations']):continue
            files[str(p)]=sha(p)
            if p.name in DOCS:prefix[str(p)]=p.stat().st_size
    for name in ['README.md','requirements.txt']:
        if Path(name).exists():files[name]=sha(name)
    integrity=DATA/f'stage_11_original_integrity_{tag}.json';dump(integrity,dict(sha256=files,documentation_prefix_bytes=prefix))
    t=time.perf_counter();cache=cache_truth(tag);entries=[]
    longnames=['nominal','gyro_bias_positive','accel_bias','intermittent_slip','severe_slip','combined']
    for c in configurations():
        for tr in ['curved']+(['long'] if c['name'] in longnames else []):
            for seed in SEEDS:entries.append(dict(run_id=f'stage11_{len(entries):04d}_{tag}',configuration=c,trajectory=tr,seed=seed,truth_path=cache[c['physical']+'_'+tr]['path'],status='PENDING'))
    roadmap=next(Path('documentation').glob('*.pdf'))
    return dict(id=tag,path=str(DATA/f'stage_11_manifest_{tag}.json'),status='NUMERICAL',entries=entries,truth_cache=cache,integrity=str(integrity),source_sha256={p:sha(p) for p in SOURCES},
      roadmap=dict(path=str(roadmap),sha256=sha(roadmap),pages=46,mapping='Sequential Stage11 page11; detailed9.1-9.4 pages31-32: landmark-only,landmark+encoder,landmark+IMU,full. Raw rays separately Track A; known-ID landmark SLAM Track B. User10.1-10.22 supplementary rate/sync/bias/slip/fault/long tests. Fixed-noise only;10.20 conditional not implemented.'),
      phase_wall_s=dict(truth_cache=time.perf_counter()-t),active_wall_s=0.,performance={})
def numerical(m):
    assert run()['result']=='PASS'
    for p,h in m['source_sha256'].items():assert sha(p)==h,p
    todo=[e for e in m['entries'] if e['status']!='COMPLETED']
    if not todo:return
    probe=dict(todo[0],probe=True)
    # Full real probe, excluded from scientific sample count.
    t=time.perf_counter();a=evaluate(probe);m['smoke']=dict(result='PASS',samples=a['sample_count']);seq=time.perf_counter()-t
    prof=cProfile.Profile();prof.enable();evaluate(probe);prof.disable();stream=io.StringIO();pstats.Stats(prof,stream=stream).sort_stats('cumulative').print_stats(12)
    m['performance'].update(profile=stream.getvalue(),single_probe_s=seq,workers=2,thread_limit=1,optimizations=['Cached immutable physical trajectories/exposures','All nine estimators share one sensor realization','Buffer per-mode CSVs and gzip histories','Parallel independent seed bundles with two processes','Plots and GIFs after numeric phase','Resume completed metadata without reruns'])
    with ProcessPoolExecutor(max_workers=2) as pool:
        t=time.perf_counter();probes=list(pool.map(evaluate,[probe,probe]));parallel=time.perf_counter()-t
        for aa,bb in zip(probes[0]['estimators'],probes[1]['estimators']):
            assert {k:v for k,v in aa['metrics'].items() if 'runtime' not in k}=={k:v for k,v in bb['metrics'].items() if 'runtime' not in k}
        m['performance'].update(two_cold_parallel_probe_s=parallel,scope='One sequential probe versus two parallel probes INCLUDING spawn. No full-suite speedup claim. Identical seeds give identical numerical metrics.')
        jobs={};t=time.perf_counter()
        for e in todo:e['status']='RUNNING';jobs[pool.submit(evaluate,e.copy())]=e
        checkpoint(m);last=time.perf_counter()
        for f in as_completed(jobs):
            e=jobs[f]
            try:e['artifact']=f.result();e['status']='COMPLETED'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc)
            if time.perf_counter()-last>5:checkpoint(m);last=time.perf_counter()
        m['phase_wall_s']['numerical_matrix']=time.perf_counter()-t
    assert all(e['status']=='COMPLETED' for e in m['entries']), 'Inspect failed manifest entries'
    m['status']='REPORTING';checkpoint(m)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--suite',action='store_true',required=True);ap.add_argument('--experiments-only',action='store_true');ap.add_argument('--report-only',action='store_true');args=ap.parse_args();t=time.perf_counter()
    m=load(load(DATA/'stage_11_progress.json')['manifest']) if (DATA/'stage_11_progress.json').exists() else create();checkpoint(m)
    if m['status']=='COMPLETED':print('Already complete',m['counts']);return
    if not args.report_only:numerical(m)
    m['active_wall_s']+=time.perf_counter()-t;checkpoint(m)
    if not args.experiments_only:
        from experiments.stage_11_reporting import finish
        t=time.perf_counter();finish(m);m['active_wall_s']+=time.perf_counter()-t;checkpoint(m)
    print(m['status'],m['counts'])
if __name__=='__main__':main()
