"""Read saved Stage 5 diagnostics, quantify distributions, run regression checks."""
import hashlib
import json
import os
import subprocess
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from experiments.stage_5_completion import ROOT, DATA, FIG, MANIFEST, CHECKPOINT, load, rel, table, write_csv, savefig, LAND


def main():
    state=load(MANIFEST); assert state['complete']
    tag=state['id']; auditpath=DATA/f'stage_5_audit_{tag}.json'
    if auditpath.exists():
        print('Audit already saved:',rel(auditpath));return
    report=load(ROOT/state['report']);artifacts=[];checks={}
    for path,digest in state['original_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    checks['protected_and_historical_sha256']='PASS'
    for key,path in state['runs'].items():
        meta=load(ROOT/path);diag=load(ROOT/meta['diagnostics']);n=meta['metrics']['particle_count'];threshold=meta['configuration']['ess_threshold_fraction'];a=table(meta)
        assert len(diag['trace'])==len(a)
        count=0
        for row in diag['trace']:
            w=np.array(row['weights']); assert np.isfinite(w).all() and np.all(w>=0) and abs(w.sum()-1)<1e-12
            ess=1/np.sum(w*w);assert abs(ess-row['pre_neff'])<1e-9
            assert row['resampled']==(ess<threshold*n)
            if row['resampled']:
                count+=1;assert abs(row['post_neff']-n)<1e-9
            else:assert abs(row['post_neff']-ess)<1e-9
        assert count==meta['metrics']['resampling_count']
        assert abs(np.sqrt(np.mean(a['fastslam_error_m']**2))-meta['metrics']['fastslam_rmse_m'])<1e-12
        checks[key]='PASS: weight/ESS identity, threshold decisions, resets, event counts, CSV RMSE'
    meta=load(ROOT/state['runs']['4_0c_diagnostic']);diag=load(ROOT/meta['diagnostics']);a=table(meta)
    distributions=[]
    for row in diag['trace']:
        P=np.array([[row['cov_xx'],row['cov_xy']],[row['cov_xy'],row['cov_yy']]])
        eig=np.linalg.eigvalsh(P);assert eig.min()>-1e-12
        k=row['step'];error=np.hypot(row['weighted_x']-a['gt_x'][k],row['weighted_y']-a['gt_y'][k])
        distributions.append({'elapsed_s':row['time_s']+.1,'pre_neff':row['pre_neff'],'weighted_position_error_m':float(error),'rms_particle_spread_m':float(np.sqrt(np.trace(P))),'major_axis_std_m':float(np.sqrt(max(0,eig.max()))),'minor_axis_std_m':float(np.sqrt(max(0,eig.min())))})
    p=DATA/f'4_0c_distribution_analysis_{tag}.csv';write_csv(p,distributions);artifacts.append(rel(p))
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for key in ['weighted_position_error_m','rms_particle_spread_m']:
        axes[0].plot([r['elapsed_s'] for r in distributions],[r[key] for r in distributions],label=key.replace('_',' '))
    for key in ['major_axis_std_m','minor_axis_std_m']:
        axes[1].plot([r['elapsed_s'] for r in distributions],[r[key] for r in distributions],label=key.replace('_',' '))
    for ax in axes:ax.set(xlabel='Elapsed time (s)',ylabel='Metres');ax.legend(fontsize=7);ax.grid(alpha=.3)
    savefig(fig,FIG/f'4_0c_distribution_analysis_{tag}.png',artifacts)
    meta=load(ROOT/state['runs']['4_0f_diagnostic']);diag=load(ROOT/meta['diagnostics']);maps=[]
    for snapshot in diag['snapshots']:
        ps=snapshot['particles']
        for mark in LAND:
            available=[p for p in ps if str(mark.id) in p['landmarks']]
            if not available:continue
            w=np.array([p['weight'] for p in available]);w/=w.sum()
            means=np.array([p['landmarks'][str(mark.id)]['mean'] for p in available]);mu=w@means
            within=sum(q*np.array(p['landmarks'][str(mark.id)]['covariance']) for q,p in zip(w,available))
            delta=means-mu;between=(delta.T*w)@delta;mixture=within+between
            assert np.linalg.eigvalsh(mixture).min()>-1e-12
            maps.append({'elapsed_s':snapshot['time_s']+.1,'landmark_id':mark.id,'particle_maps':len(available),'weighted_error_m':float(np.linalg.norm(mu-[mark.x,mark.y])),'within_cov_trace_m2':float(np.trace(within)),'between_cov_trace_m2':float(np.trace(between)),'mixture_cov_trace_m2':float(np.trace(mixture))})
    p=DATA/f'4_0f_covariance_evolution_{tag}.csv';write_csv(p,maps);artifacts.append(rel(p))
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for mark in LAND:
        rows=[r for r in maps if r['landmark_id']==mark.id]
        axes[0].plot([r['elapsed_s'] for r in rows],[r['weighted_error_m'] for r in rows],'o-',label=f'ID {mark.id}')
        axes[1].plot([r['elapsed_s'] for r in rows],[r['mixture_cov_trace_m2'] for r in rows],'o-',label=f'ID {mark.id}')
    axes[0].set(ylabel='Weighted map error (m)');axes[1].set(ylabel='Within + between covariance trace (m²)',yscale='log')
    for ax in axes:ax.set(xlabel='Elapsed time (s)');ax.legend();ax.grid(alpha=.3)
    savefig(fig,FIG/f'4_0f_covariance_evolution_{tag}.png',artifacts)
    env=os.environ.copy();env['MPLBACKEND']='Agg';regressions=[]
    commands=[['-m','experiments.stage_5_validation'],['-m','experiments.stage_4_validation']]
    commands += [['-m','experiments.exp_00_simulator_validation','--experiment',e] for e in ['0.1','0.2','0.3']]
    for args in commands:
        result=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env=env,text=True,capture_output=True,check=True)
        regressions.append({'command':[sys.executable,'-B',*args],'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    # Validate both GIFs have distinct decoded frames, not merely a frame count.
    from PIL import Image, ImageChops
    for path in report['artifacts']:
        if path.endswith('.gif'):
            with Image.open(ROOT/path) as im:
                first=im.convert('RGB');im.seek(im.n_frames-1);last=im.convert('RGB')
                assert ImageChops.difference(first,last).getbbox() is not None
            checks[path]='PASS: distinct first/last frames'
    for path,digest in state['original_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    coverage=sum(r['squared_mahalanobis']<=5.991 for r in report['landmarks'])
    audit={'checks':checks,'regressions':regressions,'particle_distribution':{'initial_rms_spread_m':distributions[0]['rms_particle_spread_m'],'final_rms_spread_m':distributions[-1]['rms_particle_spread_m'],'final_pre_resampling_estimate_error_m':distributions[-1]['weighted_position_error_m']},'conditional_ellipse_diagnostic':{'inside_95_percent_ellipse':coverage,'landmark_count':len(report['landmarks']),'interpretation':'Single-map conditional ellipse diagnostic is overconfident here; not a frequentist coverage estimate.'},'artifacts':artifacts,'result':'PASS'}
    auditpath.write_text(json.dumps(audit,indent=2),encoding='utf-8')
    section=f"\n\n### Stage 5 quantitative diagnostic audit — {tag}\n\nAudit: `{rel(auditpath)}`. Distribution and covariance evolution CSVs/PNGs are listed there. C initial/final RMS particle spread: {distributions[0]['rms_particle_spread_m']:.6f}/{distributions[-1]['rms_particle_spread_m']:.6f} m; final weighted position error: {distributions[-1]['weighted_position_error_m']:.6f} m. F: {coverage}/{len(report['landmarks'])} true landmarks lie within the best particle's nominal 95% conditional ellipses; this realization shows overconfidence. Mixture covariance diagnostics separately include within-particle and between-particle uncertainty.\n\nAll nine supplemental runs passed independent ESS/weight identities, threshold decision/event-count checks and CSV RMSE recomputation. FastSLAM core, EKF core and simulator 0.1/0.2/0.3 regression commands exited successfully. Both robot GIFs contain distinct moving frames. Historical and protected SHA256 checks passed again after regression.\n"
    for name in ['EXPERIMENT_LOG.md','MEETING_NOTES.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md']:
        with (ROOT/'documentation'/name).open('a',encoding='utf-8') as f:f.write(section)
    checkpoint=load(CHECKPOINT);checkpoint['audit']=rel(auditpath);checkpoint['validation']='PASS: core, functional, diagnostic, historical integrity and simulator regression';CHECKPOINT.write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
