"""Twenty scientific figures and six explicitly separated two-track GIFs."""
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from matplotlib.patches import Wedge
from simulator.multi_lidar import LidarUnit
from experiments.stage_6_engine import ROOT,FIG,MARKS
from experiments.stage_7_engine import read_gzip
from experiments.stage_8_audit import records
from experiments.stage_8_engine import configurations


def create_visuals(state,metas,stats):
    tag=state['id'];artifacts=[];by={(s['track'],s['configuration']):s for s in stats}
    inputs={int(seed):read_gzip(ROOT/x['path']) for seed,x in state['inputs'].items()}
    rep=lambda track,name:next(m for m in metas if m['specification']['track']==track and m['specification']['name']==name and m['specification']['seed']==101)
    cache={}
    def history(m):
        if m['run_id'] not in cache:cache[m['run_id']]=read_gzip(ROOT/m['history'])
        return cache[m['run_id']]
    colors=['#1476b8','#e37920','#249348','#a33c9b']
    def color(sid):return colors[{'front':0,'rear':1,'left':2,'right':3,'front_a':0,'front_b':1,'co_a':0,'co_b':1}.get(sid,0)]
    def save(fig,name):
        p=FIG/f'stage8_{name}_{tag}.png'
        if not p.exists():fig.tight_layout();fig.savefig(p,dpi=160,bbox_inches='tight')
        plt.close(fig);artifacts.append(str(p.relative_to(ROOT)))
    def mounts(ax,frame,robot,zoom=False):
        for packet in frame['packets']:
            sid=packet['sensor_id'];pose=packet['sensor_pose_world'];c=color(sid) if packet['active'] else 'gray'
            ax.plot(pose['x'],pose['y'],'o',c=c,ms=5,label=sid+(' OFF' if not packet['active'] else ''))
            ax.arrow(pose['x'],pose['y'],.35*math.cos(pose['theta']),.35*math.sin(pose['theta']),width=.012,color=c)
            fov=packet.get('fov_rad',next(u['fov_rad'] for u in frame.get('units',[]) if u['sensor_id']==sid) if frame.get('units') else math.pi)
            ax.add_patch(Wedge((pose['x'],pose['y']),.65,math.degrees(pose['theta']-fov/2),math.degrees(pose['theta']+fov/2),facecolor=c,alpha=.10,edgecolor=c))
        ax.plot(robot['x'],robot['y'],'kx',ms=7)
        if zoom:ax.set(xlim=(robot['x']-1.2,robot['x']+1.2),ylim=(robot['y']-1.2,robot['y']+1.2),aspect='equal')
    def scan(ax,m,frame,title):
        k=frame['step'];robot=inputs[101]['samples'][k]['gt']
        for a,b in inputs[101]['world']['walls']:ax.plot([a[0],b[0]],[a[1],b[1]],c='gray',lw=.7)
        for p in frame['packets']:
            c=color(p['sensor_id']);origin=p['sensor_pose_world']
            for ray in p['rays']:
                if ray['status']=='VALID':
                    endpoint=ray['endpoint_world'];ax.plot([origin['x'],endpoint[0]],[origin['y'],endpoint[1]],c=c,alpha=.25,lw=.5);ax.plot(*endpoint,'.',c=c,ms=2)
        mounts(ax,frame,robot);ax.set(xlim=(-3,23),ylim=(-3,17),aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=title)
    for number,name in [(1,'single_front'),(2,'dual_front_rear'),(3,'triple_distributed')]:
        m=rep('A',name);frame=history(m)['frames'][0];fig,axes=plt.subplots(1,2,figsize=(11,4));mounts(axes[0],frame,inputs[101]['samples'][0]['gt'],True);axes[0].legend(fontsize=7);axes[0].set(title='Actual physical mounts / directional FOV schematic',xlabel='X (m)',ylabel='Y (m)');scan(axes[1],m,frame,'A: actual independent ray casts');save(fig,f'{number:02d}_{name}_geometry')
    names=['placement_center','single_front','placement_forward075','placement_yaw45'];fig,axes=plt.subplots(1,4,figsize=(15,4))
    for ax,name in zip(axes,names):mounts(ax,history(rep('A',name))['frames'][0],inputs[101]['samples'][0]['gt'],True);ax.set(title=name,xlabel='X (m)',ylabel='Y (m)');ax.legend(fontsize=6)
    save(fig,'04_mounting_offsets')
    names=['single_fov90','single_front','single_fov270','single_fov360','dual_overlap','dual_nonoverlap','triple_distributed','dual_fov360'];xx=np.arange(len(names));fig,ax=plt.subplots(figsize=(11,4))
    ax.bar(xx-.18,[rep('A',n)['specification']['nominal_fov_sum_deg'] for n in names],width=.36,label='Sum of sensor FOVs');ax.bar(xx+.18,[by[('A',n)]['mean_active_angular_coverage_deg_mean'] for n in names],width=.36,label='Actual directional union')
    ax.set(xticks=xx,xticklabels=names,ylabel='Degrees',title='Continuous FOV coverage is distinct from sampled beam directions');ax.tick_params(axis='x',labelrotation=25);ax.legend();save(fig,'05_combined_fov')
    fig,axes=plt.subplots(1,3,figsize=(15,4))
    for ax,name in zip(axes,['overlap_colocated','dual_overlap','overlap_adjacent']):
        m=rep('A',name);frame=next(f for f in history(m)['frames'] if f['step']==104);scan(ax,m,frame,name+f"\nshared-return fraction={frame['coverage']['cross_sensor_redundant_return_fraction']:.2f}")
    save(fig,'06_overlap_regions')
    m=rep('A','triple_distributed');frame=next(f for f in history(m)['frames'] if f['step']==104);fig,ax=plt.subplots(figsize=(8,6));scan(ax,m,frame,f"A: identity-preserving concatenation; unique wall bins={frame['coverage']['wall_bins_count']}");ax.legend(fontsize=7);save(fig,'07_raw_scan_aggregation')
    allnames=[c['name'] for c in configurations()]
    fig,ax=plt.subplots(figsize=(14,5));ss=[by[('A',n)] for n in allnames];ax.bar(range(len(ss)),[s['valid_return_fraction_mean'] for s in ss],yerr=[s['valid_return_fraction_sample_std'] for s in ss],capsize=2);ax.set(xticks=range(len(ss)),xticklabels=allnames,ylabel='Valid / configured raw beams',title='A: five-seed mean ± sample SD');ax.tick_params(axis='x',labelrotation=75);save(fig,'08_valid_return_fraction')
    base=['single_front','dual_front_rear','triple_distributed'];budget=['budget_single360','budget_dual','budget_triple']
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    for ax,metric,label in zip(axes,['mean_wall_bin_fraction','mean_accurate_wall_bin_fraction'],['Clean-hit wall-bin coverage','Accurate endpoint wall-bin coverage']):
        for names,title in [(base,'61 beams per sensor'),(budget,'120 total beams,360deg union')]:
            ss=[by[('A',n)] for n in names];ax.errorbar([1,2,3],[s[metric+'_mean'] for s in ss],yerr=[s[metric+'_sample_std'] for s in ss],fmt='o-',capsize=3,label=title)
        ax.set(xlabel='Sensor count',ylabel='Fraction of0.25m world wall bins',title=label);ax.legend(fontsize=7);ax.grid(alpha=.2)
    save(fig,'09_sensor_count_coverage')
    for number,metric,ylabel in [(10,'localization_rmse_m','Position RMSE (m)'),(11,'landmark_map_rmse_m','Weighted-mixture map RMSE (m)')]:
        fig,ax=plt.subplots(figsize=(8,4))
        for names,label in [(base,'61 beams per unit; different FOVs'),(budget,'120 raw beams;360deg union')]:
            ss=[by[('B',n)] for n in names];ax.errorbar([1,2,3],[s[metric+'_mean'] for s in ss],yerr=[s[metric+'_sample_std'] for s in ss],fmt='o-',capsize=4,label=label)
        ax.set(xlabel='Sensor count',ylabel=ylabel,title='B: five-seed mean ± sample SD; native landmark count is recorded');ax.legend(fontsize=7);ax.grid(alpha=.2);save(fig,f'{number:02d}_sensor_count_'+('localization' if number==10 else 'map'))
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,track,metric,title in [(axes[0],'A','raycast_runtime_s','A: actual ray casting'),(axes[1],'A','aggregation_runtime_s','A: identity-preserving aggregation'),(axes[2],'B','total_computation_runtime_s','B: SLAM methods only')]:
        for names,label in [(base,'61 beams/unit'),(budget,'120 total raw beams')]:
            ss=[by[(track,n)] for n in names];ax.errorbar([1,2,3],[s[metric+'_mean'] for s in ss],yerr=[s[metric+'_sample_std'] for s in ss],fmt='o-',capsize=3,label=label)
        ax.set(xlabel='Sensor count',ylabel='Measured wall time (s)',title=title);ax.legend(fontsize=6)
    save(fig,'12_sensor_count_runtime')
    for filename,names,title in [('13_fov_sensitivity',['single_fov90','single_front','single_fov270','single_fov360'],'Single sensor:90/180/270/360deg,61 beams'),('14_placement_sensitivity',['placement_center','single_front','placement_forward075','placement_yaw45'],'Single sensor mounting position/yaw sensitivity'),('15_one_sensor_failure',['triple_front_left_right','fault_front_disabled','triple_distributed','fault_distributed_disabled'],'Healthy and one disabled unit; overlap matters')]:
        fig,axes=plt.subplots(1,2,figsize=(12,4));xx=np.arange(len(names))
        for ax,track,metric,ylabel in [(axes[0],'A','mean_wall_bin_fraction','Mean wall-bin coverage'),(axes[1],'B','localization_rmse_m','Position RMSE (m)')]:
            ss=[by[(track,n)] for n in names];ax.bar(xx,[s[metric+'_mean'] for s in ss],yerr=[s[metric+'_sample_std'] for s in ss],capsize=3);ax.set(xticks=xx,xticklabels=names,ylabel=ylabel,title=title);ax.tick_params(axis='x',labelrotation=25)
        save(fig,filename)
    faultnames=['triple_front_left_right','fault_gaussian_nominal','fault_gaussian_matched','fault_bias','fault_outliers','fault_dropout','fault_outliers_excluded'];fig,ax=plt.subplots(figsize=(12,5));xx=np.arange(len(faultnames))
    for offset,metric,label in [(-.18,'localization_rmse_m','Native FastSLAM adapter'),(.18,'ekf_rmse_m','Native EKF adapter')]:
        ss=[by[('B',n)] for n in faultnames];ax.bar(xx+offset,[s[metric+'_mean'] for s in ss],width=.36,yerr=[s[metric+'_sample_std'] for s in ss],capsize=3,label=label)
    ax.set(xticks=xx,xticklabels=faultnames,ylabel='Position RMSE (m)',title='One front unit degraded; others unchanged. Exclusion is supplied, not detected.');ax.tick_params(axis='x',labelrotation=30);ax.legend();save(fig,'16_faulty_sensor_comparison')
    temp=rep('B','fault_temporary');rr=records(temp);fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for key,label in [('odometry_error_m','Odometry'),('ekf_error_m','Native EKF'),('fastslam_error_m','Native FastSLAM')]:axes[0].plot([r['time_s'] for r in rr],[r[key] for r in rr],label=label)
    axes[0].axhline(.05,c='gray',ls='--');axes[0].set(ylabel='Position error (m)',title='Front outage8<=t<16; left/right remain active');axes[0].legend()
    for sid in ['front','left','right']:axes[1].plot([r['time_s'] for r in rr],[int(r['sensor_counts'][sid]['active']) for r in rr],label=sid)
    for ax in axes:ax.axvspan(8,16,color='red',alpha=.1);ax.grid(alpha=.2)
    axes[1].set(xlabel='Elapsed time (s)',ylabel='Sensor availability');axes[1].legend();save(fig,'17_temporary_failure_recovery')
    fig,axes=plt.subplots(2,1,figsize=(11,6),sharex=True)
    for name in base+['fault_outliers','fault_outliers_excluded']:
        rr=records(rep('B',name));axes[0].plot([r['time_s'] for r in rr],[r['pre_neff']/50 for r in rr],label=name);axes[1].plot([r['time_s'] for r in rr],np.cumsum([r['resampled'] for r in rr]),label=name)
    axes[0].set(ylabel='ESS/N');axes[1].set(xlabel='Elapsed time (s)',ylabel='Cumulative resampling');axes[0].legend(fontsize=7);save(fig,'18_ess_resampling')
    selected=base+budget+['fault_front_disabled'];xx=np.arange(len(selected));fig,ax=plt.subplots(figsize=(11,5))
    for offset,metric,label in [(-.15,'localization_rmse_m','Native FastSLAM'),(.15,'ekf_rmse_m','Native EKF')]:
        ss=[by[('B',n)] for n in selected];ax.errorbar(xx+offset,[s[metric+'_mean'] for s in ss],yerr=[(s[metric+'_ci95_high']-s[metric+'_ci95_low'])/2 for s in ss],fmt='o',capsize=4,label=label)
    ax.set(xticks=xx,xticklabels=selected,ylabel='Position RMSE (m)',title='Five matched seeds, approximate95% t mean intervals');ax.tick_params(axis='x',labelrotation=25);ax.legend();save(fig,'19_multiseed_uncertainty')
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    healthy=[s for s in stats if s['track']=='B' and not s['configuration'].startswith('fault')]
    for s in healthy:
        name=s['configuration'];a=by[('A',name)];axes[0].scatter(a['raycast_runtime_s_mean'],a['mean_accurate_wall_bin_fraction_mean']);axes[1].scatter(s['total_computation_runtime_s_mean'],s['localization_rmse_m_mean'])
        if name in budget:
            axes[0].annotate(name,(a['raycast_runtime_s_mean'],a['mean_accurate_wall_bin_fraction_mean']),fontsize=6);axes[1].annotate(name,(s['total_computation_runtime_s_mean'],s['localization_rmse_m_mean']),fontsize=6)
    axes[0].set(xlabel='A raycast time (s)',ylabel='A accurate wall-bin coverage',title='Raw geometry/cost');axes[1].set(xlabel='B SLAM method time (s)',ylabel='B position RMSE (m)',title='Native-known-ID accuracy/cost; different observation counts');save(fig,'20_accuracy_cost_tradeoff')
    # Six actual, paired A/B histories. Raw rays never feed the estimator.
    for name in ['single_front','dual_front_rear','triple_distributed','dual_overlap','fault_front_disabled','fault_temporary']:
        am,bm=rep('A',name),rep('B',name);p=FIG/f'stage8_robot_lidar_{name}_{tag}.gif'
        if not p.exists():
            afr=history(am)['frames'];bframes={f['step']:f for f in history(bm)['frames']};ar,br=records(am),records(bm);samples=inputs[101]['samples'];fig,axes=plt.subplots(1,2,figsize=(12,5.5),dpi=80)
            def animate(index):
                frame=afr[index];k=frame['step'];bframe=bframes[k];robot=samples[k]['gt']
                for ax in axes:ax.clear()
                scan(axes[0],am,frame,f"A: raw mounted LiDAR ONLY; t={ar[k]['time_s']:.1f}s\nactive={int(ar[k]['sensor_count']-ar[k]['failed_sensor_count'])}; FOV union={ar[k]['active_union_fov_deg']:.0f}deg; wall bins={ar[k]['wall_bin_fraction']:.3f}")
                axes[0].plot([r['gt_x'] for r in ar[:k+1]],[r['gt_y'] for r in ar[:k+1]],'k-',lw=1)
                axes[0].text(.01,.02,'Raw rays are not SLAM inputs. Colors identify physical sensors.',transform=axes[0].transAxes,fontsize=6)
                mountzoom=axes[0].inset_axes([.02,.70,.25,.25]);mounts(mountzoom,frame,robot,True);mountzoom.set_title('Actual mounting geometry',fontsize=6);mountzoom.tick_params(labelsize=4)
                ax=axes[1]
                for a,b in inputs[101]['world']['walls']:ax.plot([a[0],b[0]],[a[1],b[1]],c='gray',lw=.6)
                for prefix,c in [('gt','black'),('odo','orange'),('ekf','green'),('fastslam','blue')]:ax.plot([r[prefix+'_x'] for r in br[:k+1]],[r[prefix+'_y'] for r in br[:k+1]],color=c,label=prefix)
                for packet in bframe['packets']:
                    origin=packet['sensor_pose_world'];c=color(packet['sensor_id'])
                    for e in packet['observations']:
                        if e['status']=='VALID':
                            angle=origin['theta']+e['bearing_rad'];ax.plot([origin['x'],origin['x']+e['range_m']*math.cos(angle)],[origin['y'],origin['y']+e['range_m']*math.sin(angle)],c=c,alpha=.25,lw=.7)
                for mark in MARKS:ax.plot(mark.x,mark.y,'k*')
                for lm in bframe['map'].values():ax.plot(*lm['mean'],'bx')
                ps=bframe['particles'];ax.scatter([x['x'] for x in ps],[x['y'] for x in ps],s=6,c=[x['weight'] for x in ps],cmap='viridis')
                mounts(ax,frame,robot);ax.set(xlim=(-3,23),ylim=(-3,17),aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=f"B: native sensor-frame known-ID landmarks\nerror={br[k]['fastslam_error_m']:.3f}m; ESS={br[k]['pre_neff']:.1f}; obs={int(br[k]['fused_measurements'])}")
                ax.arrow(robot['x'],robot['y'],.4*math.cos(robot['theta']),.4*math.sin(robot['theta']),width=.03,color='black');ax.legend(fontsize=6,loc='upper right')
                inset=ax.inset_axes([.02,.70,.25,.25]);inset.scatter([x['x'] for x in ps],[x['y'] for x in ps],s=5,c=[x['weight'] for x in ps],cmap='viridis');inset.set_title('Actual particle zoom',fontsize=6);inset.tick_params(labelsize=4);inset.ticklabel_format(useOffset=False)
            FuncAnimation(fig,animate,frames=len(afr),interval=100).save(p,writer=PillowWriter(fps=10));plt.close(fig)
        artifacts.append(str(p.relative_to(ROOT)))
    return artifacts


def complete_stage8(state,manifest_path):
    from experiments.stage_8_reporting import complete_report
    complete_report(state,manifest_path,create_visuals)
