"""Educational known-data-association EKF-SLAM baseline."""
from dataclasses import dataclass
import math
import numpy as np
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation, wrap

@dataclass(frozen=True)
class EKFConfig:
	motion_s_std: float; motion_theta_std: float; range_std: float; bearing_std: float

class EKFSLAM:
	"""Joint [x,y,theta,lm1x,lm1y,...] EKF; true landmark positions are never stored."""
	def __init__(self, pose: Pose, config: EKFConfig):
		self.x=np.array([pose.x,pose.y,pose.theta],float); self.P=np.diag([1e-9,1e-9,1e-9]); self.config=config; self.indices={}; self.predictions=0; self.corrections=0
	def pose(self)->Pose: return Pose(*self.x[:3])
	def predict(self, ds: float, dtheta: float):
		t=self.x[2]
		if abs(dtheta)<1e-10: dx,dy=ds*math.cos(t),ds*math.sin(t); a=ds
		else:
			r=ds/dtheta; dx=r*(math.sin(t+dtheta)-math.sin(t)); dy=-r*(math.cos(t+dtheta)-math.cos(t)); a=r
		self.x[0]+=dx; self.x[1]+=dy; self.x[2]=wrap(self.x[2]+dtheta)
		G=np.eye(len(self.x)); G[0,2]=-a*(math.cos(t)-math.cos(t+dtheta)) if abs(dtheta)>=1e-10 else -ds*math.sin(t); G[1,2]=a*(math.sin(t+dtheta)-math.sin(t)) if abs(dtheta)>=1e-10 else ds*math.cos(t)
		Q=np.diag([self.config.motion_s_std**2,self.config.motion_s_std**2,self.config.motion_theta_std**2]); R=np.zeros_like(self.P); R[:3,:3]=Q
		self.P=G@self.P@G.T+R; self.P=(self.P+self.P.T)/2; self.predictions+=1
	def update(self, obs: LandmarkObservation):
		if obs.id not in self.indices: self._initialize(obs); return
		i=self.indices[obs.id]; dx=self.x[i]-self.x[0]; dy=self.x[i+1]-self.x[1]; q=dx*dx+dy*dy
		if q<1e-12:return
		r=math.sqrt(q); zhat=np.array([r,wrap(math.atan2(dy,dx)-self.x[2])]); H=np.zeros((2,len(self.x)))
		H[:,0:3]=[[-dx/r,-dy/r,0],[dy/q,-dx/q,-1]]; H[:,i:i+2]=[[dx/r,dy/r],[-dy/q,dx/q]]
		innov=np.array([obs.range_m-zhat[0],wrap(obs.bearing_rad-zhat[1])]); V=np.diag([self.config.range_std**2,self.config.bearing_std**2]); S=H@self.P@H.T+V
		K=np.linalg.solve(S,(self.P@H.T).T).T; self.x+=K@innov; self.x[2]=wrap(self.x[2]); I=np.eye(len(self.x)); self.P=(I-K@H)@self.P@(I-K@H).T+K@V@K.T; self.P=(self.P+self.P.T)/2; self.corrections+=1
	def _initialize(self, obs: LandmarkObservation):
		a=self.x[2]+obs.bearing_rad; lx=self.x[0]+obs.range_m*math.cos(a); ly=self.x[1]+obs.range_m*math.sin(a); n=len(self.x)
		self.x=np.r_[self.x,lx,ly]; expanded=np.zeros((n+2,n+2)); expanded[:n,:n]=self.P; expanded[n:,n:]=np.diag([10.,10.]); self.P=expanded; self.indices[obs.id]=n; self.corrections+=1
	def landmarks(self): return {k:(self.x[i],self.x[i+1]) for k,i in self.indices.items()}
	def finite(self): return bool(np.all(np.isfinite(self.x)) and np.all(np.isfinite(self.P)) and np.allclose(self.P,self.P.T,atol=1e-8))
