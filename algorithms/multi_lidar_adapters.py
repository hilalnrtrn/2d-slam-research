"""Extrinsic-aware landmark adapters; protected FastSLAM/EKF sources unchanged.

Measurements stay in sensor coordinates. Sensor covariance stays native;
Jacobian propagation includes mounting translation and yaw. The EKF adapter
uses correlated landmark initialization required by this observation interface.
"""
import math
import numpy as np
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFSLAM
from simulator.robot import Pose
from simulator.landmark_observations import wrap


def inverse_landmark(robot,unit,z):
    sensor=unit.pose(robot);r,b=z;a=sensor.theta+b;c,s=math.cos(a),math.sin(a)
    t=robot.theta;dx=-math.sin(t)*unit.offset_x_m-math.cos(t)*unit.offset_y_m
    dy=math.cos(t)*unit.offset_x_m-math.sin(t)*unit.offset_y_m
    mean=np.array([sensor.x+r*c,sensor.y+r*s])
    Gx=np.array([[1.,0.,dx-r*s],[0.,1.,dy+r*c]])
    Gz=np.array([[c,-r*s],[s,r*c]])
    return mean,Gx,Gz


def measurement_model(robot,unit,mean):
    sensor=unit.pose(robot);dx,dy=mean[0]-sensor.x,mean[1]-sensor.y;q=dx*dx+dy*dy
    if q<=1e-20:raise ValueError('Zero sensor-to-landmark distance')
    r=math.sqrt(q);Hland=np.array([[dx/r,dy/r],[-dy/q,dx/q]])
    dt=np.array([-math.sin(robot.theta)*unit.offset_x_m-math.cos(robot.theta)*unit.offset_y_m,
                  math.cos(robot.theta)*unit.offset_x_m-math.sin(robot.theta)*unit.offset_y_m])
    Hrobot=np.column_stack([-Hland, -Hland@dt+np.array([0.,-1.])])
    return np.array([r,wrap(math.atan2(dy,dx)-sensor.theta)]),Hrobot,Hland


class ExtrinsicFastSLAM(FastSLAM):
    def update_native(self,unit,landmark_id,z,R):
        z=np.asarray(z,dtype=float);R=np.asarray(R,dtype=float)
        if not np.isfinite(z).all() or z[0]<=0 or not np.isfinite(R).all() or not np.allclose(R,R.T) or np.linalg.eigvalsh(R).min()<=0:
            raise ValueError('Invalid native measurement/covariance')
        existing=[]
        for i,p in enumerate(self.particles):
            if landmark_id in p.landmarks:existing.append(i)
            else:
                mean,_,J=inverse_landmark(p.pose,unit,z);P=J@R@J.T
                p.landmarks[landmark_id]=(mean,(P+P.T)/2)
        if not existing:return
        means=np.stack([self.particles[i].landmarks[landmark_id][0] for i in existing]);P=np.stack([self.particles[i].landmarks[landmark_id][1] for i in existing])
        poses=np.array([[s.x,s.y,s.theta] for i in existing for s in [unit.pose(self.particles[i].pose)]])
        delta=means-poses[:,:2];dx,dy=delta[:,0],delta[:,1];q=dx*dx+dy*dy
        if np.any(q<=1e-20) or not np.isfinite(P).all() or np.linalg.eigvalsh(P).min() < -1e-10:raise ValueError('Invalid conditional map')
        r=np.sqrt(q);H=np.empty_like(P);H[:,0,0],H[:,0,1]=dx/r,dy/r;H[:,1,0],H[:,1,1]=-dy/q,dx/q
        e=np.column_stack([z[0]-r,(z[1]-(np.arctan2(dy,dx)-poses[:,2])+math.pi)%(2*math.pi)-math.pi])
        S=H@P@H.transpose(0,2,1)+R;S=(S+S.transpose(0,2,1))/2
        try:L=np.linalg.cholesky(S)
        except np.linalg.LinAlgError as exc:raise ValueError('Non-PD native innovation covariance') from exc
        w=np.array([p.weight for p in self.particles]);logs=np.full(len(w),-np.inf);np.log(w,out=logs,where=w>0)
        whitened=np.linalg.solve(L,e[...,None])[...,0]
        logdet=2*np.log(np.diagonal(L,axis1=1,axis2=2)).sum(axis=1)
        logs[existing]+=-.5*((whitened**2).sum(axis=1)+logdet+2*math.log(2*math.pi))
        cross=P@H.transpose(0,2,1);K=np.linalg.solve(L.transpose(0,2,1),np.linalg.solve(L,cross.transpose(0,2,1))).transpose(0,2,1)
        updated=means+(K@e[...,None])[...,0];A=np.eye(2)-K@H;posterior=A@P@A.transpose(0,2,1)+K@R@K.transpose(0,2,1)
        posterior=(posterior+posterior.transpose(0,2,1))/2
        if not np.isfinite(updated).all() or np.linalg.eigvalsh(posterior).min() < -1e-10:raise ValueError('Invalid native posterior')
        for j,i in enumerate(existing):self.particles[i].landmarks[landmark_id]=(updated[j],posterior[j])
        if not np.isfinite(logs.max()):raise ValueError('No finite native log weights')
        raw=np.exp(logs-logs.max())
        for p,weight in zip(self.particles,raw/raw.sum()):p.weight=float(weight)


class ExtrinsicEKFSLAM(EKFSLAM):
    def update_native(self,unit,landmark_id,z,R):
        z=np.asarray(z,dtype=float);R=np.asarray(R,dtype=float)
        if not np.isfinite(z).all() or z[0]<=0 or not np.isfinite(R).all() or not np.allclose(R,R.T) or np.linalg.eigvalsh(R).min()<=0:
            raise ValueError('Invalid native measurement/covariance')
        if landmark_id not in self.indices:
            mean,Gx,Gz=inverse_landmark(self.pose(),unit,z);n=len(self.x)
            cross=self.P[:,:3]@Gx.T
            covariance=Gx@self.P[:3,:3]@Gx.T+Gz@R@Gz.T
            self.x=np.r_[self.x,mean];expanded=np.empty((n+2,n+2));expanded[:n,:n]=self.P;expanded[:n,n:]=cross;expanded[n:,:n]=cross.T;expanded[n:,n:]=covariance
            self.P=(expanded+expanded.T)/2;self.indices[landmark_id]=n;self.corrections+=1;return
        i=self.indices[landmark_id];prediction,Hr,Hl=measurement_model(self.pose(),unit,self.x[i:i+2])
        H=np.zeros((2,len(self.x)));H[:,:3]=Hr;H[:,i:i+2]=Hl
        e=z-prediction;e[1]=wrap(e[1]);S=H@self.P@H.T+R
        try:np.linalg.cholesky((S+S.T)/2)
        except np.linalg.LinAlgError as exc:raise ValueError('Non-PD EKF native innovation covariance') from exc
        K=np.linalg.solve(S,(self.P@H.T).T).T;self.x+=K@e;self.x[2]=wrap(self.x[2]);A=np.eye(len(self.x))-K@H
        self.P=A@self.P@A.T+K@R@K.T;self.P=(self.P+self.P.T)/2;self.corrections+=1
        if not self.finite() or np.linalg.eigvalsh(self.P).min() < -1e-9:raise ValueError('Invalid extrinsic EKF posterior')
