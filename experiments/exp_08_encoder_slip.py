"""Stage9 physical encoder suite; spawn-safe Windows workers and resumable IO."""
import os
# Bound numerical-library threads before NumPy loads, including spawned workers.
for _key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[_key]='1'
import argparse
import cProfile
import hashlib
import pstats
import time
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from experiments.stage_9_engine import (ROOT,DATA,SEEDS,TRAJECTORIES,configurations,physical_key,
    build_physical,observations_for,simulate_slam,write_csv,write_gzip,read_gzip,slam_worker,
    benchmark_job,warm_worker,dump,relative,digest)
from experiments.stage_6_engine import read
from experiments.stage_9_validation import validate_physical

PROGRESS=DATA/'stage_9_progress.json'


def new_manifest():
    tag=datetime.now().strftime('%Y%m%d_%H%M%S_%f');prior=read(DATA/'stage_8_manifest_20261024_210026_321136.json')
    assert hashlib.sha256((ROOT/prior['roadmap']).read_bytes()).hexdigest()==prior['roadmap_sha256']
    original=[]
    for folder in ['results','documentation','simulator','algorithms','experiments']:
        original.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'stage_9' not in p.name and p.name not in ['physical_encoder.py','exp_08_encoder_slip.py'])
    original.extend(ROOT/p for p in ['README.md','requirements.txt','main.py'])
    ip=DATA/f'stage_9_original_integrity_{tag}.json';dump(ip,{'sha256':{relative(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in original},
        'documentation_prefix_bytes':{relative(p):p.stat().st_size for p in (ROOT/'documentation').glob('*.md')}},True)
    cp=DATA/f'stage_9_encoder_configuration_manifest_{tag}.json';dump(cp,{'configurations':configurations(),
        'hardware':'Selected simulation values, not a measured device:50mm physical radii,300mm true/controller track, PPR12/90/1024 and quadrature4=>48/360/4096 counts per rev; calibration±5%.',
        'slip_sign':'Positive rho means signed ground wheel travel=r*actual_shaft_rotation*(1-rho); shafts and encoder pulses do not measure traction loss.',
        'count_noise':'Independent rounded Gaussian count errors per increment accumulate as missed/extra edges; requested continuous sigma and actual discrete RMS both recorded.',
        'world':'Shared empty wall boundary[-35,-35]..[40,40] for actual LiDAR visualization, max range60m. Landmark model unchanged robot-center max10m/FOV270deg,range sigma0.05m/bearing sigma0.03rad.'},True)
    sourcepaths=['simulator/physical_encoder.py','experiments/stage_9_engine.py','algorithms/fastslam.py','algorithms/baseline.py','simulator/encoder.py']
    state={'id':tag,'status':'RUNNING','started_utc':datetime.utcnow().isoformat(),'started_monotonic_s':time.perf_counter(),'active_suite_wall_s':0.,
        'roadmap':prior['roadmap'],'roadmap_sha256':prior['roadmap_sha256'],'roadmap_pages':46,'roadmap_mapping':{'p10_11_sequential_Stage9':'Encoder/noise/slip/left and right wheel bias','p29_30_detailed7.1_7.5':'User8.1 clean,8.14 noise,8.6_8.11 slip,8.4 left/right scale bias','p46':'append-only research records','supplementary_user_scope':['physical quantization','track calibration','six trajectories and slow motion','long112s','multiseed SLAM','profiled process execution']},
        'integrity':relative(ip),'configuration_manifest':relative(cp),'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sourcepaths},
        'design':{'profiles':24,'physical_design_cells':168,'A_physical_runs':280,'B_SLAM_runs':735,'B_design_cells':147,
            'physical_replication':'One A run for each deterministic physical cell; five only for pulse/motor/random-slip stochastic cells. B always five genuine observation/particle seeds with deterministic mechanical input reused, not called independent encoder realizations.',
            'trajectories':'A:all seven incl slow. B:all six required trajectories for all24 profiles, plus slow for clean/low/medium resolution.',
            'SLAM':'Protected standard robot-center EKF/FastSLAM consume only decoded integer-count ds,dtheta. No encoder input noise or slip added twice. N50, relative proposal std0.08,ESS0.5,EKF fixedQ std0.004.',
            'observations':'Same known-ID sensor model0.05m/0.03rad,FOV270deg,range10m; same noise table keyed time/ID/seed. GT/observations shared exactly for quantization/calibration/encoder-noise cells; slip/motor changes GT physically, so only commands and standardized noise draws are matched.',
            'abstract_reference':'A noiseless command-integrated reference. B uses unchanged abstract IncrementalMotionSensor with0.08/0.08 relative noise on commanded increments; not a ground-contact/slip detector and not a claim of reproducing historical GT-input Stage3 runs.'},
        'entries':[],'physical_cache':{},'observation_cache':{},'performance':None,'smoke':None,'artifacts':[]}
    for config in configurations():
        for trajectory in TRAJECTORIES:
            for seed in SEEDS if config['physical_stochastic'] else [None]:
                key=physical_key(config,trajectory,seed or 0)
                state['entries'].append({'entry_key':f"A_{len(state['entries']):04d}",'track':'A','status':'PENDING','physical_key':key,'configuration':config,'trajectory':trajectory,'seed':seed,'attempts':[]})
    for config in configurations():
        for trajectory in TRAJECTORIES:
            if trajectory=='slow' and config['name'] not in ['clean_high','resolution_low','resolution_medium']:continue
            for seed in SEEDS:
                state['entries'].append({'entry_key':f"B_{len(state['entries']):04d}",'track':'B','status':'PENDING','physical_key':physical_key(config,trajectory,seed),'configuration':config,'trajectory':trajectory,'seed':seed,'attempts':[]})
    assert len(state['entries'])==1015
    return state


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--suite',action='store_true');parser.add_argument('--experiments-only',action='store_true');parser.add_argument('--report-only',action='store_true');parser.add_argument('--retry-failed',action='store_true');args=parser.parse_args();active_start=time.perf_counter()
    if PROGRESS.exists():mp=ROOT/read(PROGRESS)['manifest'];state=read(mp)
    else:state=new_manifest();mp=DATA/f"stage_9_manifest_{state['id']}.json"
    def persist(next_action='Resume physical/SLAM runs, then scientific outputs and final gate'):
        state['counts']={s:sum(e['status']==s for e in state['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']};dump(mp,state)
        dump(PROGRESS,{'manifest':relative(mp),'status':state['status'],'counts':state['counts'],'resume_command':'.venv/Scripts/python.exe -B -m experiments.exp_08_encoder_slip --suite','next_exact_action':next_action})
    persist()
    for p,h in state['source_sha256'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    if state['status']=='COMPLETED':print('Already completed:',state['report']);return
    state['physical_validation']=validate_physical()
    # Completed immutable per-run metadata is authoritative for crash recovery.
    recovered={}
    for p in DATA.glob('stage9_*.json'):
        m=read(p)
        if m.get('suite_id')==state['id'] and m.get('validation_status')=='PASS':recovered[m['entry_key']]=relative(p)
    for e in state['entries']:
        if e['entry_key'] in recovered:
            e['artifact']=recovered[e['entry_key']];e['status']='COMPLETED'
    persist()
    pool=None
    if state['performance'] is None:
        profiler=cProfile.Profile();profiler.enable();benchmark_job(777);profiler.disable()
        st=pstats.Stats(profiler);top=sorted(st.stats.items(),key=lambda item:item[1][3],reverse=True)[:15]
        profile=[{'function':f'{k[0]}:{k[1]}:{k[2]}','calls':v[1],'self_s':v[2],'cumulative_s':v[3]} for k,v in top]
        probe_seeds=[771,772,773,774]
        start=time.perf_counter();sequential=[benchmark_job(s) for s in probe_seeds];seq_time=time.perf_counter()-start
        parallel=None;warm_wall=None;worker_pids=[]
        if (os.cpu_count() or 1)>=2:
            pool=ProcessPoolExecutor(max_workers=2);start=time.perf_counter();worker_pids=list(set(pool.map(warm_worker,range(8))));warm_wall=time.perf_counter()-start
            start=time.perf_counter();concurrent=list(pool.map(benchmark_job,probe_seeds));parallel=time.perf_counter()-start
            assert sequential==concurrent,'Results depend on worker scheduling'
        workers=2 if parallel is not None and parallel<seq_time*.95 else 1
        if workers==1 and pool is not None:pool.shutdown();pool=None
        state['performance']={'profile_top':profile,'probe_type':'Four116-step jobs; benchmark/profiler outputs NOT scientific replicates','sequential_probe_wall_s':seq_time,'parallel_probe_wall_s':parallel,'worker_warmup_wall_s':warm_wall,'worker_pids':worker_pids,'selected_workers':workers,'probe_speedup':seq_time/parallel if parallel else None,
            'thread_limits':{k:os.environ[k] for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']},'optimizations':['Reuse each mechanical realization','Cache observations by truth hash+seed','Pass only file paths to spawn workers','Bound worker caches to8 input/observation bundles','Buffered CSV/GZIP writes','Only32 sampled particle/map diagnostics per run; core already validates update covariances','Plot/GIF after numerical runs','Resume immutable completed metadata'],'phase_wall_s':{}}
        persist();print('Bottleneck profile/worker benchmark:',{'seq_s':seq_time,'parallel_s':parallel,'selected_workers':workers},flush=True)
    if not state['smoke']:
        b=build_physical(configurations()[0],'curved',0,limit=12);o=observations_for(b,101);_,metrics,_,_,failure=simulate_slam(b,o,101)
        assert not any(failure.values());state['smoke']={'result':'PASS','steps':12,'fastslam_rmse_m':metrics['fastslam_rmse_m']};persist();print('Physical analytical and encoder-driven SLAM smoke: PASS',flush=True)
    if not args.report_only:
        start=time.perf_counter();last=time.monotonic()
        for e in state['entries']:
            if e['track']!='A' or e['status']=='COMPLETED':continue
            if e['status']=='FAILED' and not args.retry_failed:continue
            rid=f"stage9_{e['entry_key']}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}";e.update(status='RUNNING',run_id=rid);e['attempts'].append({'run_id':rid})
            try:
                cachepath=DATA/f"stage9_input_{e['physical_key']}_{state['id']}.json.gz"
                if cachepath.exists():
                    bundle=read_gzip(cachepath);assert bundle['configuration']==e['configuration'] and bundle['trajectory']==e['trajectory']
                else:
                    t=time.perf_counter();bundle=build_physical(e['configuration'],e['trajectory'],e['seed'] or 0);physical_dt=time.perf_counter()-t;bundle['metrics']['physical_computation_runtime_s']=physical_dt
                    write_gzip(cachepath,bundle)
                cp=DATA/f'{rid}.csv';write_csv(cp,bundle['rows']);jp=DATA/f'{rid}.json'
                meta={'suite_id':state['id'],'entry_key':e['entry_key'],'run_id':rid,'track':'A','configuration':e['configuration'],'trajectory':e['trajectory'],'seed':e['seed'],'physical_stochastic':bundle['physical_stochastic'],
                    'metrics':bundle['metrics'],'physical_path':relative(cachepath),'ground_truth_sha256':bundle['ground_truth_sha256'],'commands_sha256':bundle['commands_sha256'],'csv':relative(cp),'validation_status':'PASS',
                    'replication':'n1 deterministic physical realization' if not bundle['physical_stochastic'] else 'Independent pulse/motor/slip seed; five realized inputs',
                    'timing_scope':'Physical loop and metric aggregation; excludes IO/observations/SLAM/visualization'}
                dump(jp,meta,True);e.update(status='COMPLETED',artifact=relative(jp));state['physical_cache'][e['physical_key']]={'path':relative(cachepath),'truth_sha256':bundle['ground_truth_sha256']}
            except Exception as exc:e.update(status='FAILED',error=repr(exc));print('FAILED',e['entry_key'],repr(exc),flush=True)
            if time.monotonic()-last>10:persist();print('Physical preparation',state['counts'],flush=True);last=time.monotonic()
        state['performance']['phase_wall_s']['physical_preparation']=state['performance']['phase_wall_s'].get('physical_preparation',0)+time.perf_counter()-start;persist()
        # Recover cache links from completed A metadata after any interrupted flush.
        for e in state['entries']:
            if e['track']=='A' and e['status']=='COMPLETED':
                m=read(ROOT/e['artifact']);state['physical_cache'][e['physical_key']]={'path':m['physical_path'],'truth_sha256':m['ground_truth_sha256']}
        if any(e['track']=='A' and e['status']!='COMPLETED' for e in state['entries']):
            persist('Fix failed physical preparation, then --retry-failed');raise RuntimeError('Incomplete physical matrix')
        start=time.perf_counter()
        for e in state['entries']:
            if e['track']!='B':continue
            physical=state['physical_cache'][e['physical_key']];key=f"{physical['truth_sha256']}_s{e['seed']}"
            e['physical_path']=physical['path'];e['observation_key']=key
            if key not in state['observation_cache']:
                obs_path=DATA/f"stage9_observations_{key}_{state['id']}.json.gz"
                if not obs_path.exists():write_gzip(obs_path,observations_for(read_gzip(ROOT/physical['path']),e['seed']))
                state['observation_cache'][key]={'path':relative(obs_path)}
        state['performance']['phase_wall_s']['observation_preparation']=state['performance']['phase_wall_s'].get('observation_preparation',0)+time.perf_counter()-start;persist()
        pending=[e for e in state['entries'] if e['track']=='B' and e['status']!='COMPLETED' and (e['status']!='FAILED' or args.retry_failed)]
        workers=state['performance']['selected_workers']
        if workers==2 and pool is None:pool=ProcessPoolExecutor(max_workers=2)
        start=time.perf_counter();notice=time.monotonic();checkpoint=0.;outstanding={};iterator=iter(pending);exhausted=False
        while not exhausted or outstanding:
            while not exhausted and len(outstanding)<max(1,workers*2):
                try:e=next(iterator)
                except StopIteration:exhausted=True;break
                rid=f"stage9_{e['entry_key']}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}";e.update(status='RUNNING',run_id=rid);e['attempts'].append({'run_id':rid})
                task={'suite_id':state['id'],'entry_key':e['entry_key'],'run_id':rid,'physical_path':e['physical_path'],'observation_path':state['observation_cache'][e['observation_key']]['path'],'seed':e['seed']}
                if workers==1:
                    try:e['artifact']=slam_worker(task);e['status']='COMPLETED'
                    except Exception as exc:e.update(status='FAILED',error=repr(exc));print('FAILED',e['entry_key'],repr(exc),flush=True)
                    break
                else:outstanding[pool.submit(slam_worker,task)]=e
            if time.monotonic()-checkpoint>3:persist();checkpoint=time.monotonic()
            if outstanding:
                done,_=wait(outstanding,return_when=FIRST_COMPLETED)
                for future in done:
                    e=outstanding.pop(future)
                    try:e['artifact']=future.result();e['status']='COMPLETED'
                    except Exception as exc:e.update(status='FAILED',error=repr(exc));print('FAILED',e['entry_key'],repr(exc),flush=True)
            if time.monotonic()-notice>15:persist();print('Numerical suite',state['counts'],flush=True);notice=time.monotonic()
        if pool is not None:pool.shutdown();pool=None
        state['performance']['phase_wall_s']['SLAM_numerical_matrix']=state['performance']['phase_wall_s'].get('SLAM_numerical_matrix',0)+time.perf_counter()-start;persist()
    elif pool is not None:pool.shutdown();pool=None
    if any(e['status']!='COMPLETED' for e in state['entries']):state['status']='INCOMPLETE';persist('Resume missing/failed entries; --retry-failed if needed');raise RuntimeError('Stage9 entries incomplete')
    state['status']='REPORTING';persist('All1015 runs saved; produce figures/GIFs/statistics/docs and final audit, no numerical reruns')
    state['active_suite_wall_s']+=time.perf_counter()-active_start
    if args.experiments_only:persist();print('All1015 scientific runs saved; resume --suite for reporting',flush=True);return
    from experiments.stage_9_visualization import complete_stage9
    report_start=time.perf_counter();complete_stage9(state,mp)
    state['performance']['phase_wall_s']['reporting_visualization_audit']=time.perf_counter()-report_start
    state['active_suite_wall_s']+=state['performance']['phase_wall_s']['reporting_visualization_audit']
    state['total_elapsed_since_first_invocation_s']=time.perf_counter()-state['started_monotonic_s'];state['status']='COMPLETED';persist('Stage9 encoder scope accepted with limitations; next sequential roadmap stage10 is IMU, not started')
    print({'status':state['status'],'counts':state['counts'],'report':state['report'],'audit':state['audit'],'elapsed_s':state['total_elapsed_since_first_invocation_s']},flush=True)


if __name__=='__main__':main()
