"""Twenty-four actual-record figures and six geometry-aware robot GIFs."""
import csv
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from collections import OrderedDict
from experiments.stage_12_inputs import gzread
from experiments.stage_13_engine import STRATEGIES
from experiments.stage_10_engine import FIG

COLORS=dict(encoder_counts='orange',fixed_EKF='blue',PF_fusion='green',gated_EKF='red')
def history(a,strategy):
    path=next(e['csv']for e in a['strategies']if e['strategy']==strategy)
    with Path(path).open(encoding='utf-8')as f:return [{k:None if v==''else float(v)for k,v in r.items()}for r in csv.DictReader(f)]
def draw_world(ax,env):
    for a,b in env['walls']:ax.plot([a[0],b[0]],[a[1],b[1]],color='black',linewidth=.8)
    for x0,y0,x1,y1 in env['rectangles']:ax.fill([x0,x1,x1,x0],[y0,y0,y1,y1],color='gray',alpha=.2)
def generate(m,design,metas,stats,post_stats):
    tag=m['id'];out=[];cache=OrderedDict();envs={e['name']:e for e in design['environments']}
    def meta(env,tr='straight',mode='moderate',condition='clean'):
        return next(a for a in metas if a['seed']==101 and all(a['case'][k]==v for k,v in [('environment',env),('trajectory',tr),('landmark_mode',mode),('condition',condition)]))
    def hist(env,strategy,tr='straight',mode='moderate',condition='clean'):
        key=(env,strategy,tr,mode,condition)
        if key not in cache:
            cache[key]=history(meta(env,tr,mode,condition),strategy)
            if len(cache)>32:cache.popitem(last=False)
        return cache[key]
    def group(env,strategy,tr='straight',mode='moderate',condition='clean'):
        return next(r for r in stats if all(r[k]==v for k,v in [('environment',env),('strategy',strategy),('trajectory',tr),('landmark_mode',mode),('condition',condition)]))
    def save(fig,n):
        fig.tight_layout();p=FIG/f'stage13_{n:02d}_{tag}.png';fig.savefig(p,dpi=145,bbox_inches='tight');plt.close(fig);out.append(str(p))
    def trajectory_plot(n,env,tr,title,condition='clean'):
        a=meta(env,tr,condition=condition);fig,ax=plt.subplots(figsize=(9,6));draw_world(ax,envs[env]);h=hist(env,'fixed_EKF',tr,condition=condition);ax.plot([r['gt_x']for r in h],[r['gt_y']for r in h],'k',linewidth=2,label='Actual feasible GT')
        for s in STRATEGIES:
            h=hist(env,s,tr,condition=condition);ax.plot([r['x']for r in h],[r['y']for r in h],label=s,color=COLORS[s],linewidth=1)
        points=a['case']['landmark_spec']['landmarks'];ax.scatter([p['x']for p in points],[p['y']for p in points],marker='*',s=30,color='purple',label='Synthetic known-ID landmarks')
        ax.set_aspect('equal');ax.set(xlabel='World x (m)',ylabel='World y (m)',title=title+' | feasible variant, seed101');ax.legend(fontsize=7,ncol=2);save(fig,n)
    fig,axs=plt.subplots(3,3,figsize=(14,11))
    for ax,(name,env)in zip(axs.flat,envs.items()):
        draw_world(ax,env);h=hist(name,'encoder_counts','corridor_traversal');ax.plot([r['gt_x']for r in h],[r['gt_y']for r in h],color='blue');ax.set_aspect('equal');ax.set_title(name);ax.set(xlim=(0,14),ylim=(0,12))
    fig.suptitle('Actual environment catalog and certified feasible GT routes; disc radius0.12m');save(fig,1)
    families=list(dict.fromkeys(r['trajectory']for r in stats if r['environment']=='open_sparse'and r['condition']=='clean'and r['landmark_mode']=='moderate'))
    fig,axs=plt.subplots(4,4,figsize=(13,12))
    for ax,tr in zip(axs.flat,families):
        h=hist('open_sparse','encoder_counts',tr);ax.plot([r['gt_x']for r in h],[r['gt_y']for r in h]);ax.set_aspect('equal');ax.set_title(tr,fontsize=9)
    for ax in axs.flat[len(families):]:ax.axis('off')
    fig.suptitle('Thirteen executed trajectory families; random route deterministic and collision certified');save(fig,2)
    for i,name in enumerate(envs):trajectory_plot(3+i,name,'corridor_traversal',name+' localization')
    fig,axs=plt.subplots(3,3,figsize=(14,11));modes=['sparse','moderate','dense'];xs=np.arange(3)
    for ax,env in zip(axs.flat,envs):
        for j,s in enumerate(['fixed_EKF','PF_fusion','gated_EKF']):
            g=[group(env,s,mode=mode)for mode in modes];ax.bar(xs+(j-1)*.25,[r['position_rmse_m_mean']for r in g],.25,yerr=[r['position_rmse_m_sample_std']or 0 for r in g],color=COLORS[s],label=s,capsize=1)
        ax.set_xticks(xs,['4','12','24']);ax.set_title(env);ax.set(xlabel='Nested landmark count',ylabel='Position RMSE (m)')
    axs.flat[0].legend(fontsize=6);fig.suptitle('Landmark density: common-ID noise and physical trajectory matched, mean±SD');save(fig,12)
    fig,axs=plt.subplots(1,3,figsize=(16,5));modes=['sparse','moderate','dense','asymmetric','weak_repetitive','limited_visibility','temporary_missing']
    for ax,env in zip(axs,['open_sparse','narrow_corridor','multiple_rooms']):
        for s in ['fixed_EKF','PF_fusion','gated_EKF']:ax.plot(range(7),[group(env,s,mode=x)['position_rmse_m_mean']for x in modes],marker='o',color=COLORS[s],label=s)
        ax.set_xticks(range(7),modes,rotation=60,ha='right');ax.set_title(env);ax.set_ylabel('Position RMSE (m)');ax.grid(alpha=.2)
    axs[0].legend(fontsize=7);fig.suptitle('Visibility/distribution conditions; known IDs never removed or confused');save(fig,13)
    def bars(n,title,items,select):
        fig,ax=plt.subplots(figsize=(max(10,len(items)*.7),5));x=np.arange(len(items));width=.8/len(STRATEGIES)
        for j,s in enumerate(STRATEGIES):
            g=[select(item,s)for item in items];ax.bar(x+(j-1.5)*width,[r['position_rmse_m_mean']for r in g],width,yerr=[r['position_rmse_m_sample_std']or 0 for r in g],label=s,color=COLORS[s],capsize=1)
        ax.set_xticks(x,items,rotation=45,ha='right');ax.set(ylabel='Position RMSE (m)',title=title+' | mean±sampleSD');ax.legend(fontsize=7);ax.grid(axis='y',alpha=.2);save(fig,n)
    bars(14,'Trajectory families in the same open world; durations differ',families,lambda tr,s:group('open_sparse',s,tr))
    trajectory_plot(15,'open_sparse','figure_eight','Figure-eight: reobservations of known IDs, no loop detector')
    fig,ax=plt.subplots(figsize=(10,5))
    for s in STRATEGIES:
        h=hist('open_sparse',s,'long_mixed',condition='temporary_multi_recovery');ax.plot([r['time_s']for r in h],[r['position_error_m']for r in h],color=COLORS[s],label=s)
    ax.axvspan(5,10,color='gray',alpha=.15);ax.set(xlabel='Time (s)',ylabel='Position error (m)',title='112s mixed route, exact Stage12 temporary multi-fault schedule, seed101');ax.legend();save(fig,16)
    returns=['circle','square','figure_eight','return_to_start','revisit'];fig,ax=plt.subplots(figsize=(10,5));x=np.arange(len(returns))
    for j,s in enumerate(STRATEGIES):ax.bar(x+(j-1.5)*.2,[group('open_sparse',s,tr)['return_to_start_error_m_mean']for tr in returns],.2,label=s,color=COLORS[s])
    ax.set_xticks(x,returns);ax.set(ylabel='Estimated final distance from known start (m)',title='Actual GT returns verified; no explicit loop-closure detection');ax.legend(fontsize=7);save(fig,17)
    bars(18,'Symmetric wheel slip on matched straight routes across worlds',list(envs),lambda env,s:group(env,s,condition='symmetric_slip'))
    bars(19,'Stage12 multi-fault transfer on feasible112s variants',list(envs),lambda env,s:group(env,s,'long_mixed',condition='temporary_multi_recovery'))
    fig,(ax,bx)=plt.subplots(2,1,figsize=(12,8));x=np.arange(9)
    for j,s in enumerate(['fixed_EKF','gated_EKF']):ax.bar(x+(j-.5)*.3,[group(env,s,'long_mixed',condition='triple_failure')['position_rmse_m_mean']for env in envs],.3,label=s,color=COLORS[s])
    values=[]
    for env in envs:
        vals=[r['healthy_post_restore_landmark_rejection_fraction']for r in post_stats if r['environment']==env and r['condition']=='triple_failure'and r['healthy_post_restore_landmark_rejection_fraction']is not None]
        values.append(float(np.mean(vals))if vals else float('nan'))
    bx.bar(x,values,color='red');ax.set_xticks(x,list(envs),rotation=25,ha='right');bx.set_xticks(x,list(envs),rotation=25,ha='right');ax.set(ylabel='Position RMSE (m)',title='Fixed vs frozen NIS gate after triple outage');bx.set(ylabel='Healthy landmark rejection fraction',ylim=(0,1),title='Post-restoration gate decisions, not fault labels at runtime');ax.legend();save(fig,20)
    bars(21,'EKF versus approximate PF: exactly matched straight commands',list(envs),lambda env,s:group(env,s))
    fig,(ax,bx)=plt.subplots(1,2,figsize=(14,5))
    for j,s in enumerate(['fixed_EKF','gated_EKF']):
        g=[group(env,s,'long_mixed',condition='triple_failure')for env in envs];ax.bar(x+(j-.5)*.3,[r['final_pose_inside95_mean']for r in g],.3,label=s,color=COLORS[s]);bx.bar(x+(j-.5)*.3,[r['mean_NIS_per_dimension_mean']for r in g],.3,label=s,color=COLORS[s])
    for plot in [ax,bx]:plot.set_xticks(x,list(envs),rotation=45,ha='right')
    ax.set(ylabel='Final pose inside nominal95%ellipse /5',ylim=(0,1),title='Descriptive covariance coverage');bx.set(ylabel='Accepted NIS/dimension',title='Gated NIS is selection-biased, not calibration proof');ax.legend();save(fig,22)
    fig,ax=plt.subplots(figsize=(10,5))
    for mode in ['sparse','moderate','dense']:
        h=[r for r in hist('open_sparse','PF_fusion',mode=mode)if r['landmark_packet_event']];ax.plot([r['time_s']for r in h],[r['ess_pre']for r in h],label=mode)
    ax.axhline(25,color='black',linestyle='--');ax.set(xlabel='Time (s)',ylabel='Pre-resample ESS at accepted landmark packets /50',title='Actual update-time particle degeneracy, seed101');ax.legend();save(fig,23)
    fig,ax=plt.subplots(figsize=(11,5))
    for env in envs:
        for s in STRATEGIES:
            r=group(env,s);ax.scatter(r['runtime_s_mean'],r['position_rmse_m_mean'],color=COLORS[s]);ax.annotate(env,(r['runtime_s_mean'],r['position_rmse_m_mean']),fontsize=6)
    for s in STRATEGIES:ax.scatter([],[],color=COLORS[s],label=s)
    ax.set(xlabel='Measured method wall time (s)',ylabel='Position RMSE (m)',xscale='log',yscale='log',title='Matched straight-route accuracy/runtime; frozen parameters');ax.legend(fontsize=7);ax.grid(alpha=.2);save(fig,24)
    selections=[('open_sparse','corridor_traversal','clean'),('narrow_corridor','corridor_traversal','clean'),('L_corridor','corridor_traversal','clean'),('multiple_rooms','corridor_traversal','clean'),('symmetric','corridor_traversal','clean'),('open_sparse','long_mixed','temporary_multi_recovery')]
    for env,tr,condition in selections:
        a=meta(env,tr,condition=condition);frames=gzread(a['frames']);frames=[frames[i]for i in np.unique(np.linspace(0,len(frames)-1,min(32,len(frames))).astype(int))];hs={s:hist(env,s,tr,condition=condition)for s in STRATEGIES};fig,(ax,info)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.4,1]})
        points=np.array([f['gt'][:2]for f in frames]+[f['strategies'][s]['pose'][:2]for f in frames for s in STRATEGIES]);bounds=(min(-.2,points[:,0].min()-.5),max(14.2,points[:,0].max()+.5),min(-.2,points[:,1].min()-.5),max(12.2,points[:,1].max()+.5))
        def update(i):
            ax.clear();info.clear();info.axis('off');f=frames[i];t=f['time_s'];index=round(t/.02)-1;draw_world(ax,envs[env]);ax.set(xlim=bounds[:2],ylim=bounds[2:],xlabel='World x (m)',ylabel='World y (m)',title=f'{env}/{tr}/{condition},t={t:.2f}s');ax.set_aspect('equal')
            h=hs['fixed_EKF'];ax.plot([r['gt_x']for r in h[:index+1]],[r['gt_y']for r in h[:index+1]],'k',label='Actual certified GT')
            for s in STRATEGIES:
                hh=hs[s];ax.plot([r['x']for r in hh[:index+1]],[r['y']for r in hh[:index+1]],color=COLORS[s],label=s,linewidth=1)
            p=f['gt'];ax.arrow(p[0],p[1],.25*math.cos(p[2]),.25*math.sin(p[2]),width=.06,color='black')
            for z in a['case']['landmark_spec']['landmarks']:ax.scatter(z['x'],z['y'],marker='*',color='purple',s=15)
            for packet in f['raw_lidar']or[]:
                origin=packet['sensor_pose_world']
                for ray in packet['rays']:
                    endpoint=ray['endpoint_world']
                    if endpoint:ax.plot([origin['x'],endpoint[0]],[origin['y'],endpoint[1]],color='gold',alpha=.18,linewidth=.5)
            fault=', '.join(z['sensor']+':'+z['kind']for z in a['scenario']['faults']if z['start_s']<=t<z['end_s'])or'no active faults';errors='\n'.join(f'{s}: {hs[s][index]["position_error_m"]:.3f}m / {hs[s][index]["heading_error_rad"]:.3f}rad'for s in STRATEGIES)
            info.text(.01,.98,f'Run {a["run_id"]}\n\nSensor liveness: {f["live"]}\n\nPosition / heading errors:\n{errors}\n\nOffline failure status:\n{fault}\n\nPurple stars: synthetic known-ID points\nGold beams: actual raw diagnostic rays\nWalls certify actual motion only.\nNo raw-feature SLAM / loop detector.\nFrozen Stage12 gate, no environment tuning.',va='top',fontsize=7.5);ax.legend(fontsize=6)
            return []
        anim=FuncAnimation(fig,update,frames=len(frames),interval=120);p=FIG/f'stage13_robot_{env}_{tr}_{condition}_{tag}.gif';anim.save(p,writer=PillowWriter(fps=8));plt.close(fig);out.append(str(p))
    return out
