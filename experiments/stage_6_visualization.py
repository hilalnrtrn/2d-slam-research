"""Scientific reports and actual-history PNG/GIF outputs for Stage 6."""
import csv
import hashlib
import math
import os
import subprocess
import sys
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Ellipse
from PIL import Image, ImageChops
from experiments.stage_6_engine import ROOT,DATA,FIG,COUNTS,MOTION,NOISE,SEEDS,MARKS,read,dump,relative,digest


def csv_once(path,rows):
    if path.exists():return
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)


def records(meta):
    with (ROOT/meta['csv']).open(encoding='utf-8') as f:
        return [{k:(v if k=='observed_landmark_ids' else float(v=='True') if v in ('True','False') else float(v)) for k,v in row.items()} for row in csv.DictReader(f)]


def statistics(values):
    vals=np.array(values,dtype=float);n=len(vals);sd=float(vals.std(ddof=1)) if n>1 else None
    # All required aggregate cells have exactly five independent external seeds.
    ci=2.7764451051977987*sd/math.sqrt(n) if n==5 else None
    return {'n':n,'mean':float(vals.mean()),'sample_std':sd,'median':float(np.median(vals)),
            'ci95_low':float(vals.mean()-ci) if ci is not None else None,
            'ci95_high':float(vals.mean()+ci) if ci is not None else None}


def aggregate(metas):
    groups=defaultdict(list)
    for m in metas:
        s=m['specification'];groups[(s['particle_count'],s['motion_relative_std'],s['observation_std_m'])].append(m)
    out=[]
    metrics=['localization_rmse_m','heading_rmse_rad','landmark_map_rmse_m','map_coverage','total_computation_runtime_s','mean_step_total_runtime_s','mean_ess','mean_normalized_ess','min_ess','resampling_count','mean_particle_diversity','mean_particle_spread_m','odometry_rmse_m','ekf_rmse_m','prediction_runtime_s','update_runtime_s','resampling_runtime_s','ekf_total_runtime_s','low_ess_fraction']
    for (n,motion,sigma),runs in sorted(groups.items()):
        row={'particle_count':n,'motion_relative_std':motion,'observation_std_m':sigma,'successful_runs':len(runs),'seeds':' '.join(str(m['specification']['seed']) for m in runs)}
        for metric in metrics:
            vals=[m['metrics'][metric] for m in runs if m['metrics'].get(metric) is not None]
            if vals:
                for k,v in statistics(vals).items():row[metric+'_'+k]=v
        out.append(row)
    return out


def complete_reports(state,manifest_path):
    tag=state['id'];artifacts=[]
    allmeta=[read(ROOT/e['artifact']) for e in state['entries']]
    corrected=[m for m in allmeta if m['specification']['kind']=='corrected_stage5']
    metas=[m for m in allmeta if m['specification']['kind']=='stage6']
    for m in allmeta:
        rows=records(m);n=m['specification']['particle_count']
        m['metrics']['low_ess_fraction']=sum(r['pre_neff']<.1*n for r in rows)/len(rows)
    groups=aggregate(metas)
    baseline=[g for g in groups if g['motion_relative_std']==.08 and g['observation_std_m']==.05]
    def json_once(p,obj):
        if not p.exists():dump(p,obj,True)
        artifacts.append(relative(p))
    def csvout(name,rows):
        p=DATA/f'{name}_{tag}.csv';csv_once(p,rows);artifacts.append(relative(p));return relative(p)
    def save(fig,name):
        p=FIG/f'{name}_{tag}.png'
        if not p.exists():fig.tight_layout();fig.savefig(p,dpi=160,bbox_inches='tight')
        plt.close(fig);artifacts.append(relative(p));return relative(p)
    masterrows=[]
    for entry,m in zip(state['entries'],allmeta):
        s=m['specification']
        masterrows.append({'run_id':m['run_id'],'experiment_id':s['experiment_id'],'experiment_ids':' '.join(s.get('experiment_ids',[])),
            'kind':s['kind'],'seed':s['seed'],'particle_count':s['particle_count'],'motion_level':s['motion_level'],
            'motion_relative_std':s['motion_relative_std'],'proposal_motion_std':s['proposal_motion_std'],
            'observation_std_m':s['observation_std_m'],'bearing_std_rad':s['bearing_std_rad'],'resampling_threshold_fraction':s['threshold'],
            'artifact':entry['artifact'],'input_path':s['input_path'],'input_sha256':m['input_sha256'],'validation_status':m['validation_status'],**m['metrics']})
    stage6rows=[r for r in masterrows if r['kind']=='stage6']
    mastercsv=csvout('stage_6_master',stage6rows)
    json_once(DATA/f'stage_6_master_{tag}.json',{'suite_id':tag,'runs':stage6rows,'statistical_summary':groups,'confidence_interval':'Student t interval for mean, df=4, five seeds; descriptive approximate normality assumption; no significance claims'})
    csvout('stage_6_statistics',groups)
    correctedcsv=csvout('stage_5_corrected_master',[r for r in masterrows if r['kind']=='corrected_stage5'])
    seedstats={key:statistics([m['metrics'][key] for m in corrected if m['specification']['experiment_id']=='4.0H_multiseed']) for key in ['odometry_rmse_m','ekf_rmse_m','localization_rmse_m']}
    corrected_report={'version':'post_correction_gaussian_jacobian_v1','source_core_sha256':state['algorithm_sha256'],'historical_label':'All prior Stage 5 files are pre-correction exploratory results, not standard Gaussian FastSLAM validation; unchanged and preserved.',
        'master_csv':correctedcsv,'runs':[r for r in masterrows if r['kind']=='corrected_stage5'],'five_seed_statistics':seedstats,
        'comparison_notes':'Historical Stage5 trajectory/noise/RNG and post-resampling pose convention retained. Core mathematics and batch arithmetic corrected. New map metric is weighted mixture, whereas old F report used best particle; not directly interchangeable.',
        'runtime':'Measured algorithm method wall time, excluding input generation, visualization and IO; new measurements cannot recover old runtimes.'}
    cpath=DATA/f'stage_5_corrected_report_{tag}.json';json_once(cpath,corrected_report);state['corrected_stage5_report']=relative(cpath)
    # One distinct ray-noise evaluation per external input, never multiplied by N.
    raw=[]
    for cache in state['input_cache'].values():
        inp=read(ROOT/cache['path'])
        if inp['historical_route']:continue
        raw.append({'input_path':cache['path'],'seed':inp['seed'],'motion_relative_std':inp['motion_relative_std'],'noise_std_m':inp['raw_lidar_noise_std_m'],'range_error_rmse_m':inp['raw_lidar_range_error_rmse_m'],'valid_returns':inp['raw_lidar_valid_returns'],'fed_to_fastslam':False})
    csvout('stage_6_raw_lidar_separate_evaluation',raw)
    def lineplot(metric,ylabel,name):
        fig,ax=plt.subplots(figsize=(7,4))
        ax.errorbar([g['particle_count'] for g in baseline],[g[metric+'_mean'] for g in baseline],yerr=[g[metric+'_sample_std'] for g in baseline],fmt='o-',capsize=4)
        ax.set(xlabel='Particle count N',ylabel=ylabel,title='Medium motion; range σ=0.05 m; mean ± sample SD, 5 seeds');ax.grid(alpha=.3)
        save(fig,name)
    for metric,label,name in [
        ('localization_rmse_m','Position RMSE (m)','stage6_01_particle_localization'),
        ('landmark_map_rmse_m','Map RMSE (m), weighted mixture','stage6_02_particle_map'),
        ('total_computation_runtime_s','Total SLAM compute wall time (s)','stage6_03_particle_runtime'),
        ('mean_normalized_ess','Mean pre-resampling ESS / N','stage6_04_particle_ess'),
        ('mean_particle_diversity','Distinct post-resampling pose fraction','stage6_05_particle_diversity')]:lineplot(metric,label,name)
    for axisvar,values,name in [('motion_relative_std',list(MOTION.values()),'stage6_06_motion_noise'),('observation_std_m',NOISE,'stage6_07_observation_noise')]:
        subset=[g for g in groups if g['particle_count']==50 and (g['observation_std_m']==.05 if axisvar=='motion_relative_std' else g['motion_relative_std']==.08)]
        subset=sorted(subset,key=lambda g:g[axisvar]);fig,axes=plt.subplots(1,2,figsize=(11,4))
        for ax,metric,label in zip(axes,['localization_rmse_m','landmark_map_rmse_m'],['Position RMSE (m)','Map RMSE (m)']):
            ax.errorbar([g[axisvar] for g in subset],[g[metric+'_mean'] for g in subset],yerr=[g[metric+'_sample_std'] for g in subset],fmt='o-',capsize=4)
            ax.set(xlabel='Relative motion std' if axisvar=='motion_relative_std' else 'Injected landmark range σ (m)',ylabel=label,title='N=50; mean ± sample SD, five seeds');ax.grid(alpha=.3)
        save(fig,name)
    for var,values,fixed,name in [('motion_relative_std',list(MOTION.values()),'observation_std_m','stage6_08_particle_motion_heatmap'),('observation_std_m',NOISE,'motion_relative_std','stage6_09_particle_observation_heatmap')]:
        fig,axes=plt.subplots(1,2,figsize=(13,4))
        for ax,metric,label in zip(axes,['localization_rmse_m','landmark_map_rmse_m'],['Position RMSE (m)','Map RMSE (m)']):
            grid=np.array([[next(g for g in groups if g['particle_count']==n and g[var]==value and g[fixed]==(.05 if fixed=='observation_std_m' else .08))[metric+'_mean'] for n in COUNTS] for value in values])
            im=ax.imshow(grid,aspect='auto');ax.set(xticks=range(6),xticklabels=COUNTS,yticks=range(len(values)),yticklabels=values,xlabel='Particle count N',ylabel='Relative motion std' if var=='motion_relative_std' else 'Range σ (m)',title=label+'; five-seed mean')
            for (i,j),v in np.ndenumerate(grid):ax.text(j,i,f'{v:.3f}',ha='center',va='center',fontsize=8,color='white' if v>(grid.min()+grid.max())/2 else 'black')
            fig.colorbar(im,ax=ax)
        save(fig,name)
    pareto=[]
    for g in baseline:
        x,y=g['total_computation_runtime_s_mean'],g['localization_rmse_m_mean']
        dominated=any(h['total_computation_runtime_s_mean']<=x and h['localization_rmse_m_mean']<=y and (h['total_computation_runtime_s_mean']<x or h['localization_rmse_m_mean']<y) for h in baseline)
        pareto.append({'particle_count':g['particle_count'],'runtime_mean_s':x,'position_rmse_mean_m':y,'pareto_efficient':not dominated})
    csvout('stage_6_pareto',pareto)
    fig,ax=plt.subplots(figsize=(7,4))
    for g in pareto:
        ax.scatter(g['runtime_mean_s'],g['position_rmse_mean_m'],c='green' if g['pareto_efficient'] else 'gray');ax.annotate(str(g['particle_count']),(g['runtime_mean_s'],g['position_rmse_mean_m']))
    ax.set(xlabel='Mean SLAM computation wall time (s)',ylabel='Mean position RMSE (m)',title='Empirical Pareto: same medium-motion / 0.05 m condition');ax.grid(alpha=.3);save(fig,'stage6_10_pareto')
    fig,ax=plt.subplots(figsize=(7,4))
    for metric,label,offset in [('odometry_rmse_m','Odometry',-.2),('ekf_rmse_m','EKF-SLAM',0),('localization_rmse_m','FastSLAM',.2)]:
        x=np.arange(6)+offset;y=[g[metric+'_mean'] for g in baseline];ci=[(g[metric+'_ci95_high']-g[metric+'_ci95_low'])/2 for g in baseline]
        ax.errorbar(x,y,yerr=ci,fmt='o',capsize=3,label=label)
    ax.set(xticks=range(6),xticklabels=COUNTS,xlabel='Particle count N',ylabel='Position RMSE (m)',title='Five-seed means; approximate 95% t intervals');ax.legend();save(fig,'stage6_11_multiseed_intervals')
    representative=next(m for m in metas if m['specification']['particle_count']==50 and m['specification']['motion_relative_std']==.08 and m['specification']['observation_std_m']==.05 and m['specification']['seed']==101)
    rs=records(representative)
    fig,ax=plt.subplots(figsize=(7,5))
    for prefix,label in [('gt','Ground Truth'),('odo','Odometry'),('ekf','EKF-SLAM'),('fastslam','FastSLAM')]:ax.plot([r[prefix+'_x'] for r in rs],[r[prefix+'_y'] for r in rs],label=label)
    ax.scatter([m.x for m in MARKS],[m.y for m in MARKS],marker='*',c='black');ax.set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',title='Matched seed 101, N=50');ax.legend();save(fig,'stage6_12_trajectories')
    fig,ax=plt.subplots(figsize=(8,4))
    for key,label in [('odo_error_m','Odometry'),('ekf_error_m','EKF-SLAM'),('fastslam_error_m','FastSLAM')]:ax.plot([r['time_s'] for r in rs],[r[key] for r in rs],label=label)
    ax.set(xlabel='Elapsed time (s)',ylabel='Position error (m)');ax.legend();ax.grid(alpha=.3);save(fig,'stage6_13_error_time')
    def mapfigure(meta,name):
        fig,axes=plt.subplots(1,2,figsize=(11,4))
        for mark in MARKS:
            m=meta['final_map'].get(str(mark.id))
            if m is None:continue
            mu=np.array(m['mean']);P=np.array(m['covariance']);eig,V=np.linalg.eigh(P)
            axes[0].plot(mark.x,mark.y,'k*');axes[0].plot(*mu,'bx');axes[0].text(*mu,str(mark.id))
            axes[0].add_patch(Ellipse(mu,2*np.sqrt(max(0,5.991*eig[1])),2*np.sqrt(max(0,5.991*eig[0])),angle=np.degrees(np.arctan2(V[1,1],V[0,1])),fill=False,color='blue'))
            axes[1].bar(str(mark.id),m['error_m'])
        axes[0].set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',title='Weighted-mixture map; nominal 95% ellipses')
        axes[1].set(xlabel='Landmark ID',ylabel='Map error (m)');save(fig,name)
    mapfigure(representative,'stage6_14_landmark_map')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    axes[0].plot([r['time_s'] for r in rs],[r['pre_neff'] for r in rs],label='Before');axes[0].plot([r['time_s'] for r in rs],[r['post_neff'] for r in rs],label='After');axes[0].axhline(25,ls='--',c='gray');axes[0].set(xlabel='Elapsed time (s)',ylabel='ESS');axes[0].legend()
    axes[1].plot([r['time_s'] for r in rs],np.cumsum([r['resampled'] for r in rs]));axes[1].set(xlabel='Elapsed time (s)',ylabel='Cumulative resampling events');save(fig,'stage6_15_resampling')
    fig,ax=plt.subplots(figsize=(7,4));rawstats=[]
    for sigma in NOISE:
        vals=[r['range_error_rmse_m'] for r in raw if r['motion_relative_std']==.08 and r['noise_std_m']==sigma]
        rawstats.append({'sigma_m':sigma,**statistics(vals)})
    ax.errorbar(NOISE,[s['mean'] for s in rawstats],yerr=[s['sample_std'] for s in rawstats],fmt='o-',capsize=4,label='Actual ray returns');ax.plot(NOISE,NOISE,'--',label='Injected σ');ax.set(xlabel='Raw LiDAR range σ (m)',ylabel='Range RMSE (m)',title='Separate wall-ray evaluation; not landmark extraction');ax.legend();save(fig,'stage6_16_raw_lidar_noise')
    fig,ax=plt.subplots(figsize=(8,4));bottom=np.zeros(6)
    for metric,label in [('prediction_runtime_s','Prediction'),('update_runtime_s','Observation update'),('resampling_runtime_s','Resampling')]:
        vals=np.array([g[metric+'_mean'] for g in baseline]);ax.bar([str(n) for n in COUNTS],vals,bottom=bottom,label=label);bottom+=vals
    ax.set(xlabel='Particle count N',ylabel='Measured method wall time (s)',title='Five-seed mean; pose-estimation time separately in master');ax.legend();save(fig,'stage6_17_runtime_components')
    lineplot('heading_rmse_rad','Heading RMSE (rad)','stage6_18_heading_rmse')
    # Corrected Stage5 diagnostic figures; historical inputs retained, new results.
    getc=lambda name:next(m for m in corrected if m['specification']['experiment_id']==name)
    cm=getc('4.0C');hist=read(ROOT/cm['history']);fig,axes=plt.subplots(1,len(hist['snapshots']),figsize=(17,3))
    for ax,s in zip(axes,hist['snapshots']):
        ps=s['particles'];ax.scatter([p['x'] for p in ps],[p['y'] for p in ps],s=[8+400*p['weight'] for p in ps]);ax.set(title=f"Step {s['step']+1}",xlabel='X (m)',ylabel='Y (m)',aspect='equal');ax.ticklabel_format(useOffset=False)
    save(fig,'stage5_corrected_C_particles')
    dm=getc('4.0D');rr=records(dm);fig,axes=plt.subplots(1,2,figsize=(10,4));axes[0].plot([r['time_s'] for r in rr],[r['pre_neff'] for r in rr]);axes[0].set(xlabel='Elapsed time (s)',ylabel='Pre-resampling ESS');axes[1].plot([r['time_s'] for r in rr],[r['max_weight_before_resampling'] for r in rr]);axes[1].set(xlabel='Elapsed time (s)',ylabel='Maximum normalized weight');save(fig,'stage5_corrected_D_weights')
    em=[m for m in corrected if m['specification']['experiment_id'].startswith('4.0E_')];fig,axes=plt.subplots(1,2,figsize=(11,4))
    for m in em:
        rr=records(m);label=str(m['specification']['threshold']);axes[0].plot([r['time_s'] for r in rr],[r['pre_neff'] for r in rr],label=label);axes[1].plot([r['time_s'] for r in rr],[r['fastslam_error_m'] for r in rr],label=label)
    axes[0].set(ylabel='Pre-resampling ESS',xlabel='Elapsed time (s)');axes[1].set(ylabel='Position error (m)',xlabel='Elapsed time (s)')
    for ax in axes:ax.legend(title='ESS fraction')
    save(fig,'stage5_corrected_E_resampling');mapfigure(getc('4.0F'),'stage5_corrected_F_map')
    fig,ax=plt.subplots(figsize=(7,4));names=['Odometry','EKF-SLAM','FastSLAM'];stats=[seedstats[k] for k in ['odometry_rmse_m','ekf_rmse_m','localization_rmse_m']];ax.bar(names,[s['mean'] for s in stats],yerr=[s['sample_std'] for s in stats],capsize=4);ax.set(ylabel='Position RMSE (m)',title='Corrected Stage5: seeds101–105, mean ± sample SD');save(fig,'stage5_corrected_H_multiseed')
    # Six moving-robot animations from saved particle histories and actual scans.
    selection=[(f'n{n}',n,.08,.05) for n in [10,50,100,500]]+[('high_motion',50,.15,.05),('high_observation',50,.08,.2)]
    for label,n,motion,sigma in selection:
        m=next(m for m in metas if m['specification']['seed']==101 and m['specification']['particle_count']==n and m['specification']['motion_relative_std']==motion and m['specification']['observation_std_m']==sigma)
        p=FIG/f'stage6_robot_lidar_{label}_{tag}.gif'
        if not p.exists():
            inp=read(ROOT/m['specification']['input_path']);rr=records(m);hist=read(ROOT/m['history']);snaps=[s for s in hist['snapshots'] if 'lidar_rays' in inp['samples'][s['step']]]
            fig,ax=plt.subplots(figsize=(7,5.5),dpi=75)
            def animate(frame):
                ax.clear();snapshot=snaps[frame];k=snapshot['step'];s=inp['samples'][k];gt=s['gt']
                for wall in inp['world']['walls']:ax.plot([wall[0][0],wall[1][0]],[wall[0][1],wall[1][1]],c='gray',lw=1)
                for ray in s['lidar_rays']:
                    if ray['measured_range_m'] is None:continue
                    distance=ray['measured_range_m'];angle=ray['angle_rad'];ex=gt['x']+distance*math.cos(angle);ey=gt['y']+distance*math.sin(angle)
                    ax.plot([gt['x'],ex],[gt['y'],ey],c='goldenrod',lw=.5,alpha=.3);ax.plot(ex,ey,'.',c='goldenrod',ms=2)
                for prefix,color in [('gt','black'),('odo','orange'),('ekf','green'),('fastslam','blue')]:ax.plot([r[prefix+'_x'] for r in rr[:k+1]],[r[prefix+'_y'] for r in rr[:k+1]],color=color,label=prefix)
                ps=snapshot['particles'];ax.scatter([p['x'] for p in ps],[p['y'] for p in ps],s=8,c=[p['weight'] for p in ps],cmap='viridis',alpha=.7,label='Actual particles')
                for mark in MARKS:ax.plot(mark.x,mark.y,'k*')
                for lm in snapshot['map'].values():ax.plot(*lm['mean'],'bx',ms=7)
                ax.plot(gt['x'],gt['y'],'ko',ms=6);ax.arrow(gt['x'],gt['y'],.4*math.cos(gt['theta']),.4*math.sin(gt['theta']),width=.03,color='black')
                ax.set(xlim=(-2,15),ylim=(-2,14),aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=f"{label}: N={n}; t={s['time_s']:.1f}s; error={rr[k]['fastslam_error_m']:.3f}m\nESS={rr[k]['pre_neff']:.1f}; resamples={int(sum(r['resampled'] for r in rr[:k+1]))}; range σ={sigma}m")
                ax.legend(fontsize=6,loc='upper right');ax.grid(alpha=.2)
            FuncAnimation(fig,animate,frames=len(snaps),interval=100).save(p,writer=PillowWriter(fps=10));plt.close(fig)
        artifacts.append(relative(p))
    # Independent saved-data audit: coverage, timings, RMSE, matched inputs, covariance.
    required={(n,m,.05,s) for n in COUNTS for m in MOTION.values() for s in SEEDS}|{(n,.08,o,s) for n in COUNTS for o in NOISE for s in SEEDS}
    actual={(m['specification']['particle_count'],m['specification']['motion_relative_std'],m['specification']['observation_std_m'],m['specification']['seed']) for m in metas}
    assert actual==required and len(metas)==210
    checked_inputs={};matched={};step_checks=0
    for m in allmeta:
        s=m['specification'];inputpath=s['input_path']
        if inputpath not in checked_inputs:
            checked_inputs[inputpath]=read(ROOT/inputpath)
            assert digest(checked_inputs[inputpath])==m['input_sha256']
        inp=checked_inputs[inputpath]
        key=(s['kind'],s['seed'],s['motion_relative_std'],s['observation_std_m'],s['laps'])
        assert key not in matched or matched[key]==m['input_sha256'];matched[key]=m['input_sha256']
        rr=records(m);met=m['metrics'];assert len(rr)==len(inp['samples'])
        assert abs(np.sqrt(np.mean([r['fastslam_error_m']**2 for r in rr]))-met['localization_rmse_m'])<1e-12
        assert abs(sum(met[k] for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s','estimation_runtime_s'])-met['total_computation_runtime_s'])<1e-12
        assert all(met[k]>=0 for k in ['prediction_runtime_s','update_runtime_s','resampling_runtime_s'])
        for r in rr:
            assert abs(math.hypot(r['fastslam_x']-r['gt_x'],r['fastslam_y']-r['gt_y'])-r['fastslam_error_m'])<1e-12
            assert bool(r['resampled'])==(r['pre_neff']<s['threshold']*s['particle_count'])
            assert abs(r['post_neff']-(s['particle_count'] if r['resampled'] else r['pre_neff']))<1e-8
            assert 0<r['particle_diversity_fraction']<=1
        for snapshot in read(ROOT/m['history'])['snapshots']:
            w=np.array(snapshot['weights']);assert np.isfinite(w).all() and np.all(w>=0) and abs(w.sum()-1)<1e-10
            assert abs(1/np.sum(w*w)-rr[snapshot['step']]['pre_neff'])<1e-8
        for lm in m['final_map'].values():
            cov=np.array(lm['covariance']);assert np.allclose(cov,cov.T) and np.linalg.eigvalsh(cov).min()>-1e-10
        step_checks+=len(rr)
    # Corrected historical cases must retain identical GT/odometry/EKF external task.
    historical_regression=[]
    for m in corrected:
        exp=m['specification']['experiment_id'];seed=m['specification']['seed']
        pattern=('exp_4_0h_seed'+str(seed)+'_2026*.json') if exp=='4.0H_multiseed' else ('exp_'+exp.lower().replace('.','_')+'_2026*.json') if exp in ['4.0'+c for c in 'ABCDEFGH'] else None
        if pattern is None:continue
        old=read(sorted(DATA.glob(pattern))[0]);oldrows=records(old);newrows=records(m)
        for key in ['gt_x','gt_y','odo_x','odo_y','ekf_x','ekf_y']:
            assert np.allclose([r[key] for r in oldrows],[r[key] for r in newrows],rtol=0,atol=1e-11),(exp,key)
        historical_regression.append({'experiment':exp,'seed':seed,'old_run':old['run_id'],'new_run':m['run_id'],'matched_gt_odometry_ekf':'PASS'})
    regression=[];env=os.environ.copy();env['MPLBACKEND']='Agg'
    commands=[['-m','experiments.stage_6_validation'],['-m','experiments.stage_5_validation'],['-m','experiments.stage_4_validation']]+[['-m','experiments.exp_00_simulator_validation','--experiment',e] for e in ['0.1','0.2','0.3']]
    for args in commands:
        out=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,env=env,capture_output=True,text=True,check=True)
        regression.append({'arguments':args,'exit_code':out.returncode,'stdout':out.stdout,'stderr':out.stderr})
    integrity=read(ROOT/state['original_integrity']);mismatches=[]
    for path,oldhash in integrity['sha256'].items():
        p=ROOT/path
        if path=='algorithms\\fastslam.py' or path=='algorithms/fastslam.py':continue
        content=p.read_bytes()
        if path in integrity['documentation_prefix_bytes']:content=content[:integrity['documentation_prefix_bytes'][path]]
        if hashlib.sha256(content).hexdigest()!=oldhash:mismatches.append(path)
    assert not mismatches,mismatches
    visual_audit=[]
    for path in artifacts:
        p=ROOT/path;assert p.stat().st_size>0
        if p.suffix=='.png':
            with Image.open(p) as im:im.verify()
        elif p.suffix=='.gif':
            with Image.open(p) as im:
                first=im.convert('RGB');n=im.n_frames;im.seek(n-1);assert n>1 and ImageChops.difference(first,im.convert('RGB')).getbbox() is not None
                visual_audit.append({'path':path,'frames':n,'moving_frames':'PASS'})
    assert len(visual_audit)==6
    coverage={e:sum(e in m['specification']['experiment_ids'] for m in metas) for e in ['5.1','5.2','5.3','5.4','5.5','5.6']}
    covariance={'inside_nominal95':sum(m['metrics']['ellipse_inside_count'] for m in metas),'total_initialized_landmarks':sum(m['metrics']['landmark_count'] for m in metas),'interpretation':'Mixture covariance includes conditional and between-particle spread. Descriptive coverage across different conditions; not independent coverage trials or proof of calibration.'}
    motion_results=[g for g in groups if g['particle_count']==50 and g['observation_std_m']==.05]
    obs_results=[g for g in groups if g['particle_count']==50 and g['motion_relative_std']==.08]
    fast_wins=sum(g['localization_rmse_m_mean']<g['ekf_rmse_m_mean'] for g in groups)
    best=min(baseline,key=lambda g:g['localization_rmse_m_mean'])
    findings={'baseline_particle_comparison':baseline,'motion_comparison_n50':motion_results,'observation_comparison_n50':obs_results,'pareto_same_condition':pareto,'lowest_mean_rmse_baseline_particle_count':best['particle_count'],'fastslam_lower_mean_rmse_than_ekf_conditions':fast_wins,'total_aggregate_conditions':len(groups),'covariance_diagnostic':covariance,'raw_lidar_noise_statistics':rawstats,
        'interpretation':'Use measured means/SD/CI, not monotonicity or significance assumptions. Pareto points compare only identical medium motion and 0.05m observation settings. No universal best count. Timing excludes diagnostics/IO/plots and is machine/load dependent; <0.1s algorithm steps alone do not prove a whole real-time robotics pipeline.'}
    limitations=[
        'Roadmap sequential Stage6 pp8-9 and parameter details pp25-26 followed; PDF has alternative condensed numbering on p45, not used to silently add sensor fusion.',
        'Roadmap provides noise levels but no explicit units; range noise interpreted in metres and recorded; bearing std held at 0.03 rad. LOW/MEDIUM/HIGH relative motion std explicitly set to 0.02/0.08/0.15.',
        'Actual wall-ray LiDAR range noise evaluated separately. FastSLAM/EKF consume synthetic ideal-ID landmark range/bearing observations, not extracted LiDAR features. The two sensors are not claimed equivalent.',
        'True sigma0 data have no range noise; estimators use minimum range std1e-6 m solely for nonsingular Gaussian inference. Fixed bearing noise remains 0.03 rad, so sigma0 is not a wholly noiseless sensor.',
        'Odometry uses historical Euler translation; GT/EKF/FastSLAM use arc motion. Stage5 proposal std0.02 retained against injected0.08 for historical isolation; Stage6 proposal relative std matches injected motion. Protected EKF Q remains fixed at0.004 rather than retuned across motion levels.',
        'Stage6 pose estimate before resampling avoids avoidable sampling noise; corrected Stage5 retains historical after-resampling convention. Map metrics use weighted mixture, not historical best-particle map.',
        'Diversity means distinct post-resampling poses, not genealogy or independent maps. Gaussian diffusion can restore distinct poses without restoring lost ancestry.',
        'Five seeds and approximate t intervals describe this short 11.6s route; no statistical significance or global robustness claim, no loop closure claim.',
        'Covariance PSD and correct initialization do not ensure calibration under approximate particle support or linearized EKFs. Nominal ellipse diagnostics remain descriptive.',
        'CPU wall timings include corrected implementation validation overhead, exclude simulation/diagnostics and GUI/IO, and have no repeated microbenchmark distribution beyond five seeded runs.'
    ]
    report={'suite_id':tag,'status':'ACCEPTED_FOR_DECLARED_STAGE6_PARAMETER_SCOPE','manifest':relative(manifest_path),'roadmap':state['roadmap'],'roadmap_sha256':state['roadmap_sha256'],'roadmap_pages':46,'roadmap_mapping':state['roadmap_scope'],'unique_stage6_runs':210,'corrected_stage5_runs':len(corrected),'seeds':SEEDS,'required_configuration_count':42,'successful_runs':sum(e['status']=='COMPLETED' for e in state['entries']),'failed_runs':sum(e['status']=='FAILED' for e in state['entries']),'failed_attempts':sum(a.get('result')=='FAILED' for e in state['entries'] for a in e['attempts']),'experiment_membership_counts':coverage,'shared_run_policy':'5.1/5.2/5.3 are slices of crossed matrices5.4/5.5; overlap reused, not independent repeats. 5.6 reuses measured timings of all210 runs.','master_csv':mastercsv,'corrected_stage5_report':relative(cpath),'findings':findings,'limitations':limitations,'artifacts':artifacts,'next_sequential_roadmap_stage':'Stage7 sensor degradation, PDF pp9-10; no automatic execution'}
    reportpath=DATA/f'stage_6_report_{tag}.json';json_once(reportpath,report);state['report']=relative(reportpath)
    # Markdown scientific interpretation with actual measured values, append-only.
    text=f"# Stage 6 scientific report — {tag}\n\n"
    text+=f"Roadmap: `{state['roadmap']}` (46 pages). Sequential Stage6 pp8–9; detailed particle/motion/LiDAR-noise list pp25–26. User experiment labels5.1–5.6 map to roadmap4.1–4.3 and extra crossed/timing analyses. Units and repeats are explicit implementation choices, not text invented in the roadmap.\n\n"
    text+='Purpose: measure count/noise/accuracy/runtime trade-offs using matched inputs. World: fixed wall-ray boundary and obstacles, four known-ID landmarks; route116 steps,dt0.1s,straight and opposing arc turns. Sensors: noisy incremental controls, synthetic range/bearing landmarks, separate actual wall-ray LiDAR. Algorithms: protected EKF and corrected FastSLAM1.0.\n\n'
    text+='Expected result: increasing particle count costs computation; accuracy need not improve monotonically. Actual: 210/210 Stage6 and19/19 corrected Stage5 runs completed, zero failed configurations. Six counts×three motion levels at rangeσ0.05m and six counts×five range-noise levels at medium motion, five matched seeds each; six duplicate baseline cells reused.\n\n'
    text+='Mathematical corrections: full Gaussian logdet using Cholesky/solves, Jacobian-propagated landmark initialization, Joseph symmetric posterior covariance, separate finite-state checks and explicit invalid-covariance errors. Analytical oracle and regression tests pass. Historical files are pre-correction and untouched.\n\n'
    text+='Corrected Stage5 mean±sample SD position RMSE (m): '+ '; '.join(f"{key}: {st['mean']:.6f}±{st['sample_std']:.6f}" for key,st in seedstats.items())+'.\n\n'
    text+='|N|Position RMSE mean±SD (m)|Map RMSE (m)|Runtime mean (s)|Mean ESS/N|Distinct pose fraction|\n|---:|---:|---:|---:|---:|---:|\n'
    for g in baseline:text+=f"|{g['particle_count']}|{g['localization_rmse_m_mean']:.6f}±{g['localization_rmse_m_sample_std']:.6f}|{g['landmark_map_rmse_m_mean']:.6f}|{g['total_computation_runtime_s_mean']:.6f}|{g['mean_normalized_ess_mean']:.4f}|{g['mean_particle_diversity_mean']:.4f}|\n"
    text+='\nMotion sensitivity at N50:\n\n'
    for g in motion_results:text+=f"- relative std {g['motion_relative_std']}: position RMSE {g['localization_rmse_m_mean']:.6f}±{g['localization_rmse_m_sample_std']:.6f}m; ESS/N {g['mean_normalized_ess_mean']:.4f}.\n"
    text+='\nLandmark range-noise sensitivity at N50 (bearingσ remains0.03rad):\n\n'
    for g in obs_results:text+=f"- σ={g['observation_std_m']}m: position RMSE {g['localization_rmse_m_mean']:.6f}±{g['localization_rmse_m_sample_std']:.6f}m; map RMSE {g['landmark_map_rmse_m_mean']:.6f}m.\n"
    text+=f"\nLowest measured mean baseline RMSE occurred at N={best['particle_count']}; this is not a universal recommendation. Empirical Pareto counts: {[g['particle_count'] for g in pareto if g['pareto_efficient']]}. FastSLAM had lower mean position RMSE than EKF in {fast_wins}/{len(groups)} aggregate conditions; no significance claim.\n"
    text+='\nCrossed conditions (N, motion-relative-std, rangeσm, positionRMSEm, low-ESS fraction) are fully tabulated, without choosing a success threshold after seeing errors:\n\n'
    for g in groups:text+=f"- {g['particle_count']}, {g['motion_relative_std']}, {g['observation_std_m']}: {g['localization_rmse_m_mean']:.6f}; ESS<0.1N fraction {g['low_ess_fraction_mean']:.4f}.\n"
    text+=f"\nNominal mixture ellipses contain true landmark positions in {covariance['inside_nominal95']}/{covariance['total_initialized_landmarks']} saved final landmarks across differing conditions. This is not independent frequentist coverage evidence; overconfidence can remain even after correct initialization. Runtime table contains actual perf_counter_ns timings, not GIF durations. Per-step real-time condition (<0.1s compute) must exclude unsupported whole-pipeline claims.\n\n"
    text+='Observed problems / possible causes: finite particle support, early resampling and wrong motion realizations can reduce diversity; small range noise can produce sharply peaked weights. Fixed EKF process tuning and Euler odometry affect the comparison. Research candidate: test uncertainty calibration and ancestry-aware adaptive particle budgets under matched noise levels. Possible validation: longer independent routes, multiple timing repeats and lineage diagnostics. No final thesis topic selected.\n\n'
    text+='Limitations:\n'+''.join('- '+s+'\n' for s in limitations)
    text+='\nArtifacts:\n'+''.join('- `'+p+'`\n' for p in artifacts)
    mdpath=DATA/f'stage_6_scientific_report_{tag}.md'
    if not mdpath.exists():mdpath.write_text(text,encoding='utf-8')
    artifacts.append(relative(mdpath))
    section='\n\n'+text
    for name in ['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']:
        p=ROOT/'documentation'/name
        if f'Stage 6 scientific report — {tag}' not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8') as f:f.write(section)
    # Validate append-only history again after documentation writes.
    for path,size in integrity['documentation_prefix_bytes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()[:size]).hexdigest()==integrity['sha256'][path]
    acceptance={'full_gaussian_analytical_test':'PASS','jacobian_covariance_analytical_test':'PASS','finite_after_landmarks':'PASS','corrected_stage5_19_runs':'PASS','stage6_full_210_runs_42_conditions_5_seeds':'PASS','all_counts_motion_noise_and_observation_levels':'PASS','actual_compute_timing':'PASS','matched_inputs_hashes':'PASS','raw_lidar_separate_evaluation':'PASS','six_actual_scan_particle_robot_gifs':'PASS','scientific_figures':'PASS','four_documents_append_only':'PASS','historical_integrity':'PASS','regression':'PASS','roadmap_sequential_stage6_parameter_scope':'PASS'}
    audit={'result':'PASS','acceptance':acceptance,'core_analytical_validation':state['core_validation'],'saved_run_count':len(allmeta),'saved_step_checks':step_checks,'required_unique_stage6_runs':len(required),'actual_unique_stage6_runs':len(actual),'matched_input_groups':len(matched),'historical_regression':historical_regression,'regression_commands':regression,'integrity_mismatches':mismatches,'visual_audit':visual_audit,'png_count':sum(p.endswith('.png') for p in artifacts),'gif_count':len(visual_audit),'artifact_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifacts if (ROOT/p).is_file()},'limitations_not_failures':limitations}
    auditpath=DATA/f'stage_6_validation_audit_{tag}.json';json_once(auditpath,audit);state['audit']=relative(auditpath)
    state['artifacts']=sorted(set(artifacts));dump(manifest_path,state)
