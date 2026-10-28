"""Scientific figures and animations from immutable estimator/sensor histories."""
import csv
import gzip
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
from experiments.stage_10_engine import DATA,FIG
from experiments.stage_11_engine import MODES
MODES={**MODES,'encoder_counts_exact':(1,0,0)}

def readgzip(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)
def history(meta,mode):
    file=next(x['csv'] for x in meta['estimators'] if x['mode']==mode)
    with Path(file).open(encoding='utf-8') as f:return [{k:None if v=='' else float(v) for k,v in r.items()} for r in csv.DictReader(f)]
def generate(m,metas,stats):
    tag=m['id'];out=[];cached={}
    def meta(config='nominal',tr='curved'):return next(x for x in metas if x['configuration']['name']==config and x['trajectory']==tr and x['seed']==101)
    def hist(config,mode,tr='curved'):
        key=(config,mode,tr)
        if key not in cached:cached[key]=history(meta(config,tr),mode)
        return cached[key]
    def save(fig,n):
        fig.tight_layout();p=FIG/f'stage11_{n:02d}_{tag}.png';fig.savefig(p,dpi=145);plt.close(fig);out.append(str(p))
    modes=['encoder_counts_exact','imu_only','encoder_imu','encoder_landmarks','full_fusion','PF_encoder_landmarks','PF_full_fusion']
    def lines(n,title,key,selected=None,config='nominal',tr='curved',ylabel=None):
        fig,ax=plt.subplots(figsize=(9,4.5))
        for mode in selected or modes:
            h=[z for z in hist(config,mode,tr) if z.get(key) is not None];ax.plot([z['time_s'] for z in h],[z[key] for z in h],label=mode,linewidth=1)
        ax.set(xlabel='Time (s)',ylabel=ylabel or key,title=title+f' | {config}/{tr}, seed101');ax.grid(alpha=.25);ax.legend(fontsize=7,ncol=2);save(fig,n)
    def bars(n,title,configs,metric='position_rmse_m',selected=None,tr='curved'):
        fig,ax=plt.subplots(figsize=(10,5));selected=selected or ['encoder_counts_exact','encoder_imu','encoder_landmarks','full_fusion','PF_full_fusion'];x=np.arange(len(configs));width=.8/len(selected)
        for j,mode in enumerate(selected):
            rows=[next(s for s in stats if s['configuration']==c and s['trajectory']==tr and s['mode']==mode) for c in configs]
            ax.bar(x+(j-(len(selected)-1)/2)*width,[r[metric+'_mean'] for r in rows],width,yerr=[r[metric+'_sample_std'] or 0 for r in rows],label=mode,capsize=2)
        ax.set_xticks(x,configs,rotation=18,ha='right');ax.set(ylabel=metric,title=title+' | mean±sample SD; deterministic encoder n1');ax.grid(axis='y',alpha=.2);ax.legend(fontsize=7,ncol=2);save(fig,n)
    fig,ax=plt.subplots(figsize=(9,5));h=hist('nominal','encoder_only');ax.plot([z['gt_x'] for z in h],[z['gt_y'] for z in h],'k',label='Actual ground truth')
    for mode in modes:
        h=hist('nominal',mode);ax.plot([z['x'] for z in h],[z['y'] for z in h],label=mode,linewidth=1)
    ax.set(xlabel='World x (m)',ylabel='World y (m)',title='Matched sensor realization; seed101');ax.set_aspect('equal');ax.legend(fontsize=7);save(fig,1)
    lines(2,'Heading error','heading_error_rad',ylabel='Wrapped heading error (rad)')
    lines(3,'Position error','position_error_m',ylabel='Position error (m)')
    lines(4,'Multi-rate encoder/gyro discrepancy','encoder_imu_disagreement_rad_s',['full_fusion'],config='intermittent_slip',ylabel='rad/s; same endpoint, unequal exposure widths')
    bars(5,'Sensor rate sensitivity',['rates_low','nominal','rates_high'])
    bars(6,'Late packets explicitly rejected',['nominal','imu_delay','encoder_delay'])
    bars(7,'Gyro constant bias',['gyro_bias_negative','nominal','gyro_bias_positive'],metric='heading_rmse_rad')
    bars(8,'Accelerometer bias',['nominal','accel_bias'])
    bars(9,'Decoder radius calibration',['nominal','encoder_calibration'])
    bars(10,'Symmetric and severe longitudinal slip',['nominal','symmetric_slip','severe_slip'])
    bars(11,'Asymmetric longitudinal slip',['left_slip','right_slip','intermittent_slip'])
    lines(12,'Intermittent slip recovery','position_error_m',config='intermittent_slip',ylabel='Position error (m)')
    bars(13,'Sensor dropout',['imu_dropout','encoder_dropout','landmark_dropout'])
    lines(14,'Temporary IMU outage and restoration','position_error_m',config='imu_failure',ylabel='Position error (m)')
    bars(15,'Sensor failures5–10s',['imu_failure','encoder_failure','landmark_failure'])
    bars(16,'Combined sensor degradation',['nominal','combined','landmark_noisy'])
    bars(17,'Map accuracy: same known-ID observations',['nominal','left_slip','combined'],metric='landmark_map_rmse_m',selected=['encoder_landmarks','imu_landmarks','full_fusion','PF_encoder_landmarks','PF_full_fusion'])
    lines(18,'ESS BEFORE resampling','ess',['PF_encoder_landmarks','PF_full_fusion'],config='severe_slip',ylabel='Effective sample size /50')
    lines(19,'Long-duration drift','position_error_m',tr='long',ylabel='Position error (m)')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5))
    for mode in MODES:
        row=next(s for s in stats if s['configuration']=='nominal' and s['trajectory']=='curved' and s['mode']==mode)
        ax.scatter(row['runtime_s_mean'],row['position_rmse_m_mean'],label=mode)
    ax.set(xlabel='Measured method wall time (s)',ylabel='Position RMSE (m)',title='Nominal accuracy/runtime');ax.legend(fontsize=6)
    vals=[s for s in stats if s['configuration']=='nominal' and s['trajectory']=='curved' and not s['mode'].startswith('PF') and s['final_pose_inside95_mean'] is not None]
    bx.bar([s['mode'] for s in vals],[s['final_pose_inside95_mean'] for s in vals]);bx.set(ylabel='Fraction of5 final poses inside nominal95% ellipse',ylim=(0,1),title='Dependent descriptive coverage, not calibration proof');bx.tick_params(axis='x',rotation=35);save(fig,20)
    for config,mode in [('nominal','encoder_counts_exact'),('nominal','encoder_imu'),('nominal','encoder_landmarks'),('nominal','full_fusion'),('intermittent_slip','full_fusion'),('imu_failure','full_fusion')]:
        a=meta(config);frames=readgzip(a['frames']);indices=np.unique(np.linspace(0,len(frames)-1,min(32,len(frames))).astype(int));frames=[frames[i] for i in indices]
        histories={name:hist(config,name) for name in ['encoder_counts_exact','encoder_only','imu_only','encoder_imu','encoder_landmarks','full_fusion','PF_full_fusion']}
        arr=np.array([f['gt'][:2] for f in frames]+[f['estimates'][name]['pose'][:2] for f in frames for name in ['encoder_only',mode,'PF_full_fusion']]);bounds=(arr[:,0].min()-1,arr[:,0].max()+1,arr[:,1].min()-1,arr[:,1].max()+1)
        fig,(ax,info)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.4,1]})
        def update(i):
            ax.clear();info.clear();info.axis('off');f=frames[i];t=f['time_s'];idx=min(round(t/.02)-1,len(histories[mode])-1)
            ax.set(xlim=bounds[:2],ylim=bounds[2:],xlabel='World x (m)',ylabel='World y (m)',title=f'{config}/{mode} | t={t:.2f}s');ax.set_aspect('equal');ax.grid(alpha=.2)
            h=histories[mode];ax.plot([r['gt_x'] for r in h[:idx+1]],[r['gt_y'] for r in h[:idx+1]],'k',label='Ground truth')
            for name,color in dict([('encoder_counts_exact','orange'),('imu_only','gray'),('full_fusion','red'),('PF_full_fusion','green'),(mode,'blue')]).items():
                h0=histories[name];ax.plot([r['x'] for r in h0[:idx+1]],[r['y'] for r in h0[:idx+1]],color=color,label=name,linewidth=1)
            p=f['gt'];ax.arrow(p[0],p[1],.35*math.cos(p[2]),.35*math.sin(p[2]),width=.06,color='black')
            q=f['estimates'][mode]['pose'];ax.arrow(q[0],q[1],.3*math.cos(q[2]),.3*math.sin(q[2]),width=.04,color='blue')
            for pos in f['estimates'][mode]['map'].values():ax.scatter(pos[0],pos[1],marker='x',color='blue')
            for packet in f['raw_lidar'] or []:
                origin=packet['sensor_pose_world']
                for ray in packet.get('rays',[]):
                    endpoint=ray.get('endpoint_world')
                    if endpoint:ax.plot([origin['x'],endpoint[0]],[origin['y'],endpoint[1]],color='gold',alpha=.12,linewidth=.5)
            z=h[idx];availability={e['sensor']:('VALID' if e['accepted'] else 'UNAVAILABLE/STALE') for e in f['sensor_events']}
            d=z.get('encoder_imu_disagreement_rad_s');ds='no same-time pair' if d is None else f'{d:.4f}rad/s'
            info.text(.01,.96,f'Run {a["run_id"]}\n\nTrack B: known-ID landmarks\nSensor status: {availability}\n\nPosition error: {z["position_error_m"]:.4f}m\nHeading error: {z["heading_error_rad"]:.4f}rad\nEncoder/gyro discrepancy: {ds}\n\nBlue crosses: estimated landmarks\nGold raw rays: diagnostics only\nPF: independent-motion approximation\nNo slip detector / adaptive selection\nFailure window:5–10s if configured',va='top',fontsize=8);ax.legend(fontsize=6,loc='best')
            return []
        animation=FuncAnimation(fig,update,frames=len(frames),interval=120);p=FIG/f'stage11_robot_{config}_{mode}_{tag}.gif';animation.save(p,writer=PillowWriter(fps=8));plt.close(fig);out.append(str(p))
    return out
