"""Single resumable Stage7 suite: python -m experiments.exp_06_sensor_degradation --suite."""
import argparse
import hashlib
import time
from datetime import datetime
from experiments.stage_6_engine import ROOT,DATA,SEEDS,read,dump,relative,digest
from experiments.stage_7_engine import make_clean_inputs,profiles,execute,write_gzip,read_gzip
from experiments.stage_7_validation import validate_framework

PROGRESS=DATA/'stage_7_progress.json'


def build_manifest():
    tag=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    roadmap=next((ROOT/'documentation').glob('*.pdf'))
    stage6=read(DATA/'stage_6_report_20261024_200300_526719.json')
    assert hashlib.sha256(roadmap.read_bytes()).hexdigest()==stage6['roadmap_sha256']
    # Preserve all prior scientific results and protected sources, including core.
    original=[]
    for folder in ['results','documentation','simulator','algorithms','experiments']:
        original.extend(p for p in (ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'stage_7' not in p.name and p.name not in ['exp_06_sensor_degradation.py','sensor_degradation.py'])
    original.extend(ROOT/p for p in ['README.md','requirements.txt','main.py'])
    integrity={'sha256':{relative(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in original},
        'documentation_prefix_bytes':{relative(p):p.stat().st_size for p in (ROOT/'documentation').glob('*.md')}}
    ip=DATA/f'stage_7_original_integrity_{tag}.json';dump(ip,integrity,True)
    state={'id':tag,'status':'RUNNING','roadmap':relative(roadmap),'roadmap_sha256':stage6['roadmap_sha256'],'roadmap_pages':46,
        'roadmap_mapping':{'7A_gaussian':'6.2','7B_outlier':'6.3','7C_dropout_5_10_20_40_percent':'6.4','7D_bias':'6.5','7E_complete_failure':'6.6','explicit_user_extensions':['6.1 clean reference','6.7 recovery','6.8 selected combinations']},
        'roadmap_sections':'Sequential Stage7 pp9-10; detailed degradation pp26-28; documentation standard p46. Alternate detailed experiment numbering5.x does not mean the later multi-LiDAR stage.',
        'integrity':relative(ip),'core_sha256':hashlib.sha256((ROOT/'algorithms/fastslam.py').read_bytes()).hexdigest(),
        'entry_point':'.venv/Scripts/python.exe -B -m experiments.exp_06_sensor_degradation --suite',
        'design':{'tracks':['A_raw_ray_lidar_only','B_known_ID_landmark_SLAM'],'seeds':SEEDS,'particle_count_B':50,'steps':232,'dt_s':.1,
            'clean_A':'Zero-noise geometric raw returns, deterministic geometry across seeds',
            'clean_B':'Nominal independent0.05m range and0.03rad bearing noise, no ADDED degradation',
            'outliers':'Explicit flagged gross +Uniform(2,5)m and signedUniform(0.25,0.75)rad, same known IDs in B; no gating',
            'failure_permanent':'8.0s through end23.2s','failure_full_run':'0 through end23.2s','recovery':'Failure8.0<=t<16.0s, restoration16.0s',
            'recovery_criterion':'Position error<=0.05m for10 consecutive samples; window-start latency and confirmation latency both recorded; NO_THRESHOLD_VIOLATION is not called recovery',
            'divergence_criterion':'Position error>1.0m for10 consecutive samples, separate from numerical exceptions',
            'motion':'Relative increment std0.08; same controls/GT/odometry and nominal observations for all configs of a seed; historical Euler odometry versus arc integration',
            'estimator_noise':'Gaussian matched mode uses quadrature sum of nominal and added std; mismatched mode assumes nominal. Outlier/dropout/bias/combined runs deliberately retain nominal Gaussian assumptions.',
            'nulls':'TrackA estimator metrics null; no delivered measurements => sensor error null; uninitialized map=>mapRMSE null; numerical estimator failure=>full-run RMSE null.'},
        'entries':[],'inputs':{},'smoke':None,'artifacts':[]}
    for track in ['A','B']:
        for config in profiles(track):
            for seed in SEEDS:
                key=f"{track}_{len(state['entries']):03d}"
                spec={'track':track,'seed':seed,'particle_count':50 if track=='B' else None,**config}
                state['entries'].append({'key':key,'status':'PENDING','specification':spec,'attempts':[]})
    assert len(state['entries'])==280
    return state


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--suite',action='store_true');parser.add_argument('--experiments-only',action='store_true');parser.add_argument('--report-only',action='store_true');parser.add_argument('--retry-failed',action='store_true');args=parser.parse_args()
    if PROGRESS.exists():
        mp=ROOT/read(PROGRESS)['manifest'];state=read(mp)
    else:
        state=build_manifest();mp=DATA/f"stage_7_manifest_{state['id']}.json"
    def persist(next_action='Resume pending entries, then generate scientific outputs and acceptance audit'):
        state['counts']={k:sum(e['status']==k for e in state['entries']) for k in ['PENDING','RUNNING','COMPLETED','FAILED']}
        dump(mp,state)
        dump(PROGRESS,{'manifest':relative(mp),'status':state['status'],'counts':state['counts'],'resume_command':state['entry_point'],'next_exact_action':next_action})
    persist()
    assert state['core_sha256']==hashlib.sha256((ROOT/'algorithms/fastslam.py').read_bytes()).hexdigest(),'Protected FastSLAM core changed'
    if state['status']=='COMPLETED':print('Already completed:',state['report']);return
    state['framework_validation']=validate_framework();persist()
    if state['smoke'] is None:
        inputs=make_clean_inputs(777,steps=12);outputs=[]
        for track,name in [('A','clean'),('B','clean'),('B','outlier_0.2')]:
            spec=next(p for p in profiles(track) if p['name']==name)|{'track':track,'seed':777,'particle_count':50 if track=='B' else None,'input_path':'embedded_smoke_input','input_sha256':digest(inputs)}
            outputs.append(execute(spec,inputs,f"stage7_smoke_{track}_{name}_{state['id']}"))
        state['smoke']={'result':'PASS','artifacts':outputs};persist();print('Core, degradation tests and three smoke runs: PASS',flush=True)
    if not args.report_only:
        last_update=time.monotonic()
        for entry in state['entries']:
            if entry['status']=='COMPLETED':
                assert read(ROOT/entry['artifact'])['validation_status']=='PASS';continue
            if entry['status']=='FAILED' and not args.retry_failed:continue
            spec=entry['specification'];seed=str(spec['seed'])
            if seed not in state['inputs']:
                inputs=make_clean_inputs(spec['seed']);p=DATA/f"stage7_clean_inputs_seed{seed}_{state['id']}.json.gz"
                write_gzip(p,inputs);state['inputs'][seed]={'path':relative(p),'sha256':digest(inputs)};persist()
            cache=state['inputs'][seed];spec.update(input_path=cache['path'],input_sha256=cache['sha256'])
            inputs=read_gzip(ROOT/cache['path']);assert digest(inputs)==cache['sha256']
            stamp=datetime.now().strftime('%Y%m%d_%H%M%S_%f');rid=f"stage7_{entry['key']}_{stamp}"
            entry['status']='RUNNING';entry['run_id']=rid;entry['attempts'].append({'run_id':rid,'started_at':datetime.now().isoformat()});persist()
            try:
                entry['artifact']=execute(spec,inputs,rid);entry['status']='COMPLETED';entry['attempts'][-1]['result']='PASS'
            except Exception as exc:
                entry['status']='FAILED';entry['error']=repr(exc);entry['attempts'][-1]['result']='FAILED';print('FAILED',entry['key'],repr(exc),flush=True)
            persist()
            if time.monotonic()-last_update>15:
                print({'counts':state['counts'],'last':entry['key'],'track':spec['track'],'profile':spec['name']},flush=True);last_update=time.monotonic()
    if any(e['status']!='COMPLETED' for e in state['entries']):
        state['status']='INCOMPLETE';persist('Resume suite; use --retry-failed for any failed infrastructure entries');raise RuntimeError('Required configurations incomplete')
    state['status']='REPORTING';persist('Generate PNG/GIF/statistics/documentation and run final acceptance gate; no experiments need repeating')
    if args.experiments_only:
        print('All280 required runs saved; resume same command without --experiments-only to finish reporting',flush=True);return
    from experiments.stage_7_visualization import complete_stage7
    complete_stage7(state,mp)
    state['status']='COMPLETED';persist('Stage7 sensor-degradation scope accepted with measured limitations; next sequential roadmap stage8 is multi-LiDAR, not started')
    print({'status':state['status'],'counts':state['counts'],'report':state['report'],'audit':state['audit']},flush=True)


if __name__=='__main__':main()
