"""FastSLAM 1.0: full Gaussian weights and conditional landmark EKFs.

Batch linear algebra retains the public particle/map data structures.
Invalid observation covariances raise explicitly; no silent particle rejection.
"""
from dataclasses import dataclass, field
import math, random
import numpy as np
from simulator.robot import Pose
from simulator.landmark_observations import wrap

@dataclass
class Particle:
    pose: Pose
    weight: float = 1.0
    landmarks: dict = field(default_factory=dict)

class FastSLAM:
    def __init__(self, pose, count, seed, motion_std=.02, range_std=.08, bearing_std=.03, threshold=.5):
        if count < 1 or not 0 <= threshold <= 1:
            raise ValueError('Invalid particle count or ESS threshold')
        if not all(math.isfinite(s) and s >= 0 for s in (motion_std, range_std, bearing_std)):
            raise ValueError('Noise standard deviations must be finite and nonnegative')
        self.rng=random.Random(seed)
        self.motion_std,self.range_std,self.bearing_std=motion_std,range_std,bearing_std
        self.threshold=threshold
        self.particles=[Particle(pose,1/count) for _ in range(count)]
        self.resamples=0

    def predict(self, ds, dt):
        for p in self.particles:
            s=ds+self.rng.gauss(0,abs(ds)*self.motion_std)
            a=dt+self.rng.gauss(0,max(abs(dt),.01)*self.motion_std)
            t=p.pose.theta
            if abs(a)<1e-10:
                x,y=p.pose.x+s*math.cos(t),p.pose.y+s*math.sin(t)
            else:
                r=s/a
                x=p.pose.x+r*(math.sin(t+a)-math.sin(t))
                y=p.pose.y-r*(math.cos(t+a)-math.cos(t))
            p.pose=Pose(x,y,wrap(t+a))

    def update(self, observations):
        weights=np.array([p.weight for p in self.particles])
        if not np.isfinite(weights).all() or np.any(weights<0) or weights.sum()<=0:
            raise ValueError('Invalid prior weights')
        logs=np.full(len(weights),-np.inf)
        np.log(weights,out=logs,where=weights>0)
        R=np.diag([self.range_std**2,self.bearing_std**2])
        for z in observations:
            if not all(math.isfinite(v) for v in (z.range_m,z.bearing_rad)) or z.range_m<=0:
                raise ValueError('Expected positive finite range and finite bearing')
            existing=[]
            for i,p in enumerate(self.particles):
                if z.id in p.landmarks:
                    existing.append(i)
                else:
                    a=p.pose.theta+z.bearing_rad
                    c,s=math.cos(a),math.sin(a)
                    J=np.array([[c,-z.range_m*s],[s,z.range_m*c]])
                    P=J@R@J.T
                    p.landmarks[z.id]=(np.array([p.pose.x+z.range_m*c,p.pose.y+z.range_m*s]),(P+P.T)/2)
            if not existing:
                continue
            means=np.stack([self.particles[i].landmarks[z.id][0] for i in existing])
            P=np.stack([self.particles[i].landmarks[z.id][1] for i in existing])
            poses=np.array([[self.particles[i].pose.x,self.particles[i].pose.y,self.particles[i].pose.theta] for i in existing])
            delta=means-poses[:,:2];dx,dy=delta[:,0],delta[:,1];q=dx*dx+dy*dy
            if not np.isfinite(P).all() or not np.isfinite(means).all() or np.any(q<=1e-20):
                raise ValueError('Invalid landmark state or zero predicted range')
            if not np.allclose(P,P.transpose(0,2,1),atol=1e-10) or np.linalg.eigvalsh(P).min() < -1e-10:
                raise ValueError('Landmark covariance must be symmetric PSD')
            r=np.sqrt(q);H=np.empty_like(P)
            H[:,0,0],H[:,0,1]=dx/r,dy/r
            H[:,1,0],H[:,1,1]=-dy/q,dx/q
            e=np.column_stack([z.range_m-r,(z.bearing_rad-(np.arctan2(dy,dx)-poses[:,2])+math.pi)%(2*math.pi)-math.pi])
            S=H@P@H.transpose(0,2,1)+R;S=(S+S.transpose(0,2,1))/2
            if not np.isfinite(S).all():
                raise ValueError('Nonfinite innovation covariance')
            try:
                L=np.linalg.cholesky(S)
            except np.linalg.LinAlgError as exc:
                raise ValueError('Innovation covariance is not positive definite; noiseless experiments require a documented estimator noise floor') from exc
            whitened=np.linalg.solve(L,e[...,None])[...,0]
            logdet=2*np.log(np.diagonal(L,axis1=1,axis2=2)).sum(axis=1)
            logs[existing]+=-.5*((whitened**2).sum(axis=1)+logdet+2*math.log(2*math.pi))
            cross=P@H.transpose(0,2,1)
            K=np.linalg.solve(L.transpose(0,2,1),np.linalg.solve(L,cross.transpose(0,2,1))).transpose(0,2,1)
            updated=means+(K@e[...,None])[...,0]
            A=np.eye(2)-K@H
            posterior=A@P@A.transpose(0,2,1)+K@R@K.transpose(0,2,1)
            posterior=(posterior+posterior.transpose(0,2,1))/2
            if not np.isfinite(posterior).all() or np.linalg.eigvalsh(posterior).min() < -1e-10:
                raise ValueError('Invalid posterior covariance')
            for j,i in enumerate(existing):
                self.particles[i].landmarks[z.id]=(updated[j],posterior[j])
        maximum=logs.max()
        if not np.isfinite(maximum):
            raise ValueError('No finite particle log likelihood')
        raw=np.exp(logs-maximum)
        for p,w in zip(self.particles,raw/raw.sum()):
            p.weight=float(w)

    def neff(self):
        return 1/sum(p.weight*p.weight for p in self.particles)

    def resample(self):
        if self.neff()>=self.threshold*len(self.particles):
            return False
        c=np.cumsum([p.weight for p in self.particles]);n=len(c)
        indices=np.minimum(np.searchsorted(c,self.rng.random()/n+np.arange(n)/n),n-1)
        self.particles=[Particle(self.particles[i].pose,1/n,{k:(m.copy(),P.copy()) for k,(m,P) in self.particles[i].landmarks.items()}) for i in indices]
        self.resamples+=1
        return True

    def estimate_pose(self):
        return Pose(sum(p.weight*p.pose.x for p in self.particles),sum(p.weight*p.pose.y for p in self.particles),math.atan2(sum(p.weight*math.sin(p.pose.theta) for p in self.particles),sum(p.weight*math.cos(p.pose.theta) for p in self.particles)))

    def estimate_map(self):
        best=max(self.particles,key=lambda p:p.weight)
        return {k:v[0].copy() for k,v in best.landmarks.items()}

    def finite(self):
        for p in self.particles:
            if not all(math.isfinite(v) for v in (p.pose.x,p.pose.y,p.pose.theta,p.weight)):
                return False
            for mean,covariance in p.landmarks.values():
                if not np.isfinite(mean).all() or not np.isfinite(covariance).all():
                    return False
        return True
