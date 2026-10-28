"""Stage 5 numerical FastSLAM experiments (matched synthetic inputs)."""
import argparse,csv,json,math,random
import numpy as np
from datetime import datetime
from pathlib import Path
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFSLAM,EKFConfig
from simulator.robot import Pose,Robot
from simulator.landmark_observations import Landmark,ObservationConfig,observe,wrap
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'results'/'data'
LAND=[Landmark(1,3,7),Landmark(2,8,9),Landmark(3,13,4),Landmark(4,7,1)]
def run(name,seed=1,n=50,laps=1,threshold=.5,diagnostics=False):
	if n < 1 or not 0 <= threshold <= 1: raise ValueError('Invalid particle count or ESS threshold')
	trace=[]; snapshots=[]
	r=random.Random(seed);bot=Robot(Pose(2,2,0));odo=bot.pose;ek=EKFSLAM(bot.pose,EKFConfig(.004,.004,.08,.03));fs=FastSLAM(bot.pose,n,seed+100,threshold=threshold);cfg=ObservationConfig(10,math.pi*1.5,.08,.03); rows=[]
	for k in range(116*laps):
		v,w=(.55,0) if k%116<30 or k%116>=58 else (.45,math.pi/8 if k%116<58 else -math.pi/8);ds,dth=v*.1,w*.1;gt=bot.move(v,w,.1);md=ds+r.gauss(0,abs(ds)*.08);mt=dth+r.gauss(0,max(abs(dth),.01)*.08);odo=Pose(odo.x+md*math.cos(odo.theta),odo.y+md*math.sin(odo.theta),wrap(odo.theta+mt));ek.predict(md,mt);obs=observe(gt,LAND,cfg,r);[ek.update(z) for z in obs];fs.predict(md,mt);fs.update(obs)
		if diagnostics:
			weights=np.array([p.weight for p in fs.particles]); xy=np.array([[p.pose.x,p.pose.y] for p in fs.particles]); mean=weights@xy; delta=xy-mean; cov=(delta.T*weights)@delta
			assert np.all(np.isfinite(xy)) and np.all(np.isfinite(weights)) and np.all(weights>=0) and abs(weights.sum()-1)<1e-10
			for p in fs.particles:
				for m,P in p.landmarks.values():
					assert np.all(np.isfinite(m)) and np.all(np.isfinite(P)) and np.allclose(P,P.T,atol=1e-10) and np.linalg.eigvalsh(P).min()>-1e-10
			trace.append({'step':k,'time_s':k*.1,'pre_neff':fs.neff(),'max_weight':float(weights.max()),'min_weight':float(weights.min()),'weight_sum':float(weights.sum()),'entropy_nats':float(-sum(q*math.log(q) for q in weights if q>0)),'spread_trace_m2':float(np.trace(cov)),'weighted_x':float(mean[0]),'weighted_y':float(mean[1]),'cov_xx':float(cov[0,0]),'cov_xy':float(cov[0,1]),'cov_yy':float(cov[1,1]),'weights':weights.tolist()})
			if k in {0,29,57,87,116*laps-1}:
				snapshots.append({'step':k,'time_s':k*.1,'phase':'after_update_before_resample','particles':[{'x':p.pose.x,'y':p.pose.y,'theta':p.pose.theta,'weight':p.weight,'landmarks':{str(i):{'mean':m.tolist(),'covariance':P.tolist()} for i,(m,P) in p.landmarks.items()}} for p in fs.particles]})
		rs=fs.resample();fp=fs.estimate_pose(); err=lambda p:math.hypot(p.x-gt.x,p.y-gt.y);rows.append([k*.1,gt,odo,ek.pose(),fp,err(odo),err(ek.pose()),err(fp),fs.neff(),rs])
		if diagnostics: trace[-1].update(post_neff=fs.neff(),resampled=rs)
	rid=f'{name}_{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}';cp=DATA/f'{rid}.csv';jp=DATA/f'{rid}.json'
	with cp.open('x',newline='') as f:
		wri=csv.writer(f);wri.writerow(['time_s','gt_x','gt_y','odo_x','odo_y','ekf_x','ekf_y','fastslam_x','fastslam_y','odo_error_m','ekf_error_m','fastslam_error_m','neff','resampled']);[wri.writerow([x[0],x[1].x,x[1].y,x[2].x,x[2].y,x[3].x,x[3].y,x[4].x,x[4].y,*x[5:]]) for x in rows]
	metric=lambda i:math.sqrt(sum(x[i]**2 for x in rows)/len(rows));m={'odometry_rmse_m':metric(5),'ekf_rmse_m':metric(6),'fastslam_rmse_m':metric(7),'final_fastslam_error_m':rows[-1][7],'mean_neff':sum(x[8] for x in rows)/len(rows),'resampling_count':fs.resamples,'particle_count':n}
	meta={'experiment_id':name,'run_id':rid,'seed':seed,'metrics':m,'csv':str(cp.relative_to(ROOT)),'configuration':{'ess_threshold_fraction':threshold,'resampling_enabled':threshold>0,'laps':laps,'motion_std':fs.motion_std,'sensor_range_std_m':cfg.range_std_m,'sensor_bearing_std_rad':cfg.bearing_std_rad},'model':'Historical FastSLAM implementation, ideal landmark IDs, synthetic range/bearing observations','time_convention':'Historical CSV labels step k as k*0.1; physical elapsed time is (k+1)*0.1 s'}
	if diagnostics:
		dp=DATA/f'{rid}_diagnostics.json';dp.write_text(json.dumps({'run_id':rid,'trace':trace,'snapshots':snapshots},indent=2));meta['diagnostics']=str(dp.relative_to(ROOT));m['mean_pre_neff']=sum(t['pre_neff'] for t in trace)/len(trace);m['minimum_pre_neff']=min(t['pre_neff'] for t in trace);meta['invariants']='PASS: normalized finite nonnegative weights, finite poses/maps, symmetric PSD landmark covariances at every update'
	jp.write_text(json.dumps(meta,indent=2))
	print(rid,m)
	return jp
if __name__=='__main__':
	p=argparse.ArgumentParser();p.add_argument('--suite',action='store_true');p.add_argument('--experiment');p.add_argument('--threshold',type=float,default=.5);p.add_argument('--diagnostics',action='store_true');a=p.parse_args();ids=['4.0A','4.0B','4.0C','4.0D','4.0E','4.0F','4.0G','4.0H'] if a.suite else [a.experiment or '4.0B']
	for j,i in enumerate(ids):
		if i=='4.0H':
			[run('exp_4_0h_seed'+str(seed),seed=seed,n=50,threshold=a.threshold,diagnostics=a.diagnostics) for seed in (101,102,103,104,105)]
		else:run('exp_'+i.replace('.','_').lower(),seed=ord(i[-1])-ord('A')+1,laps=3 if i=='4.0G' else 1,n=10 if i=='4.0A' else 50,threshold=a.threshold,diagnostics=a.diagnostics)
