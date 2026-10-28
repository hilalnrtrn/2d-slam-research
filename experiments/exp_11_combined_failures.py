"""Stage12 end-to-end, resumable and Windows-safe process entry point."""
import os
for _name in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[_name]='1'
import argparse
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
from pathlib import Path
import cProfile
import io
import pstats
import time
import numpy as np
from simulator.combined_sensor_failures import scenarios
from experiments.stage_12_inputs import physics_cache
from experiments.stage_12_engine import run
from experiments.stage_10_engine import DATA,load,dump,sha,SEEDS
from experiments.stage_12_validation import run as validate

SOURCES=['simulator/combined_sensor_failures.py','algorithms/robust_sensor_fusion.py','experiments/stage_12_inputs.py','experiments/stage_12_engine.py']
DOCS=['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']
def checkpoint(m):
    m['counts']={s:sum(e['status']==s for e in m['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']};dump(m['path'],m)
    dump(DATA/'stage_12_progress.json',dict(manifest=m['path'],status=m['status'],counts=m['counts'],next_exact_action='Resume .venv/Scripts/python.exe -B -m experiments.exp_11_combined_failures --suite',resume_command='.venv/Scripts/python.exe -B -m experiments.exp_11_combined_failures --suite'))
def create():
    tag=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f');files={};prefix={}
    for folder in ['simulator','algorithms','experiments','documentation','results/data','results/figures']:
        for p in Path(folder).rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or any(s in p.name for s in ['stage_12','stage12','combined_failures','combined_sensor_failures','robust_sensor_fusion']):continue
            files[str(p)]=sha(p)
            if p.name in DOCS:prefix[str(p)]=p.stat().st_size
    for p in ['README.md','requirements.txt']:
        if Path(p).exists():files[p]=sha(p)
    integrity=DATA/f'stage_12_original_integrity_{tag}.json';dump(integrity,dict(sha256=files,documentation_prefix_bytes=prefix))
    t=time.perf_counter();cache=physics_cache(tag);entries=[]
    for case in scenarios():
        for seed in SEEDS:entries.append(dict(run_id=f'stage12_{len(entries):04d}_{tag}',scenario=case,trajectory=case['trajectory'],seed=seed,truth_path=cache[case['name']]['path'],status='PENDING'))
    roadmap=next(Path('documentation').glob('*.pdf'))
    return dict(id=tag,path=str(DATA/f'stage_12_manifest_{tag}.json'),status='TRAINING',entries=entries,physical_cache=cache,integrity=str(integrity),source_sha256={p:sha(p) for p in SOURCES},phase_wall_s=dict(physical_cache=time.perf_counter()-t),performance={},active_invocations_wall_s=0.,
        roadmap=dict(path=str(roadmap),sha256=sha(roadmap),pages=46,mapping='SequentialStage12pp12–13 normal/noisy landmark/encoder drift/IMU drift/single dropout/two faults; NORMAL→DEGRADATION→FAILURE→RECOVERY. Detailedcontrolled-sensor-level10pp32–33. User11.1–11.16 supplementary combinations,oracle,gating,calibrated thresholds,long and recovery criteria.'),thresholds=None)
def calibrate(m):
    if m['thresholds'] is not None:return
    t=time.perf_counter();training=[];tasks=[]
    clean=[c for c in scenarios() if c['name'] in ['clean','clean_long']]
    for case in clean:
        for seed in [201,202,203,204,205]:tasks.append(dict(run_id='training_excluded',scenario=case,seed=seed,truth_path=m['physical_cache'][case['name']]['path'],training=True))
    with ProcessPoolExecutor(max_workers=2) as pool:training=list(pool.map(run,tasks))
    floors={'gyro':10.8275661707,'encoder+nonholonomic':16.2662361962,'landmark':13.8155105580};thresholds={};samples={}
    for name,floor in floors.items():
        values=[v for a in training for s,v,d in a['nis'] if s==name];empirical=float(np.quantile(values,.995));thresholds[name]=max(floor,empirical);samples[name]=dict(n=len(values),empirical_995_quantile=empirical,Gaussian_999_chi_square_floor=floor,selected_threshold=thresholds[name])
    path=DATA/f'stage_12_threshold_training_{m["id"]}.json';dump(path,dict(training_seeds=[201,202,203,204,205],evaluation_seeds=SEEDS,training_cases=[c['name'] for c in clean],rule='max(empirical clean training NIS99.5%quantile,Gaussian chi-square99.9%floor), no evaluation GT/labels',thresholds=thresholds,calibration=samples,training_results=training))
    m.update(thresholds=thresholds,threshold_training=str(path),status='NUMERICAL');m['phase_wall_s']['training']=time.perf_counter()-t;checkpoint(m)
def numerical(m):
    assert validate()['result']=='PASS'
    for p,h in m['source_sha256'].items():assert sha(p)==h,p
    calibrate(m);todo=[e for e in m['entries'] if e['status']!='COMPLETED']
    if not todo:return
    for e in m['entries']:
        if e['status']=='COMPLETED':
            a=load(e['artifact']);assert sha(a['sensor_history'])==a['sensor_sha256']
    probe=dict(todo[0],thresholds=m['thresholds'],probe=True);t=time.perf_counter();smoke=run(probe);seq=time.perf_counter()-t;assert smoke['numerical_status']=='PASS'
    prof=cProfile.Profile();prof.enable();run(probe);prof.disable();stream=io.StringIO();pstats.Stats(prof,stream=stream).sort_stats('cumulative').print_stats(12)
    m['performance'].update(single_probe_s=seq,profile=stream.getvalue(),workers=2,BLAS_threads_per_process=1,optimizations=['Deduplicated matched physical histories','Single cached fault realization shared by all5strategies','Independent process workers with hashed deterministic channels','Buffered per-strategy CSV and gzip sensor/frame/gate outputs','Visualization after numerical phase','Completed artifacts validated and not rerun'])
    with ProcessPoolExecutor(max_workers=2) as pool:
        t=time.perf_counter();probes=list(pool.map(run,[probe,probe]));m['performance']['two_cold_parallel_probes_s']=time.perf_counter()-t;m['performance']['benchmark_scope']='One sequential probe vs two parallel jobs including spawn, not a full-suite speedup estimate.'
        for a,b in zip(probes[0]['strategies'],probes[1]['strategies']):assert {k:v for k,v in a['metrics'].items() if k!='runtime_s'}=={k:v for k,v in b['metrics'].items() if k!='runtime_s'}
        t=time.perf_counter();futures={}
        for e in todo:e['status']='RUNNING';futures[pool.submit(run,dict(e,thresholds=m['thresholds']))]=e
        checkpoint(m);last=time.perf_counter()
        for future in as_completed(futures):
            e=futures[future]
            try:e['artifact']=future.result();e['status']='COMPLETED'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc)
            if time.perf_counter()-last>4:checkpoint(m);last=time.perf_counter()
        m['phase_wall_s']['numerical_matrix']=time.perf_counter()-t
    assert all(e['status']=='COMPLETED' for e in m['entries']),'Inspect failed entries, preserved for retry'
    m['status']='REPORTING';checkpoint(m)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--suite',action='store_true',required=True);ap.add_argument('--experiments-only',action='store_true');ap.add_argument('--report-only',action='store_true');args=ap.parse_args();start=time.perf_counter()
    m=load(load(DATA/'stage_12_progress.json')['manifest']) if (DATA/'stage_12_progress.json').exists() else create();checkpoint(m)
    if m['status']=='COMPLETED':print('Already complete',m['counts']);return
    if not args.report_only:numerical(m)
    m['active_invocations_wall_s']+=time.perf_counter()-start;checkpoint(m)
    if not args.experiments_only:
        from experiments.stage_12_reporting import finish
        t=time.perf_counter();finish(m);m['active_invocations_wall_s']+=time.perf_counter()-t;checkpoint(m)
    print(m['status'],m['counts'])
if __name__=='__main__':main()
