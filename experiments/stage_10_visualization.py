"""Actual-history scientific plots and six recorded-state robot animations."""
import csv
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from experiments.stage_10_engine import FIG,DATA,dump
from simulator.robot import Pose
from simulator.environment import Environment
from simulator.lidar import Lidar

def rows(meta):
    with Path(meta['csv']).open(encoding='utf-8') as f:
        return [{k:float(v) if v not in ['','True','False','VALID','FAILURE','DROPOUT'] else (1. if v=='True' else 0. if v=='False' else None) for k,v in r.items()} for r in csv.DictReader(f)]

def generate(m,metas):
    tag=m['id'];outputs=[];cache={}
    def get(name,tr='curved'):
        key=(name,tr)
        if key not in cache:
            meta=next(x for x in metas if x['configuration']['name']==name and x['trajectory']==tr)
            cache[key]=(meta,rows(meta))
        return cache[key]
    def plot(number,title,series,ylabel,tr='curved',extra=None):
        fig,ax=plt.subplots(figsize=(9,4.5))
        for name,key,label in series:
            _,r=get(name,tr);ax.plot([x['time_s'] for x in r],[x[key] for x in r],label=label,linewidth=1)
        ax.set(xlabel='Time (s)',ylabel=ylabel,title=title+' | '+tr);ax.grid(alpha=.25);ax.legend(fontsize=8)
        if extra:extra(ax)
        fig.tight_layout();p=FIG/f'stage10_{number:02d}_{tag}.png';fig.savefig(p,dpi=150);plt.close(fig);outputs.append(str(p))
    # Frame schematic anchored in actual mounting configuration and actual signals.
    meta,r=get('mount_yaw');c=meta['configuration']['imu'];fig,ax=plt.subplots(figsize=(7,5));p=r[len(r)//3];theta=p['gt_heading_rad']
    for angle,color,label in [(0,'black','world'),(theta,'blue','body'),(theta+c['mounting_yaw_rad'],'red','sensor')]:
        for a,style in [(angle,'-'),(angle+math.pi/2,'--')]:ax.arrow(p['gt_x'],p['gt_y'],math.cos(a),math.sin(a),color=color,width=.012,linestyle=style)
        ax.plot([],[],color=color,label=label)
    ax.set_aspect('equal');ax.set_title('Recorded pose and mounting axes; horizontal gravity projection=0');ax.legend();ax.set(xlabel='World x (m)',ylabel='World y (m)');fig.tight_layout();p=FIG/f'stage10_01_{tag}.png';fig.savefig(p,dpi=150);plt.close(fig);outputs.append(str(p))
    plot(2,'Gyroscope signal versus interval truth',[('combined','gyro_rad_s','measured'),('combined','true_gyro_rad_s','true interval omega')],'rad/s')
    plot(3,'Sensor acceleration versus interval truth',[('combined','ax_m_s2','measured ax'),('combined','true_ax_m_s2','true ax'),('combined','ay_m_s2','measured ay'),('combined','true_ay_m_s2','true ay')],'m/s²')
    plot(4,'Gyro sample-noise sensitivity',[(f'gyro_noise_{x}','heading_error_rad',f'sigma={x} rad/s') for x in [.005,.02,.08]],'Heading error (rad)')
    plot(5,'Accelerometer sample-noise sensitivity',[(f'accel_noise_{x}','position_error_m',f'sigma={x} m/s²') for x in [.02,.1,.4]],'Position error (m)')
    plot(6,'Signed gyro constant bias',[(n,'heading_error_rad',n) for n in ['ideal','gyro_bias_positive','gyro_bias_negative']],'Heading error (rad)')
    plot(7,'Constant accelerometer bias',[(n,'position_error_m',n) for n in ['ideal','accel_bias']],'Position error (m)')
    plot(8,'Gyro bias random walk',[('gyro_rw','gyro_bias_rad_s','bias truth'),('gyro_rw','heading_error_rad','integrated heading error (rad)')],'Bias (rad/s) / heading (rad)')
    plot(9,'Accelerometer random walk',[('accel_rw','ax_bias_m_s2','x bias'),('accel_rw','ay_bias_m_s2','y bias')],'Bias (m/s²)')
    plot(10,'Long heading drift',[(n,'heading_error_rad',n) for n in ['ideal','gyro_bias_positive','gyro_rw','combined','time_varying_bias']],'Heading error (rad)','long')
    plot(11,'Velocity integration error',[(n,'velocity_error_m_s',n) for n in ['ideal','accel_bias','accel_rw','combined']],'Velocity error (m/s)')
    plot(12,'Long IMU-only double integration',[(n,'position_error_m',n) for n in ['ideal','accel_bias','accel_rw','combined']],'Position error (m)','long')
    plot(13,'Exposure-rate sensitivity; sample STD fixed',[(n,'position_error_m',n) for n in ['rate_5','rate_20','ideal','rate_100']],'Position error (m)')
    plot(14,'Random missing samples; causal ZOH',[(n,'position_error_m',n) for n in ['ideal','dropout']],'Position error (m)')
    plot(15,'Temporary failure timeline',[('temporary_failure','available','sample valid')],'Availability',extra=lambda ax:ax.axvspan(5,10,alpha=.15,color='red'))
    plot(16,'Restoration does not reset state errors',[(n,'position_error_m',n) for n in ['ideal','temporary_failure','full_failure']],'Position error (m)')
    plot(17,'Stationary IMU-only drift',[(n,'position_error_m',n) for n in ['ideal','accel_bias','accel_rw','combined']],'Position error (m)','stationary')
    plot(18,'Turning: mounting offset changes specific force',[('ideal','true_ax_m_s2','center ax'),('ideal','true_ay_m_s2','center ay'),('mount_offset','true_ax_m_s2','offset sensor ax'),('mount_offset','true_ay_m_s2','offset sensor ay')],'Sensor acceleration (m/s²)','arc')
    plot(19,'Actual ground-contact IMU versus shaft encoder',[('ideal','true_gyro_rad_s','ground gyro'),('ideal','encoder_omega_rad_s','encoder omega'),('ideal','encoder_imu_omega_difference_rad_s','encoder minus IMU')],'rad/s','slip')
    fig,ax=plt.subplots(figsize=(9,5))
    for name in sorted({x['configuration']['name'] for x in metas}):
        group=[x for x in metas if x['configuration']['name']==name and x['trajectory']=='curved']
        ax.scatter(np.mean([x['metrics']['computation_runtime_s'] for x in group]),np.mean([x['metrics']['position_rmse_m'] for x in group]),label=name)
    ax.set(xlabel='Measured computation wall time (s)',ylabel='Mean position RMSE (m)',title='IMU-only accuracy/runtime; descriptive, unequal rate/availability');ax.grid(alpha=.25);ax.legend(fontsize=6,ncol=3);fig.tight_layout();p=FIG/f'stage10_20_{tag}.png';fig.savefig(p,dpi=150);plt.close(fig);outputs.append(str(p))
    env=Environment();env.add_boundary(-8,-8,18,18);lidar=Lidar(math.pi*1.5,25,35)
    for name,tr in [('ideal','curved'),('gyro_bias_positive','curved'),('accel_bias','curved'),('gyro_rw','curved'),('temporary_failure','curved'),('ideal','slip')]:
        meta,r=get(name,tr);indices=np.unique(np.linspace(0,len(r)-1,32).astype(int));sample=[r[i] for i in indices]
        scans=[]
        for z in sample:
            scan=lidar.scan(Pose(z['gt_x'],z['gt_y'],z['gt_heading_rad']),env)
            scans.append(dict(time_s=z['time_s'],angles_rad=scan.angles,ranges_m=scan.ranges,endpoints=scan.endpoints))
        lidarpath=DATA/f'stage10_visual_lidar_{name}_{tr}_{tag}.json';dump(lidarpath,dict(source_run_id=meta['run_id'],visual_only=True,scans=scans));outputs.append(str(lidarpath))
        fig,(ax,info)=plt.subplots(1,2,figsize=(11,5),gridspec_kw={'width_ratios':[1.35,1]});info.axis('off')
        values=np.array([[z[k] for k in ['gt_x','gt_y','imu_x','imu_y','encoder_x','encoder_y']] for z in sample]);xs=values[:,[0,2,4]];ys=values[:,[1,3,5]]
        bounds=(xs.min()-1,xs.max()+1,ys.min()-1,ys.max()+1)
        def update(i):
            ax.clear();info.clear();info.axis('off');z=sample[i];ax.set(xlim=bounds[:2],ylim=bounds[2:],xlabel='World x (m)',ylabel='World y (m)',title=f'{name} / {tr} | t={z["time_s"]:.2f}s');ax.set_aspect('equal');ax.grid(alpha=.2)
            for xkey,ykey,color,label in [('gt_x','gt_y','black','Actual ground truth'),('imu_x','imu_y','blue','IMU only'),('encoder_x','encoder_y','orange','Encoder')]:
                ax.plot([x[xkey] for x in sample[:i+1]],[x[ykey] for x in sample[:i+1]],color=color,label=label)
            ax.arrow(z['gt_x'],z['gt_y'],.35*math.cos(z['gt_heading_rad']),.35*math.sin(z['gt_heading_rad']),width=.07,color='black')
            ax.arrow(z['imu_x'],z['imu_y'],.3*math.cos(z['imu_heading_rad']),.3*math.sin(z['imu_heading_rad']),width=.04,color='blue')
            for end in scans[i]['endpoints']:
                if end:ax.plot([z['gt_x'],end[0]],[z['gt_y'],end[1]],color='gold',alpha=.16,linewidth=.6)
            ax.legend(fontsize=7)
            fmt=lambda v:'MISSING' if v is None else f'{v:.4f}'
            status='VALID' if z['available'] else 'MISSING / failure or dropout'
            info.text(.02,.9,f'Run: {meta["run_id"]}\n\nSensor: {status}\nGyro: {fmt(z["gyro_rad_s"])} rad/s\nax: {fmt(z["ax_m_s2"])} m/s²\nay: {fmt(z["ay_m_s2"])} m/s²\n\nGyro bias truth: {z["gyro_bias_rad_s"]:.4f} rad/s\nAccel bias truth: {z["ax_bias_m_s2"]:.4f}, {z["ay_bias_m_s2"]:.4f}\n\nHeading error: {z["heading_error_rad"]:.4f} rad\nPosition error: {z["position_error_m"]:.4f} m\n\nMissing input: causal ZOH\nNo bias correction / fusion.\nLiDAR rays are visual only.',va='top',fontsize=8)
            return []
        animation=FuncAnimation(fig,update,frames=len(sample),interval=100,blit=False);p=FIG/f'stage10_robot_{name}_{tr}_{tag}.gif';animation.save(p,writer=PillowWriter(fps=10));plt.close(fig);outputs.append(str(p))
    return outputs
