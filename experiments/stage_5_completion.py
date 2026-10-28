"""Additive Stage 5 recovery, diagnostic experiments and scientific reporting.

Run with: .venv/Scripts/python.exe -B -m experiments.stage_5_completion
Historical numerical runs are reused; only missing diagnostics/conditions execute.
The manifest permits resuming without repeating successfully saved runs.
"""
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Ellipse
from PIL import Image
from experiments.exp_04_fastslam import run, ROOT, DATA, LAND

FIG = ROOT / 'results' / 'figures'
MANIFEST = DATA / 'stage_5_completion_manifest.json'
CHECKPOINT = DATA / 'stage_5_progress.json'


def rel(p):
    return str(p.relative_to(ROOT))


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write_csv(p, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with p.open('x', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def table(meta):
    return np.genfromtxt(ROOT / meta['csv'], delimiter=',', names=True,
                         converters={'resampled': lambda x: float(x in ('True', b'True'))})


def latest(pattern):
    return sorted(DATA.glob(pattern))[-1]


def savefig(fig, path, artifacts):
    fig.tight_layout()
    fig.savefig(path, dpi=170, bbox_inches='tight')
    plt.close(fig)
    artifacts.append(rel(path))


def trajectories(meta, path, artifacts, animation=False):
    a = table(meta)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for prefix, label in [('gt', 'Ground Truth'), ('odo', 'Odometry'), ('ekf', 'EKF-SLAM'), ('fastslam', 'FastSLAM')]:
        axes[0].plot(a[prefix+'_x'], a[prefix+'_y'], label=label)
    axes[0].scatter([m.x for m in LAND], [m.y for m in LAND], marker='*', color='black', label='True landmarks')
    axes[0].set(xlabel='X (m)', ylabel='Y (m)', aspect='equal', title=meta['experiment_id'])
    for prefix in ['odo', 'ekf', 'fastslam']:
        axes[1].plot(a['time_s']+.1, a[prefix+'_error_m'], label=prefix)
    axes[1].set(xlabel='Elapsed time (s)', ylabel='Position error (m)')
    for ax in axes:
        ax.legend(fontsize=7); ax.grid(alpha=.3)
    savefig(fig, path, artifacts)
    if not animation:
        return
    fig, ax = plt.subplots(figsize=(6, 5), dpi=85)
    xmin = min(float(a[p+'_x'].min()) for p in ['gt', 'odo', 'ekf', 'fastslam'])-1
    xmax = max(float(a[p+'_x'].max()) for p in ['gt', 'odo', 'ekf', 'fastslam'])+1
    ymin = min(float(a[p+'_y'].min()) for p in ['gt', 'odo', 'ekf', 'fastslam'])-1
    ymax = max(float(a[p+'_y'].max()) for p in ['gt', 'odo', 'ekf', 'fastslam'])+1
    indices = np.unique(np.r_[np.arange(0, len(a), max(1, len(a)//40)), len(a)-1])
    def update(frame):
        ax.clear()
        j = indices[frame]
        for p, color in [('gt', 'black'), ('odo', 'orange'), ('ekf', 'green'), ('fastslam', 'blue')]:
            ax.plot(a[p+'_x'][:j+1], a[p+'_y'][:j+1], color=color, label=p)
            ax.plot(a[p+'_x'][j], a[p+'_y'][j], 'o', color=color)
        ax.scatter([m.x for m in LAND], [m.y for m in LAND], marker='*', color='gray')
        # Heading from the next/previous saved GT displacement; no invented sensor data.
        i = max(0, j-1); h = min(len(a)-1, j+1)
        theta = math.atan2(a['gt_y'][h]-a['gt_y'][i], a['gt_x'][h]-a['gt_x'][i])
        ax.arrow(a['gt_x'][j], a['gt_y'][j], .3*math.cos(theta), .3*math.sin(theta), width=.035, color='black')
        ax.set(xlim=(xmin,xmax), ylim=(ymin,ymax), aspect='equal', xlabel='X (m)', ylabel='Y (m)', title=f"{meta['experiment_id']} | elapsed {a['time_s'][j]+.1:.1f} s")
        ax.legend(fontsize=7); ax.grid(alpha=.3)
    gif = path.with_suffix('.gif')
    FuncAnimation(fig, update, frames=len(indices), interval=100).save(gif, writer=PillowWriter(fps=10))
    plt.close(fig)
    with Image.open(gif) as im:
        assert im.n_frames > 1
    artifacts.append(rel(gif))


def main():
    if MANIFEST.exists():
        state = load(MANIFEST)
        if state.get('complete'):
            print('Already complete:', state['report']); return
    else:
        protected = list((ROOT/'simulator').glob('*.py')) + [ROOT/'algorithms/baseline.py', ROOT/'README.md', ROOT/'requirements.txt']
        protected += [p for p in (ROOT/'experiments').glob('*.py') if p.name not in {'exp_04_fastslam.py', 'stage_5_completion.py', 'stage_5_validation.py'}]
        protected += list(DATA.glob('*')) + list(FIG.glob('*'))
        state = {'id': datetime.now().strftime('%Y%m%d_%H%M%S_%f'), 'runs': {}, 'original_sha256': {rel(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.is_file() and p != CHECKPOINT}, 'artifacts': []}
    def persist():
        MANIFEST.write_text(json.dumps(state, indent=2), encoding='utf-8')
    persist()
    def ensure(key, **kwargs):
        if key not in state['runs']:
            state['runs'][key] = rel(run('exp_'+key, diagnostics=True, **kwargs)); persist()
        return load(ROOT/state['runs'][key])
    recovered = {}
    for letter, seed in [('c',3), ('d',4), ('f',6)]:
        meta = ensure('4_0'+letter+'_diagnostic', seed=seed)
        old = load(latest('exp_4_0'+letter+'_2026*.json'))
        a,b = table(meta),table(old)
        assert a.dtype.names == b.dtype.names and np.array_equal(a,b), 'Diagnostic replay changed historical trajectory'
        recovered[letter] = meta
    variants = [ensure('4_0e_'+label, seed=5, threshold=t) for label,t in [('disabled',0),('low',.2),('high',.8)]]
    functional = [ensure('functional_n'+str(n), seed=21, n=n) for n in (10,50,100)]
    # Same external controls/noise/observations regardless of particle count or ESS policy.
    for group in (variants, functional):
        reference = table(group[0])
        for meta in group[1:]:
            other = table(meta)
            for key in ['gt_x','gt_y','odo_x','odo_y','ekf_x','ekf_y']:
                assert np.array_equal(reference[key], other[key]), 'Unmatched external inputs'
    assert variants[0]['metrics']['resampling_count'] == 0
    artifacts = state['artifacts']
    tag = state['id']
    summary = []
    historical = [load(latest('exp_4_0'+c+'_2026*.json')) for c in 'abcdefgh']
    seeds = [load(latest('exp_4_0h_seed'+str(s)+'_*.json')) for s in range(101,106)]
    for meta in historical + seeds + list(recovered.values()) + variants + functional:
        summary.append({'experiment_id':meta['experiment_id'], 'run_id':meta['run_id'], 'seed':meta['seed'], 'source_json':rel(DATA/(meta['run_id']+'.json')), 'role':'historical' if 'configuration' not in meta else 'supplementary', **meta['metrics']})
    master = DATA/f'stage_5_master_{tag}.csv'
    if not master.exists(): write_csv(master,summary)
    artifacts.append(rel(master))
    stats = []
    for metric in ['odometry_rmse_m','ekf_rmse_m','fastslam_rmse_m']:
        vals = np.array([m['metrics'][metric] for m in seeds])
        stats.append({'metric':metric,'n':len(vals),'mean_m':float(vals.mean()),'sample_std_m':float(vals.std(ddof=1)),'population_std_m':float(vals.std()),'min_m':float(vals.min()),'max_m':float(vals.max()),'seed_ids':'101 102 103 104 105'})
    statpath = DATA/f'stage_5_multiseed_{tag}.csv'
    if not statpath.exists(): write_csv(statpath,stats)
    artifacts.append(rel(statpath))
    # Recover all seven Stage 4 conditions from immutable saved JSON, including G.
    stage4 = []
    for c in 'abcdef':
        p=latest('exp_3_1'+c+'_*.json'); meta=load(p)
        stage4.append({'experiment_id':'3.1'+c.upper(),'source_json':rel(p),'run_id':meta['run_id'],'result':meta['result'],**meta['metrics']})
    p=latest('exp_3_1g_multiseed_*.json'); meta=load(p)
    stage4.append({'experiment_id':'3.1G','source_json':rel(p),'run_id':meta['run_id'],'result':'RECOVERED',**{k:v for k,v in meta.items() if k.endswith('_m')}})
    s4path=DATA/f'stage_4_master_recovered_{tag}.csv'
    if not s4path.exists(): write_csv(s4path,stage4)
    artifacts.append(rel(s4path))
    fig,ax=plt.subplots(figsize=(9,4))
    x=np.arange(6); width=.35
    for offset,key,label in [(-width/2,'odometry_position_rmse_m','Odometry'),(width/2,'ekf_position_rmse_m','EKF-SLAM')]:
        ax.bar(x+offset,[m[key] for m in stage4[:6]],width,label=label)
    ax.set(xticks=x,xticklabels=[m['experiment_id'] for m in stage4[:6]],ylabel='Position RMSE (m)',title='Recovered Stage 4 saved results');ax.legend()
    savefig(fig,FIG/f'stage_4_recovered_comparison_{tag}.png',artifacts)
    fig,ax=plt.subplots(figsize=(7,4))
    g=stage4[-1]
    ax.bar(['Odometry','EKF-SLAM'],[g['odometry_position_rmse_mean_m'],g['ekf_position_rmse_mean_m']],yerr=[g['odometry_position_rmse_std_m'],g['ekf_position_rmse_std_m']],capsize=5)
    ax.set(ylabel='Position RMSE (m)',title='3.1G: five seeds, mean and population SD')
    savefig(fig,FIG/f'stage_4_multiseed_recovered_{tag}.png',artifacts)
    for meta in historical:
        trajectories(meta,FIG/f"{meta['experiment_id']}_scientific_{tag}.png",artifacts,meta['experiment_id'] in ['exp_4_0b','exp_4_0g'])
    # Actual particles, with size proportional to pre-resampling weight.
    diag=load(ROOT/recovered['c']['diagnostics']); a=table(recovered['c'])
    fig,axes=plt.subplots(1,len(diag['snapshots']),figsize=(18,4))
    for ax,s in zip(axes,diag['snapshots']):
        ps=s['particles'];ax.scatter([p['x'] for p in ps],[p['y'] for p in ps],s=[10+500*p['weight'] for p in ps],alpha=.6)
        k=s['step'];ax.plot(a['gt_x'][k],a['gt_y'][k],'r*',label='Truth');ax.set(title=f"Elapsed {s['time_s']+.1:.1f} s",xlabel='X (m)',ylabel='Y (m)',aspect='equal');ax.legend(fontsize=7);ax.ticklabel_format(useOffset=False)
    savefig(fig,FIG/f'4_0c_particles_{tag}.png',artifacts)
    diag=load(ROOT/recovered['d']['diagnostics']); tr=diag['trace']; t=[r['time_s']+.1 for r in tr]
    fig,axes=plt.subplots(2,2,figsize=(11,7))
    axes[0,0].plot(t,[r['pre_neff'] for r in tr],label='Before');axes[0,0].plot(t,[r['post_neff'] for r in tr],label='After');axes[0,0].axhline(25,ls='--',color='gray');axes[0,0].set(ylabel='ESS (particles)');axes[0,0].legend()
    axes[0,1].plot(t,[r['max_weight'] for r in tr]);axes[0,1].set(ylabel='Maximum normalized weight')
    axes[1,0].plot(t,[r['entropy_nats'] for r in tr]);axes[1,0].set(ylabel='Weight entropy (nats)',xlabel='Elapsed time (s)')
    im=axes[1,1].imshow(np.array([r['weights'] for r in tr]).T,aspect='auto',origin='lower',extent=[.1,len(tr)*.1,0,50]);axes[1,1].set(xlabel='Elapsed time (s)',ylabel='Particle slot (not ancestry)');fig.colorbar(im,ax=axes[1,1],label='Weight')
    savefig(fig,FIG/f'4_0d_weights_{tag}.png',artifacts)
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for meta,label in zip(variants,['Disabled','Low (0.2N)','High (0.8N)']):
        tr=load(ROOT/meta['diagnostics'])['trace'];t=[r['time_s']+.1 for r in tr]
        axes[0].plot(t,[r['pre_neff'] for r in tr],label=label)
        axes[1].plot(table(meta)['time_s']+.1,table(meta)['fastslam_error_m'],label=label)
    axes[0].set(xlabel='Elapsed time (s)',ylabel='Pre-resampling ESS');axes[1].set(xlabel='Elapsed time (s)',ylabel='Position error (m)')
    axes[2].bar(['Disabled','Low','High'],[m['metrics']['resampling_count'] for m in variants]);axes[2].set(ylabel='Resampling events')
    axes[0].legend();axes[1].legend();savefig(fig,FIG/f'4_0e_resampling_{tag}.png',artifacts)
    diag=load(ROOT/recovered['f']['diagnostics']); final=diag['snapshots'][-1]; best=max(final['particles'],key=lambda p:p['weight'])
    fig,axes=plt.subplots(1,2,figsize=(11,5));maprows=[]
    for mark in LAND:
        if str(mark.id) not in best['landmarks']:continue
        landmark=best['landmarks'][str(mark.id)];mu=np.array(landmark['mean']);P=np.array(landmark['covariance']);eig,V=np.linalg.eigh(P);err=float(np.linalg.norm(mu-[mark.x,mark.y]));diff=mu-[mark.x,mark.y]
        maprows.append({'landmark_id':mark.id,'error_m':err,'covariance_trace_m2':float(np.trace(P)),'min_eigenvalue_m2':float(eig.min()),'squared_mahalanobis':float(diff@np.linalg.solve(P,diff)),'mean_x':mu[0],'mean_y':mu[1]})
        axes[0].plot(mark.x,mark.y,'k*');axes[0].plot(*mu,'bx');axes[0].text(*mu,str(mark.id));angle=math.degrees(math.atan2(V[1,1],V[0,1]));axes[0].add_patch(Ellipse(mu,2*math.sqrt(5.991*eig[1]),2*math.sqrt(5.991*eig[0]),angle=angle,fill=False,color='blue'))
    axes[0].set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',title='Best pre-resampling particle; 95% conditional ellipses')
    axes[1].bar([str(r['landmark_id']) for r in maprows],[r['error_m'] for r in maprows]);axes[1].set(xlabel='Landmark ID',ylabel='Map error (m)')
    savefig(fig,FIG/f'4_0f_map_covariance_{tag}.png',artifacts)
    mapfile=DATA/f'stage_5_landmarks_{tag}.csv'
    if not mapfile.exists():write_csv(mapfile,maprows)
    artifacts.append(rel(mapfile))
    fig,ax=plt.subplots(figsize=(7,4));ax.bar(['Odometry','EKF-SLAM','FastSLAM'],[r['mean_m'] for r in stats],yerr=[r['sample_std_m'] for r in stats],capsize=5);ax.set(ylabel='Position RMSE (m)',title='4.0H: preserved seeds 101–105, mean ± sample SD');savefig(fig,FIG/f'4_0h_multiseed_{tag}.png',artifacts)
    for path,digest in state['original_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest, 'Historical/protected file changed: '+path
    for path in artifacts:
        assert (ROOT/path).stat().st_size>0
        if path.endswith('.png'):
            with Image.open(ROOT/path) as im:im.verify()
    limitations = [
        'Synthetic range/bearing observations and ideal landmark IDs; no raw-LiDAR feature extraction or ambiguous association.',
        'Historical FastSLAM likelihood omits Gaussian determinant normalization and initializes landmark covariance isotropically instead of propagating range/bearing Jacobians; conditional ellipses are diagnostic, not calibrated coverage claims.',
        'Historical motion prior std 0.02 differs from injected relative odometry noise 0.08. Historical odometry uses Euler translation while GT/FastSLAM use arc integration.',
        'Historical 116-step route turns positively only during steps 30–57; G repeats this route three times and is not a closed-loop test.',
        'Particle snapshots/maps are after measurement update before resampling; historical pose estimate/ESS are after resampling. Particle slots do not represent persistent ancestry.',
        'Historical CSV time labels lag elapsed time by 0.1 s; new plots explicitly add 0.1 s. Five seeds support descriptive statistics only.',
        'The external 46-page roadmap was not present in this workspace; completion covers the supplied remaining requirements.'
    ]
    report={'id':tag,'status':'COMPLETE_FOR_SUPPLIED_STAGE_5_SCOPE','replay_regression':'PASS: C/D/F exactly reproduce historical CSVs','matched_input_checks':'PASS','functional_checks':{str(m['metrics']['particle_count']):m['invariants'] for m in functional},'historical_integrity':'PASS: SHA256 unchanged','stage4_master':rel(s4path),'stage5_master':rel(master),'multiseed_statistics':stats,'resampling_comparison':[{'run_id':m['run_id'],**m['metrics']} for m in variants],'landmark_rmse_m':math.sqrt(np.mean([r['error_m']**2 for r in maprows])),'landmarks':maprows,'limitations':limitations,'artifacts':sorted(set(artifacts))}
    reportpath=DATA/f'stage_5_report_{tag}.json';reportpath.write_text(json.dumps(report,indent=2),encoding='utf-8');state['report']=rel(reportpath)
    section=f"\n\n## Stage 5 FastSLAM completion — {tag}\n\n"
    section+=f"Actual result report: `{rel(reportpath)}`. Master CSV: `{rel(master)}`. Recovered Stage 4 3.1A–G: `{rel(s4path)}`. Command: `.venv/Scripts/python.exe -B -m experiments.stage_5_completion`.\n\n"
    section+='C/D/F deterministic diagnostic replays exactly matched the historical trajectory CSVs. Saved real particle poses/weights/maps, pre/post ESS, entropy, weighted spatial covariance and PSD checks. Functional runs with 10, 50 and 100 particles passed every-step invariants. Historical scientific files and protected source hashes remained unchanged. B/G moving robot GIFs and scientific PNGs were generated from saved results.\n\n'
    section+='4.0E matched seed 5: '+ '; '.join(f"threshold {m['configuration']['ess_threshold_fraction']}: RMSE {m['metrics']['fastslam_rmse_m']:.6f} m, {m['metrics']['resampling_count']} resamples, mean pre-ESS {m['metrics']['mean_pre_neff']:.3f}" for m in variants)+'.\n\n'
    section+='4.0H preserved seeds 101–105 (no reruns): '+ '; '.join(f"{r['metric']}: {r['mean_m']:.6f} ± {r['sample_std_m']:.6f} m (sample SD, n=5)" for r in stats)+'.\n\n'
    section+=f"4.0F best-particle map RMSE {report['landmark_rmse_m']:.6f} m; conditional landmark details: `{rel(mapfile)}`.\n\n"
    section+='Interpretation: ESS policy affects resampling frequency and the realized estimate under matched external inputs. These single-seed comparisons do not establish a universally optimal threshold. Research question: test correctly normalized likelihoods and propagated initialization covariance under repeated noise/visibility conditions before real-sensor claims.\n\n'
    section+='Limitations and audit findings:\n'+''.join('- '+s+'\n' for s in limitations)
    for name in ['EXPERIMENT_LOG.md','MEETING_NOTES.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md']:
        path=ROOT/'documentation'/name
        if tag not in path.read_text(encoding='utf-8'):
            with path.open('a',encoding='utf-8') as f:f.write(section)
    state['complete']=True;state['artifacts']=sorted(set(artifacts));persist()
    CHECKPOINT.write_text(json.dumps({'current_milestone':'Stage 5 completed and verified for supplied scope','completed_experiments':['4.0'+c for c in 'ABCDEFGH'],'pending_experiments':[],'last_successful_command':'.venv/Scripts/python.exe -B -m experiments.stage_5_completion','last_error':None,'report':rel(reportpath),'manifest':rel(MANIFEST),'next_exact_action':'Review scientific limitations in report; no remaining execution in supplied scope.'},indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        CHECKPOINT.write_text(json.dumps({'current_milestone':'Stage 5 completion in progress','last_error':repr(error),'next_exact_action':'.venv/Scripts/python.exe -B -m experiments.stage_5_completion','manifest':rel(MANIFEST)},indent=2),encoding='utf-8')
        raise
