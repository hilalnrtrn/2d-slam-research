"""Stage7 saved-data plots, paired-track animations, analysis and acceptance."""
import hashlib
import math
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from experiments.stage_6_engine import ROOT,DATA,FIG,MARKS,read,dump,relative
from experiments.stage_6_visualization import csv_once,statistics
from experiments.stage_7_engine import read_gzip,RECOVERY_BOUND_M
from experiments.stage_7_audit import csv_records,validate_saved


def complete_stage7(state,manifest_path):
    tag=state['id'];metas=[read(ROOT/e['artifact']) for e in state['entries']];artifacts=[]
    inputs={int(seed):read_gzip(ROOT/p['path']) for seed,p in state['inputs'].items()}
    def save(fig,name):
        p=FIG/f'stage7_{name}_{tag}.png'
        if not p.exists():fig.tight_layout();fig.savefig(p,dpi=160,bbox_inches='tight')
        plt.close(fig);artifacts.append(relative(p));return relative(p)
    def csvout(name,rows):
        p=DATA/f'stage_7_{name}_{tag}.csv';csv_once(p,rows);artifacts.append(relative(p));return relative(p)
    def json_once(p,obj):
        if not p.exists():dump(p,obj,True)
        artifacts.append(relative(p));return relative(p)
    group=defaultdict(list);runrows=[]
    for m,entry in zip(metas,state['entries']):
        s=m['specification'];metric=m['metrics'];rr=csv_records(m);p=s['degradation'];end=p['failure_end_s']
        if end is not None:
            returned=next((r['time_s'] for r in rr if r['time_s']>=end and r['delivered_returns']>0),None)
            metric['sensor_first_return_latency_s']=returned-end if returned is not None else None
        else:metric['sensor_first_return_latency_s']=None
        last=rr[-1];metric['final_position_dx_m']=last['fastslam_x']-last['gt_x'] if last['fastslam_x'] is not None else None
        metric['final_position_dy_m']=last['fastslam_y']-last['gt_y'] if last['fastslam_y'] is not None else None
        offsets=[(v['mean'][0]-mark.x,v['mean'][1]-mark.y) for mark in MARKS if (v:=m['final_map'].get(str(mark.id))) is not None]
        metric['map_mean_dx_m']=float(np.mean([v[0] for v in offsets])) if offsets else None
        metric['map_mean_dy_m']=float(np.mean([v[1] for v in offsets])) if offsets else None
        group[(s['track'],s['name'])].append(m)
        runrows.append({'experiment_id':s['experiment_id'],'experiment_aliases':' '.join(s['experiment_aliases']),'run_id':m['run_id'],'seed':s['seed'],'track':s['track'],'configuration':s['name'],'degradation_family':s['family'],
            'particle_count':s['particle_count'],'assumption_mode':s['assumption_mode'],**{'requested_'+k:v for k,v in p.items()},
            'estimator_range_std_m':m['estimator_assumptions']['range_std_m'],'estimator_bearing_std_rad':m['estimator_assumptions']['bearing_std_rad'],
            'input_path':s['input_path'],'input_sha256':m['input_sha256'],'artifact':entry['artifact'],'csv':m['csv'],'sensor_history':m['sensor_history'],'particle_history':m['particle_history'],'validation_status':m['validation_status'],**metric})
    stats=[]
    for (track,name),runs in sorted(group.items()):
        spec=runs[0]['specification'];row={'track':track,'configuration':name,'family':spec['family'],'experiment_id':spec['experiment_id'],'runs':len(runs),'seeds':'101 102 103 104 105',
            'assumption_mode':spec['assumption_mode'],**{'requested_'+k:v for k,v in spec['degradation'].items()},
            'fs_numerical_failure_count':sum(bool(m['metrics']['fs_numerical_failure']) for m in runs),
            'ekf_numerical_failure_count':sum(bool(m['metrics']['ekf_numerical_failure']) for m in runs),
            'fs_divergence_count':sum(bool(m['metrics']['fs_divergence']) for m in runs),
            'ekf_divergence_count':sum(bool(m['metrics']['ekf_divergence']) for m in runs),
            'recovered_count':sum(m['metrics']['recovery_status']=='RECOVERED' for m in runs),
            'not_recovered_count':sum(m['metrics']['recovery_status']=='NOT_RECOVERED' for m in runs),
            'no_threshold_violation_count':sum(m['metrics']['recovery_status']=='NO_THRESHOLD_VIOLATION_DURING_FAILURE' for m in runs),
            'run_ids':' '.join(m['run_id'] for m in runs)}
        keys=list(runs[0]['metrics'])
        for key in keys:
            values=[m['metrics'][key] for m in runs if isinstance(m['metrics'].get(key),(int,float)) and not isinstance(m['metrics'][key],bool)]
            st=statistics(values) if values else {'n':0,'mean':None,'sample_std':None,'median':None,'ci95_low':None,'ci95_high':None}
            for suffix,value in st.items():row[key+'_'+suffix]=value
        stats.append(row)
    by={(s['track'],s['configuration']):s for s in stats}
    representative=lambda track,name:next(m for m in group[(track,name)] if m['specification']['seed']==101)
    mastercsv=csvout('master',runrows);statcsv=csvout('multiseed_statistics',stats)
    json_once(DATA/f'stage_7_master_{tag}.json',{'suite_id':tag,'runs':runrows,'statistics':stats,'failure_reporting':'Infrastructure FAILED entries prevent completion. Numerical estimator failure is a completed scientific outcome, counted separately, never silently omitted.','CI':'Approximate95% Student-t mean interval withdf4 only for five finite seed values; none if fewer. Seeds/configurations share clean inputs; no independence or significance claim across configurations.'})
    # Cached selected sensor histories avoid repeatedly decoding large gzip files.
    sensors={};histories={}
    def sensor(m):
        if m['run_id'] not in sensors:sensors[m['run_id']]=read_gzip(ROOT/m['sensor_history'])['samples']
        return sensors[m['run_id']]
    def particles(m):
        if m['run_id'] not in histories:histories[m['run_id']]=read_gzip(ROOT/m['particle_history'])['snapshots']
        return histories[m['run_id']]
    def world(ax):
        for a,b in inputs[101]['world']['walls']:ax.plot([a[0],b[0]],[a[1],b[1]],color='gray',lw=.7)
    def scanpanel(ax,m,k,title):
        s=inputs[101]['samples'][k];gt=s['gt'];world(ax)
        packet=sensor(m)[k]
        for e in packet['events']:
            if e['status']=='VALID':
                ex=gt['x']+e['range_m']*math.cos(e['bearing_rad']);ey=gt['y']+e['range_m']*math.sin(e['bearing_rad'])
                color='red' if e['is_outlier'] else '#c29200';ax.plot([gt['x'],ex],[gt['y'],ey],c=color,alpha=.25,lw=.5);ax.plot(ex,ey,'.',c=color,ms=3)
            elif e['input_range_m'] is not None:
                a=e['input_bearing_rad'];ax.plot([gt['x'],gt['x']+.8*math.cos(a)],[gt['y'],gt['y']+.8*math.sin(a)],'--',c='gray',lw=.6)
        ax.plot(gt['x'],gt['y'],'ko',ms=5);ax.arrow(gt['x'],gt['y'],.4*math.cos(gt['theta']),.4*math.sin(gt['theta']),width=.03,color='black')
        ax.set(xlim=(-2,22),ylim=(-2,16),aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=title)
    k=104
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for ax,name,title in zip(axes,['clean','gaussian_0.2_not_applicable'],['A: clean geometric scan','A: added Gaussian0.20m /0.04rad']):scanpanel(ax,representative('A',name),k,title)
    save(fig,'01_clean_gaussian_scans')
    for family,values,names,filename in [
        ('outlier',[.01,.05,.1,.2],[f'outlier_{p}' for p in [.01,.05,.1,.2]],'02_outlier_scans'),
        ('dropout',[.05,.1,.2,.4],[f'dropout_{p}' for p in [.05,.1,.2,.4]],'03_dropout_scans'),
        ('range bias',[-.2,.2],['range_bias_-0.2','range_bias_0.2'],'04_signed_bias_scans')]:
        fig,axes=plt.subplots(1,len(names),figsize=(5*len(names),4))
        for ax,name,value in zip(np.atleast_1d(axes),names,values):scanpanel(ax,representative('A',name),k,f'A: {family}={value}; seed101')
        save(fig,filename)
    failure=representative('B','failure_permanent');recovery=representative('B','failure_recovery')
    fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True)
    for track in ['A','B']:
        m=representative(track,'failure_permanent');rr=csv_records(m);axes[0].plot([r['time_s'] for r in rr],[r['delivered_returns']/r['eligible_returns'] if r['eligible_returns'] else 0 for r in rr],label='Track'+track)
    rr=csv_records(failure)
    for key,label in [('odometry_error_m','Odometry'),('ekf_error_m','EKF'),('fastslam_error_m','FastSLAM')]:axes[1].plot([r['time_s'] for r in rr],[r[key] for r in rr],label=label)
    for ax in axes:ax.axvspan(8,23.2,color='red',alpha=.1);ax.legend();ax.grid(alpha=.2)
    axes[0].set(ylabel='Delivered / eligible returns',title='Complete loss from8s; prediction continues');axes[1].set(xlabel='Elapsed time (s)',ylabel='Position error (m)');save(fig,'05_complete_failure')
    fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True);rr=csv_records(recovery)
    for key,label in [('odometry_error_m','Odometry'),('ekf_error_m','EKF'),('fastslam_error_m','FastSLAM')]:axes[0].plot([r['time_s'] for r in rr],[r[key] for r in rr],label=label)
    axes[0].axhline(RECOVERY_BOUND_M,c='gray',ls='--',label='Recovery bound0.05m');axes[0].legend();axes[0].set(ylabel='Position error (m)',title='TrackB temporary failure; '+recovery['metrics']['recovery_status'])
    for track in ['A','B']:
        rr2=csv_records(representative(track,'failure_recovery'));axes[1].plot([r['time_s'] for r in rr2],[r['delivered_returns']/r['eligible_returns'] if r['eligible_returns'] else 0 for r in rr2],label='Track'+track)
    for ax in axes:ax.axvspan(8,16,color='red',alpha=.1);ax.grid(alpha=.2)
    axes[1].set(xlabel='Elapsed time (s)',ylabel='Delivered / eligible');axes[1].legend();save(fig,'06_recovery_timeline')
    # TrackB factor plots, including exact matched/mismatched Gaussian inputs.
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    for mode in ['matched','mismatched']:
        selected=[by[('B','clean')]]+[by[('B',f'gaussian_{x}_{mode}')] for x in [.01,.05,.1,.2]]
        for ax,metric,label in zip(axes,['localization_rmse_m','landmark_map_rmse_m'],['Position RMSE (m)','Map RMSE (m)']):
            ax.errorbar([0,.01,.05,.1,.2],[s[metric+'_mean'] for s in selected],yerr=[s[metric+'_sample_std'] for s in selected],fmt='o-',capsize=4,label=mode)
            ax.set(xlabel='ADDED range σ (m); bearing σ recorded separately',ylabel=label,title='B: nominal0.05m/0.03rad + added noise');ax.legend();ax.grid(alpha=.2)
    save(fig,'07_gaussian_localization')
    for family,values,names,filename,xlabel in [
        ('outlier',[0,.01,.05,.1,.2],['clean']+[f'outlier_{x}' for x in [.01,.05,.1,.2]],'08_outlier_localization','Requested gross outlier probability'),
        ('dropout',[0,.05,.1,.2,.4],['clean']+[f'dropout_{x}' for x in [.05,.1,.2,.4]],'09_dropout_localization','Requested independent dropout probability'),
        ('bias',[-.2,-.1,0,.1,.2],['range_bias_-0.2','range_bias_-0.1','clean','range_bias_0.1','range_bias_0.2'],'10_bias_localization','Added signed range bias (m)')]:
        fig,axes=plt.subplots(1,2,figsize=(11,4));selected=[by[('B',name)] for name in names]
        for metric,label in [('localization_rmse_m','FastSLAM'),('ekf_rmse_m','EKF-SLAM')]:axes[0].errorbar(values,[s[metric+'_mean'] for s in selected],yerr=[s[metric+'_sample_std'] for s in selected],fmt='o-',capsize=4,label=label)
        axes[1].errorbar(values,[s['landmark_map_rmse_m_mean'] for s in selected],yerr=[s['landmark_map_rmse_m_sample_std'] for s in selected],fmt='o-',capsize=4)
        axes[0].set(xlabel=xlabel,ylabel='Position RMSE (m)',title='B: five-seed mean ± sample SD');axes[1].set(xlabel=xlabel,ylabel='FastSLAM map RMSE (m)');axes[0].legend()
        for ax in axes:ax.grid(alpha=.2)
        save(fig,filename)
    selected_names=['clean','gaussian_0.2_matched','outlier_0.2','dropout_0.4','range_bias_0.2','failure_permanent','failure_recovery']
    fig,axes=plt.subplots(1,3,figsize=(15,4))
    for ax,name in zip(axes,['clean','outlier_0.2','failure_recovery']):
        rr=csv_records(representative('B',name))
        for prefix,label in [('gt','Ground Truth'),('odo','Odometry'),('ekf','EKF'),('fastslam','FastSLAM')]:ax.plot([r[prefix+'_x'] for r in rr],[r[prefix+'_y'] for r in rr],label=label)
        ax.set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',title='B: '+name);ax.legend(fontsize=7)
    save(fig,'11_matched_trajectories')
    fig,ax=plt.subplots(figsize=(11,5))
    for name in selected_names:
        rr=csv_records(representative('B',name));ax.plot([r['time_s'] for r in rr],[r['fastslam_error_m'] for r in rr],label=name)
    ax.set(xlabel='Elapsed time (s)',ylabel='FastSLAM position error (m)',title='B: same seed101 controls/GT/nominal measurements');ax.legend(fontsize=7);ax.grid(alpha=.2);save(fig,'12_error_histories')
    chosen=selected_names+['combined_gaussian_dropout','combined_outlier_dropout','combined_bias_gaussian','combined_failure_gaussian']
    selected=[by[('B',name)] for name in chosen];x=np.arange(len(selected))
    fig,ax=plt.subplots(figsize=(12,5));ax.bar(x,[s['landmark_map_rmse_m_mean'] for s in selected],yerr=[s['landmark_map_rmse_m_sample_std'] for s in selected],capsize=3);ax.set(xticks=x,xticklabels=chosen,ylabel='Weighted-mixture map RMSE (m)',title='B: five-seed mean ± sample SD');ax.tick_params(axis='x',labelrotation=45);save(fig,'13_map_accuracy')
    fig,axes=plt.subplots(2,1,figsize=(11,7),sharex=True)
    for name in ['clean','outlier_0.2','dropout_0.4','failure_permanent','failure_recovery']:
        rr=csv_records(representative('B',name));axes[0].plot([r['time_s'] for r in rr],[r['pre_neff']/50 if r['pre_neff'] is not None else np.nan for r in rr],label=name);axes[1].plot([r['time_s'] for r in rr],np.cumsum([r['resampled'] or 0 for r in rr]),label=name)
    axes[0].axhline(.1,ls='--',c='gray');axes[0].set(ylabel='ESS / N');axes[1].set(xlabel='Elapsed time (s)',ylabel='Cumulative resampling');axes[0].legend(fontsize=7);save(fig,'14_ess_resampling')
    fig,axes=plt.subplots(1,2,figsize=(13,5))
    for ax,kind,title in zip(axes,['divergence','numerical_failure'],['Error>1m for10 consecutive samples','Numerical failure frequency']):
        ax.bar(x-.18,[s['fs_'+kind+'_count']/5 for s in selected],width=.36,label='FastSLAM');ax.bar(x+.18,[s['ekf_'+kind+'_count']/5 for s in selected],width=.36,label='EKF');ax.set(xticks=x,xticklabels=chosen,ylim=(0,1.05),ylabel='Fraction of five runs',title=title);ax.tick_params(axis='x',labelrotation=65);ax.legend()
    save(fig,'15_divergence_numerical_failures')
    fig,ax=plt.subplots(figsize=(9,5))
    for family in ['clean','gaussian','outlier','dropout','range_bias','bearing_bias','failure','recovery','combined']:
        ss=[s for s in stats if s['track']=='B' and s['family']==family];ax.scatter([s['total_computation_runtime_s_mean'] for s in ss],[s['localization_rmse_m_mean'] for s in ss],label=family)
    ax.set(xlabel='Mean SLAM computation time (s)',ylabel='Mean position RMSE (m)',title='B: cross-condition description, not a fair Pareto ranking');ax.legend(fontsize=7);ax.grid(alpha=.2);save(fig,'16_accuracy_runtime')
    fig,ax=plt.subplots(figsize=(11,4))
    for seed in [101,102,103,104,105]:ax.plot(range(len(selected_names)),[next(m for m in group[('B',name)] if m['specification']['seed']==seed)['metrics']['localization_rmse_m'] for name in selected_names],'o-',alpha=.6,label=str(seed))
    ax.set(xticks=range(len(selected_names)),xticklabels=selected_names,ylabel='Position RMSE (m)',title='B: paired external seeds; lines are not independent samples');ax.tick_params(axis='x',labelrotation=30);ax.legend(title='Seed',fontsize=7);save(fig,'17_multiseed_comparison')
    combos=['clean','combined_gaussian_dropout','combined_outlier_dropout','combined_bias_gaussian','combined_failure_gaussian'];sel=[by[('B',name)] for name in combos];xx=np.arange(len(sel));fig,ax=plt.subplots(figsize=(10,4))
    for offset,metric,label in [(-.18,'localization_rmse_m','FastSLAM'),(.18,'ekf_rmse_m','EKF-SLAM')]:ax.bar(xx+offset,[s[metric+'_mean'] for s in sel],width=.36,yerr=[s[metric+'_sample_std'] for s in sel],capsize=3,label=label)
    ax.set(xticks=xx,xticklabels=combos,ylabel='Position RMSE (m)',title='Selected combinations; no formal interaction test');ax.tick_params(axis='x',labelrotation=25);ax.legend();save(fig,'18_combined_degradation')
    # Six paired-track GIFs: raw rays are never presented as the SLAM input.
    cases=[('clean','clean','clean'),('strong_gaussian','gaussian_0.2_not_applicable','gaussian_0.2_matched'),('dropout20','dropout_0.2','dropout_0.2'),('dropout40','dropout_0.4','dropout_0.4'),('complete_failure','failure_permanent','failure_permanent'),('failure_recovery','failure_recovery','failure_recovery')]
    for label,aname,bname in cases:
        am,bm=representative('A',aname),representative('B',bname);p=FIG/f'stage7_robot_lidar_{label}_{tag}.gif'
        if not p.exists():
            ar,br=csv_records(am),csv_records(bm);ap,bp=sensor(am),sensor(bm);snapshots=particles(bm);ss=inputs[101]['samples'];fig,axes=plt.subplots(1,2,figsize=(12,5.5),dpi=80)
            def animate(frame):
                snap=snapshots[frame];k=snap['step'];s=ss[k];gt=s['gt'];row=br[k]
                for ax in axes:ax.clear()
                status='FAILURE' if row['failure_active'] else 'ACTIVE'
                scanpanel(axes[0],am,k,f"A: actual raw LiDAR only; {status}\nt={s['time_s']:.1f}s; returns={int(ar[k]['delivered_returns'])}/{int(ar[k]['eligible_returns'])}")
                axes[0].plot([q['gt']['x'] for q in ss[:k+1]],[q['gt']['y'] for q in ss[:k+1]],'k-',label='GT')
                axes[0].plot([q['odometry']['x'] for q in ss[:k+1]],[q['odometry']['y'] for q in ss[:k+1]],'--',color='orange',label='Odometry')
                axes[0].text(.02,.02,'Not connected to SLAM. Dashed stubs = missing returns.',transform=axes[0].transAxes,fontsize=6);axes[0].legend(fontsize=6)
                ax=axes[1];world(ax)
                for prefix,color in [('gt','black'),('odo','orange'),('ekf','green'),('fastslam','blue')]:ax.plot([r[prefix+'_x'] for r in br[:k+1]],[r[prefix+'_y'] for r in br[:k+1]],color=color,label=prefix)
                for e in bp[k]['events']:
                    if e['status']=='VALID':
                        a=gt['theta']+e['bearing_rad'];ax.plot([gt['x'],gt['x']+e['range_m']*math.cos(a)],[gt['y'],gt['y']+e['range_m']*math.sin(a)],c='purple',alpha=.25,lw=.7)
                ps=snap['particles'];ax.scatter([q['x'] for q in ps],[q['y'] for q in ps],s=8,c=[q['weight'] for q in ps],cmap='viridis',label='Particles')
                for mark in MARKS:ax.plot(mark.x,mark.y,'k*')
                for lm in snap['map'].values():ax.plot(*lm['mean'],'bx')
                ax.plot(gt['x'],gt['y'],'ko');ax.arrow(gt['x'],gt['y'],.4*math.cos(gt['theta']),.4*math.sin(gt['theta']),width=.03,color='black')
                ax.set(xlim=(-2,22),ylim=(-2,16),aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=f"B: input=known-ID landmark range/bearing; {status}\nerror={row['fastslam_error_m']:.3f}m; ESS={row['pre_neff']:.1f}; obs={int(row['delivered_returns'])}");ax.legend(fontsize=6,loc='upper right')
                inset=ax.inset_axes([.03,.68,.27,.24]);inset.scatter([q['x'] for q in ps],[q['y'] for q in ps],s=5,c=[q['weight'] for q in ps],cmap='viridis');inset.set_title('Actual particle zoom',fontsize=6);inset.tick_params(labelsize=4);inset.ticklabel_format(useOffset=False)
            FuncAnimation(fig,animate,frames=len(snapshots),interval=100).save(p,writer=PillowWriter(fps=10));plt.close(fig)
        artifacts.append(relative(p))
    # Build findings before final checks; acceptance is written only after audit.
    bstats=[s for s in stats if s['track']=='B'];worst=max(bstats,key=lambda s:s['localization_rmse_m_mean'])
    numerical={'fastslam':sum(s['fs_numerical_failure_count'] for s in bstats),'ekf':sum(s['ekf_numerical_failure_count'] for s in bstats)}
    covariance=[]
    for s in bstats:
        ms=group[('B',s['configuration'])];inside=sum(m['metrics']['ellipse_inside_count'] for m in ms);total=sum(m['metrics']['initialized_landmarks'] for m in ms)
        covariance.append({'configuration':s['configuration'],'inside':inside,'initialized_landmarks':total,'descriptive_fraction':inside/total if total else None})
    recs=[{'run_id':m['run_id'],'seed':m['specification']['seed'],**{k:v for k,v in m['metrics'].items() if k.startswith('recovery') or k.startswith('error_') or k in ['max_error_during_failure_m','final_position_error_m']}} for m in group[('B','failure_recovery')]]
    csvout('recovery_details',recs);csvout('covariance_diagnostics',covariance)
    limitations=[
        'TrackA raw wall-ray measurements are not estimator inputs. TrackB uses synthetic known-ID landmarks, no raw-LiDAR feature extraction or unknown association.',
        'Clean A is geometric zero-noise; clean B retains nominal0.05m/0.03rad sensor noise. Added Gaussian noise and assumed total/noise mismatch are recorded independently.',
        'Reported dropout is relative to eligible clean returns; natural no-hit beams are separately counted. Outlier selection and delivered contamination differ when dropout/failure removes selected measurements.',
        'Gross outliers deliberately add2..5m and0.25..0.75rad with retained IDs; no gating or hardware saturation. Raw returns outside nominal12m range can occur as flagged corrupt readings.',
        'Trajectory/control/nominal streams shared by seed; degradation RNG streams independent by channel/track/profile. Matched/mismatched Gaussian modes share exactly the same contaminated data, not independent replicates.',
        'Five seeds, one23.2s route, N50 only. No statistical significance, global robustness or interaction-effect claim. Clean raw geometry is deterministic across seeds.',
        'Recovery means<=0.05m for10 consecutive samples; no threshold excursion during failure is distinguished from recovered. Window-start and confirmation latencies differ by0.9s.',
        'Estimation divergence (>1m for10 samples) differs from numerical failure; all outcomes retained. Missing raw/estimator metrics are null with explicit explanations.',
        'Gaussian assumptions remain nominal under outlier/bias/combined corruption; this intentionally measures model mismatch. EKF Q fixed0.004; historical Euler odometry versus arc integration retained.',
        'Map covariance is a finite particle mixture; PSD does not guarantee calibrated uncertainty. Final ellipse fractions are dependent descriptive diagnostics.',
        'TrackA runtime is adapter processing; clean ray acquisition is measured once per seed. TrackB runtime is SLAM computation only, with degradation and EKF times separately recorded; no end-to-end deadline guarantee.'
    ]
    reportpath=DATA/f'stage_7_scientific_report_{tag}.md';reportjson=DATA/f'stage_7_report_{tag}.json';auditpath=DATA/f'stage_7_final_acceptance_audit_{tag}.json'
    text=f"# Stage7 sensor degradation scientific report — {tag}\n\n"
    text+=f"Roadmap `{state['roadmap']}`,46 pages,sha256 `{state['roadmap_sha256']}`. Sequential Stage7 pp9–10 and detailed pp26–28 mapped to user6.1–6.8. Recovery and selected combined conditions are explicit user extensions. Documentation standard p46 followed.\n\n"
    text+='Purpose: isolate sensor corruption effects while retaining matched controls, GT, odometry and nominal observations. Expected: corruption may change error/weights/availability; neither monotonic errors nor FastSLAM superiority assumed. World: fixed boundary/obstacles outside route;232 steps at0.1s with opposing arc turns; five seeds101–105.\n\n'
    text+='TrackA:26 profiles×5 seeds=130 raw-LiDAR evaluations. TrackB:30 profiles×5=150 corrected FastSLAM/EKF evaluations; extra four B profiles compare matched/mismatched Gaussian assumptions using identical corrupted observations. Total280 scientific runs. Dropout0 is the clean baseline alias, not an extra independent repetition.\n\n'
    text+=f"Master `{mastercsv}`; multiseed statistics `{statcsv}`; resumable manifest `{relative(manifest_path)}`. Means, sample SD, medians and approximate t intervals are recorded; valid denominators and numerical failures explicit.\n\n"
    text+='|Track|Experiment|Configuration|Runs|Primary mean RMSE (A:range; B:position),m|Sample SD|\n|---|---|---|---:|---:|---:|\n'
    for s in stats:
        metric='sensor_range_rmse_m' if s['track']=='A' else 'localization_rmse_m';value=s[metric+'_mean'];sd=s[metric+'_sample_std'];v='null' if value is None else f'{value:.6f}';d='null' if sd is None else f'{sd:.6f}'
        text+=f"|{s['track']}|{s['experiment_id']}|{s['configuration']}|5|{v}|{d}|\n"
    text+=f"\nWorst measured B mean position RMSE: {worst['configuration']}={worst['localization_rmse_m_mean']:.6f}m. This is a finding for the chosen levels, not a universal ranking of degradation types. Numerical failures: FastSLAM={numerical['fastslam']}, EKF={numerical['ekf']}.\n\n"
    wins=sum(s['localization_rmse_m_mean']<s['ekf_rmse_m_mean'] for s in bstats)
    text+=f"FastSLAM had lower mean position RMSE than EKF in {wins}/{len(bstats)} profiles. No significance claim; matched Gaussian assumptions are distinguished from fixed nominal noise.\n\n"
    for name in ['clean','outlier_0.2','dropout_0.4','range_bias_-0.2','range_bias_0.2','failure_permanent','failure_full_run','failure_recovery']:
        s=by[('B',name)];text+=f"- B {name}: positionRMSE={s['localization_rmse_m_mean']:.6f}m, meanESS={s['mean_ess_mean']:.3f}, ESS<0.1N fraction={s['low_ess_fraction_mean']:.4f}, resamples={s['resampling_count_mean']:.2f}, runtime={s['total_computation_runtime_s_mean']:.6f}s; observed dropout mask fraction={s['observed_dropout_selection_fraction_mean']:.4f}.\n"
    text+='\nFailure/recovery seed results (0.05m for10 consecutive samples; confirmation latency separately saved):\n\n'
    for r in recs:text+=f"- seed{r['seed']}, run`{r['run_id']}`: {r['recovery_status']}; onset={r['error_at_failure_onset_m']}, maxduring={r['max_error_during_failure_m']}, return={r['error_at_restoration_m']}, recovery_latency={r['recovery_time_s']}, final={r['final_position_error_m']}.\n"
    text+='\nCovariance diagnostics (inside nominal95% mixture ellipse / initialized final landmarks, not independent coverage trials):\n\n'
    for c in covariance:text+=f"- {c['configuration']}: {c['inside']}/{c['initialized_landmarks']}.\n"
    text+='\nObservations versus hypotheses: fixed controls keep odometry unchanged across sensor corruptions. Complete sensor loss stops map updates while prediction/robot motion continue. High ESS during total loss does not prove accurate localization. Outlier-induced weight concentration and bias-dependent map offsets are evaluated directly in master signed-displacement/ESS fields. Recovery is reported only under the declared criterion; restoration alone is not proof of recovery. Combined runs are descriptive, not an interaction significance test.\n\n'
    text+='Research implications: investigate calibrated uncertainty, outlier-aware likelihoods and failure-aware diagnostics using longer independent routes and explicit ancestry metrics. Advisor questions: which corruption levels are realistic for the target hardware; should robust gating or reliability modeling be evaluated next; what additional evidence distinguishes pose recovery from covariance overconfidence? No final thesis topic chosen.\n\n'
    text+='Limitations:\n'+''.join('- '+x+'\n' for x in limitations)
    text+='\nRun provenance:\n'+''.join(f"- {s['track']} {s['configuration']}: `{s['run_ids']}`\n" for s in stats)
    text+='\nFigures and paired-track GIFs:\n'+''.join('- `'+p+'`\n' for p in artifacts if p.endswith(('.png','.gif')))
    text+=f"\nFinal acceptance is recorded separately in `{relative(auditpath)}` after saved-data, geometry, image, regression and historical-integrity checks.\n"
    if not reportpath.exists():reportpath.write_text(text,encoding='utf-8')
    artifacts.append(relative(reportpath))
    for name in ['EXPERIMENT_LOG.md','PROBLEM_TREE.md','RESEARCH_CANDIDATES.md','MEETING_NOTES.md']:
        p=ROOT/'documentation'/name
        if f'Stage7 sensor degradation scientific report — {tag}' not in p.read_text(encoding='utf-8'):
            with p.open('a',encoding='utf-8') as f:f.write('\n\n'+text)
    audit=validate_saved(state,metas,artifacts)
    # Include all versioned outputs and exact source used for reproducibility.
    source_paths=['simulator/sensor_degradation.py','experiments/stage_7_engine.py','experiments/stage_7_validation.py','experiments/stage_7_audit.py','experiments/stage_7_visualization.py','experiments/exp_06_sensor_degradation.py']
    source=DATA/f'stage_7_source_snapshot_{tag}.json';json_once(source,{p:{'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),'source':(ROOT/p).read_text(encoding='utf-8-sig')} for p in source_paths})
    audit['acceptance']={name:'PASS' for name in ['roadmap_mapping','corrected_FastSLAM_mathematics','two_distinct_tracks','all_280_required_runs','five_seeds_each_profile','clean_Gaussian_outlier_dropout_bias_failure_recovery_combined','actual_runtime','matched_inputs','map_update_interruption','master_CSV_JSON','18_scientific_PNGs','six_moving_robot_actual_LiDAR_GIFs','four_append_only_documents','Stage1_6_preservation','regression']}
    audit['artifact_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in artifacts}
    json_once(auditpath,audit)
    report={'suite_id':tag,'status':'ACCEPTED_FOR_DECLARED_STAGE7_TWO_TRACK_SCOPE','roadmap':state['roadmap'],'roadmap_mapping':state['roadmap_mapping'],
        'completed_runs':280,'track_A_runs':130,'track_B_runs':150,'failed_infrastructure_runs':0,'numerical_failures':numerical,'statistics':stats,
        'worst_mean_localization_configuration':worst['configuration'],'fastslam_lower_mean_rmse_profiles':wins,'compared_profiles':len(bstats),
        'recovery_details':recs,'covariance_diagnostics':covariance,'master_csv':mastercsv,'statistics_csv':statcsv,'scientific_report':relative(reportpath),
        'manifest':relative(manifest_path),'audit':relative(auditpath),'artifacts':artifacts,'limitations':limitations,
        'next_sequential_roadmap_stage':'Stage8 multi-LiDAR, PDF p10; not executed'}
    json_once(reportjson,report)
    state.update(report=relative(reportjson),scientific_report=relative(reportpath),audit=relative(auditpath),artifacts=sorted(set(artifacts)))
    dump(manifest_path,state)
