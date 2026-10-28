"""Actual encoder, shaft/contact histories and post-run scientific rendering."""
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from matplotlib.patches import Circle
from simulator.environment import Environment
from simulator.lidar import Lidar
from simulator.robot import Pose
from experiments.stage_6_engine import ROOT,DATA,FIG,relative,MARKS
from experiments.stage_9_engine import cached_gzip,write_gzip
from experiments.stage_9_audit import records


def visuals(state,metas,stats):
    tag=state['id'];artifacts=[];by={(s['track'],s['configuration'],s['trajectory']):s for s in stats}
    def rep(track,name,trajectory):
        return next(m for m in metas if m['track']==track and m['configuration']['name']==name and m['trajectory']==trajectory and m['seed'] in [None,101])
    def data(track,name,trajectory):return cached_gzip(rep(track,name,trajectory)['physical_path'])['rows'] if track=='A' else records(rep(track,name,trajectory))
    def save(fig,name):
        path=FIG/f'stage9_{name}_{tag}.png'
        if not path.exists():fig.tight_layout();fig.savefig(path,dpi=160,bbox_inches='tight')
        plt.close(fig);artifacts.append(relative(path))
    def trajectories(ax,rows,title):
        ax.plot([r['gt_x'] for r in rows],[r['gt_y'] for r in rows],'k-',label='Physical ground truth')
        ax.plot([r['odometry_x'] for r in rows],[r['odometry_y'] for r in rows],'--',c='orange',label='Integer-count odometry')
        ax.set(xlabel='X (m)',ylabel='Y (m)',aspect='equal',title=title);ax.legend(fontsize=7);ax.grid(alpha=.2)
    row=data('A','clean_high','straight')[0];cfg=rep('A','clean_high','straight')['configuration']['encoder'];fig,axes=plt.subplots(1,3,figsize=(12,4))
    ax=axes[0];ax.plot([-.1,.1],[0,0],'k-');ax.plot([0,0],[-.15,.15],'k-')
    for y,label in [(.15,'Left'),(-.15,'Right')]:ax.plot([-.05,.05],[y,y],lw=8,label=label+' wheel')
    ax.arrow(0,0,.12,0,width=.005,color='black');ax.set(aspect='equal',xlabel='Robot X (m)',ylabel='Robot Y (m)',title='Actual radii0.05m; track0.30m');ax.legend(fontsize=7)
    for ax,side in zip(axes[1:],['left','right']):
        radius=cfg[side+'_radius_m'];angle=row[f'actual_phi_{side}_rad'];ax.add_patch(Circle((0,0),radius,fill=False));ax.plot([0,radius*math.cos(angle)],[0,radius*math.sin(angle)]);ax.set(xlim=(-.07,.07),ylim=(-.07,.07),aspect='equal',xlabel='m',ylabel='m',title=f'{side}: actual shaft phase after first sample')
    save(fig,'01_differential_drive_geometry')
    rr=data('A','resolution_low','slow');fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True);cpr=48
    for side in ['left','right']:
        axes[0].plot([r['time_s'] for r in rr],[r[f'shaft_total_{side}_rad']*cpr/(2*math.pi) for r in rr],label=side+' continuous phase')
        axes[0].step([r['time_s'] for r in rr],[r[f'total_counts_{side}'] for r in rr],where='post',label=side+' integer counts')
        axes[1].step([r['time_s'] for r in rr],[r[f'delta_counts_{side}'] for r in rr],where='post',label=side)
    axes[0].set(ylabel='Accumulated pulse phase / counts',title='12PPR × quadrature4; fractional accumulation retained');axes[1].set(xlabel='Time (s)',ylabel='Integer count increment')
    for ax in axes:ax.legend(fontsize=7);ax.grid(alpha=.2)
    save(fig,'02_pulse_generation')
    names=['resolution_low','resolution_medium','clean_high'];cprs=[48,360,4096];fig,ax=plt.subplots(figsize=(8,4))
    for trajectory in ['slow','arc','long']:
        ax.loglog(cprs,[by['A',n,trajectory]['quantization_wheel_rmse_m_mean'] for n in names],'o-',label=trajectory)
    ax.set(xlabel='Effective counts/rev',ylabel='Wheel displacement quantization RMS (m)',title='Deterministic physical cases, n=1 per cell');ax.legend();ax.grid(alpha=.2);save(fig,'03_quantization_resolution')
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    for ax,name in zip(axes,['clean_high','resolution_low','symmetric_0.2']):trajectories(ax,data('A',name,'straight'),'Straight: '+name)
    save(fig,'04_straight_ground_truth_odometry')
    fig,axes=plt.subplots(1,2,figsize=(11,4));trajectories(axes[0],data('A','resolution_low','arc'),'Constant-radius arc,48 counts/rev')
    for name in names:
        rr=data('A',name,'spin');axes[1].plot([r['time_s'] for r in rr],[r['odometry_heading_error_rad'] for r in rr],label=name)
    axes[1].set(xlabel='Time (s)',ylabel='Wrapped heading error (rad)',title='In-place rotation: heading, not zero position error');axes[1].legend(fontsize=7);save(fig,'05_turning_and_rotation')
    for number,trajectory,choices in [(6,'square',['clean_high','radius_left_over','left_slip']),(7,'curved',['resolution_low','symmetric_0.2','unequal_slip'])]:
        fig,axes=plt.subplots(1,3,figsize=(14,4))
        for ax,name in zip(axes,choices):trajectories(ax,data('A',name,trajectory),trajectory+': '+name)
        save(fig,f'{number:02d}_'+trajectory+'_drift')
    fig,ax=plt.subplots(figsize=(10,5))
    for name in ['clean_high','resolution_low','radius_left_over','pulse_noise_1.0','symmetric_0.2','left_slip','severe_symmetric']:
        rr=data('A',name,'long');ax.plot([r['time_s'] for r in rr],[r['odometry_error_m'] for r in rr],label=name)
    ax.set(xlabel='Time (s)',ylabel='Position error (m)',yscale='log',title='112s, four square command loops; zeros omitted by log scale');ax.legend(fontsize=7);ax.grid(alpha=.2);save(fig,'08_long_duration_drift')
    sym=['clean_high','symmetric_0.05','symmetric_0.1','symmetric_0.2','symmetric_0.4','severe_symmetric'];rho=[0,.05,.1,.2,.4,.8];fig,axes=plt.subplots(1,2,figsize=(11,4))
    axes[0].plot(rho,[by['A',n,'straight']['position_rmse_m_mean'] for n in sym],'o-');axes[0].set(xlabel='Both-wheel slip fraction',ylabel='Odometry position RMSE (m)',title='Matched straight commands; physical GT changes')
    axes[1].plot(rho,[by['A',n,'straight']['distance_drift_m_mean'] for n in sym],'o-');axes[1].set(xlabel='Slip fraction',ylabel='Encoder path minus ground travel (m)');save(fig,'09_symmetric_slip')
    for number,name in [(10,'left_slip'),(11,'right_slip'),(12,'unequal_slip')]:
        rr=data('A',name,'straight');fig,axes=plt.subplots(1,2,figsize=(11,4));trajectories(axes[0],rr,name+'; same commanded wheels')
        axes[1].plot([r['time_s'] for r in rr],[r['odometry_heading_error_rad'] for r in rr]);axes[1].set(xlabel='Time (s)',ylabel='Odometry heading minus physical heading (rad)');save(fig,f'{number:02d}_'+name)
    rr=data('B','intermittent_severe','curved');fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for side in ['left','right']:axes[0].step([r['time_s'] for r in rr],[r[side+'_slip'] for r in rr],where='post',label=side)
    for key,label in [('odometry_error_m','Encoder odometry'),('ekf_error_m','EKF'),('fastslam_error_m','FastSLAM')]:axes[1].plot([r['time_s'] for r in rr],[r[key] for r in rr],label=label)
    axes[0].set(ylabel='Simulated slip truth',title='No slip detector: slip acts only on wheel-ground displacement');axes[1].set(xlabel='Time (s)',ylabel='Position error (m)')
    for ax in axes:ax.legend();ax.grid(alpha=.2)
    save(fig,'13_intermittent_slip_timeline')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for side in ['left','right']:
        selected=[f'radius_{side}_under','clean_high',f'radius_{side}_over']
        axes[0].plot([-.05,0,.05],[by['A',n,'straight']['position_rmse_m_mean'] for n in selected],'o-',label=side)
        axes[1].plot([-.05,0,.05],[by['A',n,'straight']['final_heading_error_rad_mean'] for n in selected],'o-',label=side)
    axes[0].set(xlabel='Radius calibration relative error',ylabel='Position RMSE (m)');axes[1].set(xlabel='Radius calibration relative error',ylabel='Final signed heading error (rad)')
    for ax in axes:ax.legend();ax.grid(alpha=.2)
    save(fig,'14_radius_calibration')
    fig,ax=plt.subplots(figsize=(8,4))
    for trajectory in ['spin','curved']:
        ax.plot([-.05,0,.05],[by['A',n,trajectory]['unwrapped_heading_drift_rad_mean'] for n in ['wheelbase_under','clean_high','wheelbase_over']],'o-',label=trajectory)
    ax.set(xlabel='Track-width calibration relative error',ylabel='Accumulated heading drift (rad)',title='Physical track unchanged at0.30m');ax.legend();ax.grid(alpha=.2);save(fig,'15_wheelbase_calibration')
    fig,ax=plt.subplots(figsize=(9,4));ax.plot(rho,[by['A',n,'curved']['position_rmse_m_mean'] for n in sym],'k--',label='Physical encoder, deterministic')
    for metric,label in [('fastslam_rmse_m','FastSLAM'),('ekf_rmse_m','EKF')]:ax.errorbar(rho,[by['B',n,'curved'][metric+'_mean'] for n in sym],yerr=[by['B',n,'curved'][metric+'_sample_std'] for n in sym],fmt='o-',capsize=3,label=label)
    ax.set(xlabel='Symmetric slip fraction',ylabel='Position RMSE (m)',title='Fixed nominal estimator motion models; five observation/particle seeds');ax.legend();ax.grid(alpha=.2);save(fig,'16_slip_vs_localization')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for ax,trajectory in zip(axes,['curved','slow']):
        for metric,label in [('fastslam_rmse_m','FastSLAM'),('ekf_rmse_m','EKF')]:ax.errorbar(cprs,[by['B',n,trajectory][metric+'_mean'] for n in names],yerr=[by['B',n,trajectory][metric+'_sample_std'] for n in names],fmt='o-',capsize=3,label=label)
        ax.plot(cprs,[by['A',n,trajectory]['position_rmse_m_mean'] for n in names],'k--',label='Encoder n=1');ax.set(xscale='log',xlabel='Counts/rev',ylabel='Position RMSE (m)',title=trajectory+'; no assumed monotonic SLAM gain');ax.legend(fontsize=7)
    save(fig,'17_resolution_vs_localization')
    cases=[c['name'] for c in __import__('experiments.stage_9_engine',fromlist=['configurations']).configurations()];xx=np.arange(len(cases));fig,ax=plt.subplots(figsize=(14,5))
    for offset,metric,label in [(-.18,'fastslam_rmse_m','FastSLAM'),(.18,'ekf_rmse_m','EKF')]:ax.bar(xx+offset,[by['B',n,'curved'][metric+'_mean'] for n in cases],width=.36,yerr=[by['B',n,'curved'][metric+'_sample_std'] for n in cases],capsize=2,label=label)
    ax.set(xticks=xx,xticklabels=cases,ylabel='Position RMSE (m)',title='Encoder-driven curved commands; physical truths differ under slip');ax.tick_params(axis='x',labelrotation=75);ax.legend();save(fig,'18_EKF_FastSLAM_slip')
    fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
    for name in ['clean_high','left_slip','severe_symmetric','intermittent_severe']:
        rr=data('B',name,'curved');axes[0].plot([r['time_s'] for r in rr],[r['pre_neff']/50 for r in rr],label=name);axes[1].plot([r['time_s'] for r in rr],np.cumsum([r['resampled'] for r in rr]),label=name)
    axes[0].set(ylabel='ESS / N');axes[1].set(xlabel='Time (s)',ylabel='Cumulative resampling');axes[0].legend(fontsize=7);save(fig,'19_ESS_resampling')
    fig,ax=plt.subplots(figsize=(9,5))
    for name in cases:
        s=by['B',name,'curved'];ax.scatter(s['slam_computation_runtime_s_mean'],s['fastslam_rmse_m_mean'])
        if name in ['clean_high','severe_symmetric','left_slip','combined']:ax.annotate(name,(s['slam_computation_runtime_s_mean'],s['fastslam_rmse_m_mean']),fontsize=7)
    ax.set(xlabel='Mean FastSLAM method wall time (s)',ylabel='Mean position RMSE (m)',title='Different physical contact conditions; not a universal Pareto ranking');ax.grid(alpha=.2);save(fig,'20_accuracy_runtime')
    perf=state['performance'];fig,axes=plt.subplots(1,2,figsize=(11,4));axes[0].bar(['Sequential','2 warmed workers'],[perf['sequential_probe_wall_s'],perf['parallel_probe_wall_s']]);axes[0].set(ylabel='Wall time (s)',title='Four116-step probes, identical results')
    phases=perf['phase_wall_s'];keys=['physical_preparation','observation_preparation','SLAM_numerical_matrix'];axes[1].bar(['Physical cache','Observations','SLAM matrix'],[phases[k] for k in keys]);axes[1].set(ylabel='Actual phase wall time (s)',title='Full numerical workflow, independent of GIF/plotting');save(fig,'21_execution_performance')
    # Actual raw LiDAR from saved physical poses, a visualization layer only.
    world=Environment();world.add_boundary(-35,-35,40,40);lidar=Lidar(1.5*math.pi,31,60)
    for name in ['clean_high','resolution_low','symmetric_0.2','left_slip','right_slip','intermittent_severe']:
        m=rep('B',name,'curved');rr=records(m);frames=cached_gzip(m['history'])['frames'];cfg=m['configuration']['encoder'];cpr=cfg['pulses_per_revolution']*cfg['quadrature_factor']
        lp=DATA/f'stage9_visual_lidar_{name}_{tag}.json.gz'
        if not lp.exists():
            scans=[]
            for f in frames:
                row=rr[f['step']];scan=lidar.scan(Pose(row['gt_x'],row['gt_y'],row['gt_theta']),world)
                scans.append({'step':f['step'],'angles_rad':scan.angles,'ranges_m':scan.ranges,'endpoints':scan.endpoints})
            write_gzip(lp,{'role':'Actual protected ray-casting from saved ground-contact poses; not estimator input','world':world.walls,'scans':scans})
        scans=cached_gzip(relative(lp))['scans'];artifacts.append(relative(lp));path=FIG/f'stage9_robot_encoder_{name}_{tag}.gif'
        if not path.exists():
            fig=plt.figure(figsize=(11,6),dpi=80);grid=fig.add_gridspec(2,2,width_ratios=[1.8,1]);ax=fig.add_subplot(grid[:,0]);wheel=fig.add_subplot(grid[0,1]);info=fig.add_subplot(grid[1,1])
            allx=[r[p+'_x'] for r in rr for p in ['gt','odometry','ekf','fastslam'] if r[p+'_x'] is not None];ally=[r[p+'_y'] for r in rr for p in ['gt','odometry','ekf','fastslam'] if r[p+'_y'] is not None]
            xlim=(min(allx)-1,max(allx)+1);ylim=(min(ally)-1,max(ally)+1)
            def animate(index):
                ax.clear();wheel.clear();info.clear();f=frames[index];k=f['step'];row=rr[k];theta=row['gt_theta'];gx,gy=row['gt_x'],row['gt_y']
                for endpoint in scans[index]['endpoints']:
                    if endpoint is not None:ax.plot([gx,endpoint[0]],[gy,endpoint[1]],color='goldenrod',alpha=.10,lw=.5)
                for p,color,label in [('gt','black','Physical GT'),('odometry','orange','Count odometry'),('ekf','green','EKF'),('fastslam','blue','FastSLAM')]:ax.plot([r[p+'_x'] for r in rr[:k+1]],[r[p+'_y'] for r in rr[:k+1]],color=color,label=label)
                for mark in MARKS:ax.plot(mark.x,mark.y,'k*',ms=5)
                for lm in f['map'].values():ax.plot(*lm['mean'],'bx',ms=4)
                ax.plot(gx,gy,'ko');ax.arrow(gx,gy,.3*math.cos(theta),.3*math.sin(theta),width=.025,color='black')
                for sign,side in [(1,'left'),(-1,'right')]:
                    wx=gx-sign*cfg['actual_wheelbase_m']/2*math.sin(theta);wy=gy+sign*cfg['actual_wheelbase_m']/2*math.cos(theta)
                    color='red' if row[side+'_slip']>0 else 'black';rad=cfg[side+'_radius_m'];ax.plot([wx-rad*math.cos(theta),wx+rad*math.cos(theta)],[wy-rad*math.sin(theta),wy+rad*math.sin(theta)],color=color,lw=4)
                ax.set(xlim=xlim,ylim=ylim,aspect='equal',xlabel='X (m)',ylabel='Y (m)',title=f"{name}; t={row['time_s']:.1f}s; encoder CPR={cpr}")
                ax.legend(fontsize=6);ax.text(.01,.01,'Raw LiDAR visualization only; SLAM input=synthetic landmarks.',transform=ax.transAxes,fontsize=6)
                for x,side in [(-.7,'left'),(.7,'right')]:
                    color='red' if row[side+'_slip']>0 else 'black';wheel.add_patch(Circle((x,0),.45,fill=False,color=color))
                    angle=row[f'shaft_total_{side}_rad'];encoded=row[f'total_counts_{side}']*2*math.pi/cpr
                    wheel.plot([x,x+.45*math.cos(angle)],[0,.45*math.sin(angle)],color=color,lw=2)
                    wheel.plot([x,x+.4*math.cos(encoded)],[0,.4*math.sin(encoded)],'--',c='orange',lw=1)
                    wheel.text(x,-.65,side+f" counts={int(row['total_counts_'+side])}",ha='center',fontsize=7)
                wheel.set(xlim=(-1.4,1.4),ylim=(-.9,.8),aspect='equal',title='Actual shaft phase; dashed=count phase');wheel.axis('off')
                info.axis('off');info.text(0,1,f"Slip truth L/R: {row['left_slip']:.2f}/{row['right_slip']:.2f}\nActual ω L/R: {row['actual_omega_left_rad_s']:.2f}/{row['actual_omega_right_rad_s']:.2f}rad/s\nGround ds: {row['true_ds_m']:.4f}m\nCount-derived ds: {row['encoder_ds_m']:.4f}m\nOdometry pos/heading error:\n{row['odometry_error_m']:.3f}m / {row['odometry_heading_error_rad']:.3f}rad\nFastSLAM error: {row['fastslam_error_m']:.3f}m\nESS: {row['pre_neff']:.1f}\nSlip is simulated truth, NOT detected.",va='top',fontsize=9)
            FuncAnimation(fig,animate,frames=len(frames),interval=100).save(path,writer=PillowWriter(fps=10));plt.close(fig)
        artifacts.append(relative(path))
    return artifacts


def complete_stage9(state,manifest_path):
    from experiments.stage_9_reporting import complete_report
    complete_report(state,manifest_path,visuals)
