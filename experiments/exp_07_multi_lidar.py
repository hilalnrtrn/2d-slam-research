"""Stage8 multi-LiDAR suite; resume using the identical --suite command."""
import argparse
import hashlib
import time
from datetime import datetime
from experiments.stage_6_engine import ROOT,DATA,SEEDS,read,dump,relative,digest
from experiments.stage_7_engine import read_gzip
from experiments.stage_8_engine import configurations,evaluate
from experiments.stage_8_validation import validate_stage8

PROGRESS=DATA/'stage_8_progress.json'


def build_manifest():
    tag=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    old=read(DATA/'stage_7_report_20261024_202600_653517.json')
    prior=read(ROOT/old['manifest']);roadmap=ROOT/prior['roadmap']
    assert hashlib.sha256(roadmap.read_bytes()).hexdigest()==prior['roadmap_sha256']
    original=[]
    excluded={'multi_lidar.py','multi_lidar_adapters.py','exp_07_multi_lidar.py'}
    for folder in ['results','documentation','simulator','algorithms','experiments']:
        original.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'stage_8' not in p.name and p.name not in excluded)
    original.extend(ROOT/p for p in ['README.md','requirements.txt','main.py'])
    integrity={'sha256':{relative(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in original},'documentation_prefix_bytes':{relative(p):p.stat().st_size for p in (ROOT/'documentation').glob('*.md')}}
    ip=DATA/f'stage_8_original_integrity_{tag}.json';dump(ip,integrity,True)
    configs=configurations();geom=DATA/f'stage_8_sensor_configuration_manifest_{tag}.json'
    dump(geom,{'configurations':configs,'measurement_convention':'Native range/bearing in each physical sensor frame; extrinsic adapters, no robot-center approximation','noise':'Independent sensor-ID/time/channel/seed noise conditional on true scene; no common-mode stochastic sensor error modeled','budget':'budget_single360/budget_dual/budget_triple each120 actual beams; periodic360scan drops wrap endpoint. Budget controls A beams, not B landmark count.'},True)
    sourcepaths=['simulator/multi_lidar.py','algorithms/multi_lidar_adapters.py','experiments/stage_8_engine.py','algorithms/fastslam.py','algorithms/baseline.py']
    state={'id':tag,'status':'RUNNING','roadmap':prior['roadmap'],'roadmap_pages':46,'roadmap_sha256':prior['roadmap_sha256'],
        'roadmap_mapping':{'sequential_Stage8_p10':'Multi-LiDAR, one good/one degraded sensor','detailed_6.1_6.2_6.3_pp28':'User7.1/7.2/7.3 single/dual/triple','detailed_6.4_p29':'User7.4/7.5/7.6 field of view/placement/overlap','detailed_6.5_p29':'User7.7/7.8/7.9 faulty/noisy/dropout/restoration','explicit_user_extensions':['matched120beam budget','7.10 cost/robustness analyses','two distinct sensor tracks']},
        'integrity':relative(ip),'geometry_manifest':relative(geom),'inputs':prior['inputs'],
        'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sourcepaths},
        'input_reuse':'Stage7 immutable five-seed trajectories/controls/world reused; raw center scans and center observations are NOT reused as mounted-sensor measurements.',
        'design':{'configuration_count':31,'tracks':['A_raw_mounted_raycasts','B_native_mounted_known_ID_landmarks'],'seeds':SEEDS,'particle_count_B':50,'steps':232,'dt_s':.1,
            'wall_coverage':'Unique0.25m truth-hit wall bins among fused valid returns; accurate coverage requires reported endpoint within0.15m of truth. Neither is a recovered SLAM map.',
            'angular_coverage':'Continuous union of active native directional FOVs, separate from discrete1degree sampled-direction bins and wall geometry.',
            'redundancy':'Cross-sensor shared truth-hit wall bins, not independent geometric evidence. Exact same source keys removed; different physical sensor noises assumed independent conditional on scene.',
            'recovery':'One front sensor absent8<=t<16; other sensors stay active. Inherited Stage7 error<=0.05m for10 consecutive samples with explicit no-threshold-violation status.',
            'EKF':'New native-extrinsic observation adapter inherits unchanged baseline prediction/Q, with validated correlated landmark initialization. Not numerically identical to earlier baseline initialization.'},
        'entries':[],'smoke':None,'artifacts':[]}
    for track in ['A','B']:
        for config in configs:
            for seed in SEEDS:
                key=f"{track}_{len(state['entries']):03d}";cache=state['inputs'][str(seed)]
                state['entries'].append({'key':key,'status':'PENDING','specification':dict(config,track=track,seed=seed,input_path=cache['path'],input_sha256=cache['sha256']),'attempts':[]})
    assert len(state['entries'])==310
    return state


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--suite',action='store_true');parser.add_argument('--experiments-only',action='store_true');parser.add_argument('--report-only',action='store_true');parser.add_argument('--retry-failed',action='store_true');args=parser.parse_args()
    if PROGRESS.exists():path=ROOT/read(PROGRESS)['manifest'];state=read(path)
    else:state=build_manifest();path=DATA/f"stage_8_manifest_{state['id']}.json"
    def persist(next_action='Execute remaining entries, then generate figures, GIFs, report, documentation and final audit'):
        state['counts']={s:sum(e['status']==s for e in state['entries']) for s in ['PENDING','RUNNING','COMPLETED','FAILED']};dump(path,state)
        dump(PROGRESS,{'manifest':relative(path),'status':state['status'],'counts':state['counts'],'resume_command':'.venv/Scripts/python.exe -B -m experiments.exp_07_multi_lidar --suite','next_exact_action':next_action})
    persist()
    for p,h in state['source_sha256'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,'Execution source changed: '+p
    if state['status']=='COMPLETED':print('Already completed:',state['report']);return
    state['validation']=validate_stage8();persist()
    cached={int(seed):read_gzip(ROOT/value['path']) for seed,value in state['inputs'].items()}
    for seed,inp in cached.items():assert digest(inp)==state['inputs'][str(seed)]['sha256']
    if state['smoke'] is None:
        smoke=dict(cached[101]);smoke['samples']=smoke['samples'][:8];outputs=[]
        for track,name in [('A','single_front'),('A','triple_distributed'),('B','single_front'),('B','triple_distributed')]:
            config=next(c for c in configurations() if c['name']==name)
            spec=dict(config,track=track,seed=101,input_path='embedded_smoke_slice',input_sha256=digest(smoke))
            outputs.append(evaluate(spec,smoke,f"stage8_smoke_{track}_{name}_{state['id']}"))
        state['smoke']={'result':'PASS','outputs':outputs};persist();print('Stage8 analytical validation and four mounted-sensor smoke runs: PASS',flush=True)
    if not args.report_only:
        update=time.monotonic()
        for e in state['entries']:
            if e['status']=='COMPLETED':assert read(ROOT/e['artifact'])['validation_status']=='PASS';continue
            if e['status']=='FAILED' and not args.retry_failed:continue
            spec=e['specification'];stamp=datetime.now().strftime('%Y%m%d_%H%M%S_%f');rid=f"stage8_{e['key']}_{stamp}"
            e.update(status='RUNNING',run_id=rid);e['attempts'].append({'run_id':rid,'started_at':datetime.now().isoformat()});persist()
            try:e['artifact']=evaluate(spec,cached[spec['seed']],rid);e['status']='COMPLETED';e['attempts'][-1]['result']='PASS'
            except Exception as exc:e['status']='FAILED';e['error']=repr(exc);e['attempts'][-1]['result']='FAILED';print('FAILED',e['key'],repr(exc),flush=True)
            persist()
            if time.monotonic()-update>15:print({'counts':state['counts'],'last':e['key'],'config':spec['name'],'track':spec['track']},flush=True);update=time.monotonic()
    if any(e['status']!='COMPLETED' for e in state['entries']):
        state['status']='INCOMPLETE';persist('Resume suite, adding --retry-failed for infrastructure errors');raise RuntimeError('Required Stage8 runs incomplete')
    state['status']='REPORTING';persist('All310 runs saved; finish PNG/GIF/statistics/documentation/acceptance without repeating runs')
    if args.experiments_only:print('All310 runs saved; resume --suite for final reporting',flush=True);return
    from experiments.stage_8_visualization import complete_stage8
    complete_stage8(state,path)
    state['status']='COMPLETED';persist('Stage8 multi-LiDAR scope accepted with limitations; next sequential roadmap stage9 is encoder experiments, not started')
    print({'status':state['status'],'counts':state['counts'],'report':state['report'],'audit':state['audit']},flush=True)


if __name__=='__main__':main()
