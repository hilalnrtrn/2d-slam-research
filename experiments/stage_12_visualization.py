"""22 recorded-data scientific figures and six real sensor-failure animations."""
import csv
import math
from pathlib import Path
import textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from experiments.stage_12_inputs import gzread
from experiments.stage_12_engine import STRATEGIES
from experiments.stage_10_engine import FIG

def history(a,strategy):
    path=next(e['csv'] for e in a['strategies'] if e['strategy']==strategy)
    with Path(path).open(encoding='utf-8') as f:return [{k:None if v=='' else float(v) for k,v in r.items()} for r in csv.DictReader(f)]
def generate(m,metas,stats):
    tag=m['id'];paths=[];cache={};colors=dict(encoder_counts='orange',fixed_EKF='blue',PF_fusion='green',gated_EKF='red',oracle_EKF='purple')
    def meta(name):return next(a for a in metas if a['scenario']['name']==name and a['seed']==101)
    def hist(name,strategy):
        key=(name,strategy)
        if key not in cache:cache[key]=history(meta(name),strategy)
        return cache[key]
    def save(fig,n):
        fig.tight_layout();p=FIG/f'stage12_{n:02d}_{tag}.png';fig.savefig(p,dpi=145);plt.close(fig);paths.append(str(p))
    def lines(n,name,title,key='position_error_m',strategies=None):
        fig,ax=plt.subplots(figsize=(10,4.6))
        for strategy in strategies or STRATEGIES:
            h=hist(name,strategy);ax.plot([r['time_s'] for r in h],[r[key] for r in h],color=colors[strategy],label=strategy,linewidth=1)
        for f in meta(name)['scenario']['faults']:
            if f['kind']=='failure':ax.axvspan(f['start_s'],f['end_s'],color='gray',alpha=.025)
        ax.set(xlabel='Time (s)',ylabel=key,title=title+f' | {name}, seed101');ax.grid(alpha=.2);ax.legend(fontsize=8,ncol=3);save(fig,n)
    def bars(n,title,names,key='position_rmse_m',strategies=None):
        strategies=strategies or STRATEGIES;fig,ax=plt.subplots(figsize=(max(10,len(names)*.52),5));x=np.arange(len(names));width=.8/len(strategies)
        for j,s in enumerate(strategies):
            g=[next(r for r in stats if r['scenario']==name and r['strategy']==s) for name in names]
            ax.bar(x+(j-(len(strategies)-1)/2)*width,[r[key+'_mean'] for r in g],width,yerr=[r[key+'_sample_std'] or 0 for r in g],label=s,color=colors[s],capsize=1)
        ax.set_xticks(x,names,rotation=55,ha='right');ax.set(ylabel=key,title=title+' | means±sample SD; deterministic count-pose metrics n1');ax.grid(axis='y',alpha=.2);ax.legend(fontsize=7,ncol=3);save(fig,n)
    # Architecture includes actual stored rates/counts, not fabricated performance.
    a=meta('clean');fig,ax=plt.subplots(figsize=(10,5));ax.axis('off')
    blocks=[(.05,.7,'Actual wheel shafts\ninteger counts10Hz'),(.05,.4,'Physical IMU50Hz\ngyro + body acceleration'),(.05,.1,'Known-ID landmarks5Hz\nRaw rays: separate diagnostics'),(.53,.7,'Fixed joint EKF\n'+str(a['sample_count'])+' output steps'),(.53,.4,'Observable NIS gate\nthresholds trained201–205'),(.53,.1,'Approximate cascaded PF\n50 particles, no raw rays')]
    for x,y,label in blocks:ax.text(x,y,label,bbox=dict(boxstyle='round',facecolor='lightblue',alpha=.5),fontsize=11,va='center')
    for y in [.7,.4,.1]:ax.annotate('',(.51,y),(.37,y),arrowprops=dict(arrowstyle='->'))
    ax.set_title('Executed Stage12 data flow | oracle labels confined to offline comparator');save(fig,1)
    a=meta('temporary_multi_recovery');fig,ax=plt.subplots(figsize=(10,5))
    for i,f in enumerate(a['scenario']['faults']):ax.plot([f['start_s'],f['end_s']],[i,i],linewidth=5,label=f['sensor']+':'+f['kind'])
    ax.set_yticks(range(len(a['scenario']['faults'])),[f['sensor']+':'+f['kind'] for f in a['scenario']['faults']]);ax.set(xlabel='Acquisition time (s)',title='Recorded failure timeline: normal→degradation→failure→restoration');ax.grid(axis='x',alpha=.3);save(fig,2)
    fig,ax=plt.subplots(figsize=(9,5));h=hist('clean','fixed_EKF');ax.plot([r['gt_x'] for r in h],[r['gt_y'] for r in h],'k',label='Actual GT')
    for s in STRATEGIES:
        h=hist('clean',s);ax.plot([r['x'] for r in h],[r['y'] for r in h],color=colors[s],label=s,linewidth=1)
    ax.set_aspect('equal');ax.set(xlabel='World x (m)',ylabel='World y (m)',title='Clean matched realization, seed101; oracle explicitly offline');ax.legend(fontsize=7);save(fig,3)
    for n,name,title in [(4,'slip_gyro_bias','Traction loss + gyro bias'),(5,'slip_landmark_dropout','Traction loss + landmark dropout'),(6,'slip_landmark_outliers','Traction loss + landmark outliers'),(7,'gyro_landmark_dropout','Gyro bias + landmark dropout'),(8,'gyro_landmark_outliers','Gyro bias + landmark outliers'),(9,'encoder_imu_failure','Encoder + IMU unavailable'),(10,'triple_failure','All localization sensors unavailable'),(11,'cascading','Sequential cascading faults')]:lines(n,name,title)
    fig,(ax,bx)=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for strategy in STRATEGIES:
        h=hist('temporary_multi_recovery',strategy);ts=[r['time_s'] for r in h];ax.plot(ts,[r['position_error_m'] for r in h],label=strategy,color=colors[strategy]);bx.plot(ts,[abs(r['heading_error_rad']) for r in h],color=colors[strategy])
    ax.axhline(.5,color='black',linestyle='--',label='Recovery position threshold');bx.axhline(.2,color='black',linestyle='--');ax.axvline(10,color='gray');bx.axvline(10,color='gray');ax.set(ylabel='Position error (m)',title='Recovery needs both errors below thresholds for1s, not just returning packets');bx.set(ylabel='Absolute heading error (rad)',xlabel='Time (s)');ax.legend(fontsize=7,ncol=3);save(fig,12)
    lines(13,'long_combined','112s combined degradation + restoration')
    names=[a['scenario']['name'] for a in metas if a['seed']==101];bars(14,'Position robustness across all26cases',names)
    bars(15,'Heading robustness',names,'heading_rmse_rad')
    bars(16,'Landmark map error: oracle is not deployable',['clean','slip_landmark_outliers','gyro_landmark_outliers','severe_combined','long_combined'],'landmark_map_rmse_m',STRATEGIES[1:])
    fig,ax=plt.subplots(figsize=(10,4.5))
    for name in ['clean','slip_landmark_outliers','severe_combined']:
        h=[r for r in hist(name,'PF_fusion') if r['landmark_packet_event']];ax.plot([r['time_s'] for r in h],[r['ess_pre'] for r in h],label=name)
    ax.axhline(25,color='black',linestyle='--');ax.set(xlabel='Time (s)',ylabel='ESS before resampling at accepted landmark packets /50',title='Update-time particle degeneracy; excludes uniform post-resampling plateaus');ax.legend();save(fig,17)
    bars(18,'Accepted-update NIS/dimension; PF front-end and joint EKF channel mixes differ',['clean','slip_gyro_bias','gyro_landmark_outliers','severe_combined'],'mean_NIS_per_dimension',STRATEGIES[1:])
    bars(19,'Fixed versus observable innovation gating',['clean','gyro_landmark_outliers','encoder_drift','severe_combined'],'position_rmse_m',['fixed_EKF','gated_EKF'])
    bars(20,'Offline label-informed exclusion versus deployable strategies',['slip_gyro_bias','slip_landmark_outliers','triple_failure','cascading','long_combined'],'position_rmse_m',['fixed_EKF','gated_EKF','oracle_EKF'])
    fig,ax=plt.subplots(figsize=(10,5))
    for j,strategy in enumerate(STRATEGIES):
        group=[next(e['metrics']['position_rmse_m'] for e in a['strategies'] if e['strategy']==strategy) for a in metas if a['scenario']['name']=='severe_combined'];ax.scatter([j]*len(group),group,color=colors[strategy]);r=next(r for r in stats if r['scenario']=='severe_combined' and r['strategy']==strategy);lo,hi=r['position_rmse_m_ci95_low'],r['position_rmse_m_ci95_high']
        if lo is not None:ax.errorbar(j,r['position_rmse_m_mean'],yerr=[[r['position_rmse_m_mean']-lo],[hi-r['position_rmse_m_mean']]],color='black',capsize=5)
    ax.set_xticks(range(5),STRATEGIES);ax.set(ylabel='Position RMSE (m)',title='Individual evaluation seeds101–105; Student-t4 mean CI where stochastic');save(fig,21)
    fig,ax=plt.subplots(figsize=(10,5))
    for name in ['clean','severe_combined','long_combined']:
        for strategy in STRATEGIES:
            r=next(r for r in stats if r['scenario']==name and r['strategy']==strategy);ax.scatter(r['runtime_s_mean'],r['position_rmse_m_mean'],color=colors[strategy]);ax.annotate(name+'/'+strategy,(r['runtime_s_mean'],r['position_rmse_m_mean']),fontsize=6)
    ax.set(xlabel='Measured estimator wall time (s)',ylabel='Position RMSE (m)',title='Accuracy/runtime on actual histories; no universal Pareto claim');ax.grid(alpha=.2);save(fig,22)
    for name in ['clean','slip_gyro_bias','slip_landmark_dropout','encoder_imu_failure','triple_failure','cascading']:
        a=meta(name);frames=gzread(a['frames']);indices=np.unique(np.linspace(0,len(frames)-1,min(32,len(frames))).astype(int));frames=[frames[i] for i in indices];hs={s:hist(name,s) for s in STRATEGIES};points=np.array([f['gt'][:2] for f in frames]+[f['strategies'][s]['pose'][:2] for f in frames for s in STRATEGIES]);bounds=(points[:,0].min()-1,points[:,0].max()+1,points[:,1].min()-1,points[:,1].max()+1)
        fig,(ax,info)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.4,1]})
        def update(i):
            ax.clear();info.clear();info.axis('off');f=frames[i];t=f['time_s'];index=round(t/.02)-1;p=f['gt'];ax.set(xlim=bounds[:2],ylim=bounds[2:],xlabel='World x (m)',ylabel='World y (m)',title=f'{name},seed101,t={t:.2f}s');ax.set_aspect('equal');ax.grid(alpha=.2)
            h=hs['fixed_EKF'];ax.plot([r['gt_x'] for r in h[:index+1]],[r['gt_y'] for r in h[:index+1]],'k',label='Actual GT')
            for strategy in STRATEGIES:
                h0=hs[strategy];ax.plot([r['x'] for r in h0[:index+1]],[r['y'] for r in h0[:index+1]],color=colors[strategy],label=strategy,linestyle=':' if strategy=='oracle_EKF' else '-',linewidth=1)
            ax.arrow(p[0],p[1],.35*math.cos(p[2]),.35*math.sin(p[2]),width=.06,color='black')
            q=f['strategies']['fixed_EKF']['pose'];ax.arrow(q[0],q[1],.3*math.cos(q[2]),.3*math.sin(q[2]),width=.04,color='blue')
            for xy in f['strategies']['fixed_EKF']['map'].values():ax.scatter(*xy,color='blue',marker='x')
            for e in f['delivered']:
                if e['sensor']=='landmark' and e['accepted']:
                    for z in e['value']:
                        angle=q[2]+z['bearing_rad'];ax.scatter(q[0]+z['range_m']*math.cos(angle),q[1]+z['range_m']*math.sin(angle),facecolors='none',edgecolors='orange',s=15)
            for packet in f['raw_lidar'] or []:
                origin=packet['sensor_pose_world']
                for ray in packet['rays']:
                    endpoint=ray['endpoint_world']
                    if endpoint:ax.plot([origin['x'],endpoint[0]],[origin['y'],endpoint[1]],color='gold',alpha=.12,linewidth=.5)
            active=[z['sensor']+':'+z['kind'] for z in a['scenario']['faults'] if z['start_s']<=t<z['end_s']];errors='\n'.join(f'{s}: {hs[s][index]["position_error_m"]:.3f}m / {hs[s][index]["heading_error_rad"]:.3f}rad' for s in STRATEGIES)
            info.text(.01,.98,f'Run {a["run_id"]}\n\nLive sensor status: {f["live"]}\n\nOffline fault timeline (NOT detector input):\n'+textwrap.fill(', '.join(active) or 'no active faults',48)+'\n\nPosition / heading errors:\n'+errors+'\n\nBlue crosses: estimated landmarks\nOrange circles: measurements projected\nat fixed-EKF pose for display only\nGold raw rays: diagnostic Track A only\nPurple oracle: OFFLINE true-label exclusion\nGated EKF receives no truth/fault labels',va='top',fontsize=7.5);ax.legend(fontsize=6)
            return []
        animation=FuncAnimation(fig,update,frames=len(frames),interval=120);p=FIG/f'stage12_robot_{name}_{tag}.gif';animation.save(p,writer=PillowWriter(fps=8));plt.close(fig);paths.append(str(p))
    return paths
