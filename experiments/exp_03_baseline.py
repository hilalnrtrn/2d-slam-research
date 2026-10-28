"""Stage 4 EKF-SLAM baseline experiment suite."""
import argparse,csv,json,math,random,time
from dataclasses import asdict,dataclass
from datetime import datetime
from pathlib import Path
import numpy as np
from algorithms.baseline import EKFSLAM,EKFConfig
from experiments.stage_4_visualization import ROOT,FIG,figure,gif
from simulator.landmark_observations import Landmark,ObservationConfig,observe,wrap
from simulator.robot import Pose,Robot
DATA=ROOT/'results'/'data'
MARKS=[Landmark(1,3,8),Landmark(2,8,10),Landmark(3,14,9),Landmark(4,16,4),Landmark(5,10,1),Landmark(6,4,2)]
def rid(name):return f'{name}_{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}'
def controls(laps=1):return [(0.55,0.,30),(0.45,math.pi/8,28),(0.55,0.,30),(0.45,-math.pi/8,28)]*laps
def advance(p,ds,dt):
	if abs(dt)<1e-12:return Pose(p.x+ds*math.cos(p.theta),p.y+ds*math.sin(p.theta),p.theta)
	r=ds/dt;return Pose(p.x+r*(math.sin(p.theta+dt)-math.sin(p.theta)),p.y-r*(math.cos(p.theta+dt)-math.cos(p.theta)),wrap(p.theta+dt))
def err(a,b):return math.hypot(a.x-b.x,a.y-b.y),wrap(a.theta-b.theta)
def metrics(samples,ekf,marks,start,steps):
	def rm(key):return math.sqrt(sum(s[key]**2 for s in samples)/len(samples))
	maperr=[math.hypot(ekf.landmarks()[i][0]-m.x,ekf.landmarks()[i][1]-m.y) for i,m in [(m.id,m) for m in marks] if i in ekf.landmarks()]
	return {'odometry_position_rmse_m':rm('oe'),'ekf_position_rmse_m':rm('ee'),'odometry_orientation_rmse_rad':rm('oa'),'ekf_orientation_rmse_rad':rm('ea'),'final_odometry_position_error_m':samples[-1]['oe'],'final_ekf_position_error_m':samples[-1]['ee'],'maximum_ekf_position_error_m':max(s['ee'] for s in samples),'landmark_rmse_m':math.sqrt(sum(x*x for x in maperr)/len(maperr)) if maperr else None,'initialized_landmarks':len(ekf.indices),'observation_updates':ekf.corrections,'prediction_steps':ekf.predictions,'state_dimension':len(ekf.x),'covariance_dimension':list(ekf.P.shape),'runtime_s':time.perf_counter()-start,'mean_step_runtime_s':(time.perf_counter()-start)/steps}
def simulate(label,motion=.05,obsr=.08,obsb=.03,visibility='normal',laps=1,seed=42,artifacts=True):
	randomizer=random.Random(seed); robot=Robot(Pose(2,2,0)); odom=robot.pose; ekf=EKFSLAM(robot.pose,EKFConfig(motion*.05,motion*.05,obsr,obsb)); cfg=ObservationConfig(10 if visibility=='normal' else 4.5,math.pi*1.5 if visibility=='normal' else math.pi/2,obsr,obsb); samples=[]; start=time.perf_counter(); step=0
	for v,w,n in controls(laps):
		for _ in range(n):
			ds=v*.1;dth=w*.1;gt=robot.move(v,w,.1); md=ds+randomizer.gauss(0,abs(ds)*motion); mt=dth+randomizer.gauss(0,max(abs(dth),.01)*motion); odom=advance(odom,md,mt); ekf.predict(md,mt)
			for ob in observe(gt,MARKS,cfg,randomizer):ekf.update(ob)
			oe,oa=err(odom,gt); ep,ea=err(ekf.pose(),gt);samples.append({'t':(step+1)*.1,'gt':(gt.x,gt.y,gt.theta),'odom':(odom.x,odom.y,odom.theta),'ekf':(ekf.x[0],ekf.x[1],ekf.x[2]),'oe':oe,'ee':ep,'oa':oa,'ea':ea,'visible':len(observe(gt,MARKS,cfg,random.Random(seed+step))),'count':len(ekf.indices)});step+=1
	met=metrics(samples,ekf,MARKS,start,step); met['finite_and_symmetric']=ekf.finite(); run=rid(label)
	if artifacts:
		png=figure(run,label,samples,{m.id:(m.x,m.y) for m in MARKS},ekf.landmarks()); anim=gif(run,label,samples,{m.id:(m.x,m.y) for m in MARKS}); cp=DATA/f'{run}.csv';jp=DATA/f'{run}.json'
		with cp.open('x',newline='',encoding='utf8') as f:
			wri=csv.DictWriter(f,fieldnames=['experiment_id','run_id','seed','time_s','ground_truth_x_m','ground_truth_y_m','ground_truth_theta_rad','odometry_x_m','odometry_y_m','odometry_theta_rad','ekf_x_m','ekf_y_m','ekf_theta_rad','odometry_position_error_m','ekf_position_error_m','odometry_orientation_error_rad','ekf_orientation_error_rad','visible_landmark_count','ekf_landmark_count','correction_count']);wri.writeheader()
			for s in samples:wri.writerow({'experiment_id':label,'run_id':run,'seed':seed,'time_s':s['t'],'ground_truth_x_m':s['gt'][0],'ground_truth_y_m':s['gt'][1],'ground_truth_theta_rad':s['gt'][2],'odometry_x_m':s['odom'][0],'odometry_y_m':s['odom'][1],'odometry_theta_rad':s['odom'][2],'ekf_x_m':s['ekf'][0],'ekf_y_m':s['ekf'][1],'ekf_theta_rad':s['ekf'][2],'odometry_position_error_m':s['oe'],'ekf_position_error_m':s['ee'],'odometry_orientation_error_rad':s['oa'],'ekf_orientation_error_rad':s['ea'],'visible_landmark_count':s['visible'],'ekf_landmark_count':s['count'],'correction_count':met['observation_updates']})
		meta={'experiment_id':label,'run_id':run,'seed':seed,'model':'known-data-association EKF-SLAM; synthetic landmark range-bearing observations, not raw LiDAR','motion_relative_noise':motion,'observation':asdict(cfg),'metrics':met,'artifacts':{'png':str(png.relative_to(ROOT)),'gif':str(anim.relative_to(ROOT)),'csv':str(cp.relative_to(ROOT)),'json':str(jp.relative_to(ROOT))},'result':'PASS' if ekf.finite() else 'FAIL','limitations':['Ideal landmark IDs; no feature extraction or real sensor calibration.']};jp.write_text(json.dumps(meta,indent=2),encoding='utf8');met.update({'run_id':run,'label':label,'artifacts':meta['artifacts'],'result':meta['result']})
	met['seed']=seed;return met
SUITE={'3.1A':dict(motion=0,obsr=1e-6,obsb=1e-6,seed=1),'3.1B':dict(motion=.08,obsr=.08,obsb=.03,seed=42),'3.1C':dict(motion=.15,obsr=.08,obsb=.03,seed=43),'3.1D':dict(motion=.08,obsr=.25,obsb=.10,seed=44),'3.1E':dict(motion=.08,obsr=.08,obsb=.03,visibility='reduced',seed=45),'3.1F':dict(motion=.08,obsr=.08,obsb=.03,laps=5,seed=46)}
def main():
	p=argparse.ArgumentParser();p.add_argument('--suite',action='store_true');p.add_argument('--experiment',choices=tuple(SUITE));a=p.parse_args(); keys=list(SUITE) if a.suite else [a.experiment or '3.1B'];out=[]
	for k in keys: out.append(simulate('exp_'+k.replace('.','_').lower(),**SUITE[k]))
	# 3.1G: five matched noisy seeds, summary only plus permanent representative run above.
	seeds=[101,102,103,104,105]; multi=[simulate('exp_3_1g_seed'+str(s),motion=.08,obsr=.08,obsb=.03,seed=s,artifacts=False) for s in seeds]; run=rid('exp_3_1g_multiseed'); sp=DATA/f'{run}.csv';
	with sp.open('x',newline='',encoding='utf8') as f:
		w=csv.DictWriter(f,fieldnames=['seed','odometry_position_rmse_m','ekf_position_rmse_m','runtime_s']);w.writeheader();[w.writerow({k:x[k] for k in w.fieldnames}) for x in multi]
	vals=[x['ekf_position_rmse_m'] for x in multi]; om=[x['odometry_position_rmse_m'] for x in multi]; summary={'experiment_id':'exp_3_1g_multiseed','run_id':run,'seeds':seeds,'ekf_position_rmse_mean_m':float(np.mean(vals)),'ekf_position_rmse_std_m':float(np.std(vals)),'odometry_position_rmse_mean_m':float(np.mean(om)),'odometry_position_rmse_std_m':float(np.std(om)),'csv':str(sp.relative_to(ROOT))};(DATA/f'{run}.json').write_text(json.dumps(summary,indent=2));out.append(summary)
	master=DATA/f'stage_4_summary_{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}.csv';
	with master.open('x',newline='',encoding='utf8') as f:
		w=csv.DictWriter(f,fieldnames=['label','run_id','odometry_position_rmse_m','ekf_position_rmse_m','landmark_rmse_m','runtime_s','result']);w.writeheader();[w.writerow({k:x.get(k) for k in w.fieldnames}) for x in out if 'label'in x]
	print(json.dumps({'runs':out,'master_summary':str(master)},indent=2))
if __name__=='__main__':main()
