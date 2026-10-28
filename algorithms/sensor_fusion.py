"""Isolated planar inertial/encoder joint-map EKF and FastSLAM motion adapter.

State=[x,y,theta,vx_world,vy_world,omega,bg,bax_body,bay_body,landmarks...].
Acceleration is a noisy control, gyro is z=omega+bg, encoder measures forward
body velocity and omega. Each datum enters once. Biases random walks. Horizontal
level plane, calibrated center-mounted IMU. Map initialized with full joint
robot/landmark cross covariance. Known initial pose/velocity, uncertain biases.
"""
import math
import numpy as np
from algorithms.fastslam import FastSLAM
from simulator.robot import Pose
from simulator.landmark_observations import wrap

class FusionEKF:
    def __init__(self,vx=.55,vy=0.):
        self.x=np.array([2.,2.,0.,vx,vy,0.,0.,0.,0.]);self.P=np.diag([1e-6,1e-6,1e-6,.02**2,.02**2,.5**2,.03**2,.08**2,.08**2]);self.ids={};self.nis=[];self.updates={}
    def predict(self,dt,accel=None,accel_std=.05):
        if dt<=0:raise ValueError('positive time required')
        n=len(self.x);F=np.eye(n);theta=self.x[2];c,s=math.cos(theta),math.sin(theta)
        ax,ay=(accel if accel is not None else (0.,0.));ab=np.array([ax-self.x[7],ay-self.x[8]]) if accel is not None else np.zeros(2)
        R=np.array([[c,-s],[s,c]]);aw=R@ab
        F[0,3]=F[1,4]=dt;F[2,5]=dt
        G=np.zeros((n,2))
        if accel is not None:
            d=R@np.array([-ab[1],ab[0]])
            F[0:2,2]=.5*dt*dt*d;F[3:5,2]=dt*d
            F[0:2,7:9]=-.5*dt*dt*R;F[3:5,7:9]=-dt*R
            G[0:2]=.5*dt*dt*R;G[3:5]=dt*R
        self.x[:2]+=self.x[3:5]*dt+.5*aw*dt*dt;self.x[3:5]+=aw*dt;self.x[2]=wrap(self.x[2]+self.x[5]*dt)
        Q=np.zeros((n,n));Q[:9,:9]=np.diag([1e-8,1e-8,1e-7,.08**2,.08**2,.8**2,.001**2,.003**2,.003**2])*dt
        # Unmeasured acceleration handled by velocity process noise; no GT input.
        self.P=F@self.P@F.T+Q+G@(np.eye(2)*accel_std**2)@G.T;self.P=(self.P+self.P.T)/2
    def update(self,z,h,H,R,sensor,bearing_index=None):
        z=np.asarray(z);e=z-np.asarray(h)
        if bearing_index is not None:e[bearing_index]=wrap(e[bearing_index])
        S=H@self.P@H.T+R;S=(S+S.T)/2;L=np.linalg.cholesky(S)
        cross=self.P@H.T;K=np.linalg.solve(S,cross.T).T
        self.nis.append((sensor,float(e@np.linalg.solve(S,e)),len(e)));self.updates[sensor]=self.updates.get(sensor,0)+1
        self.x+=K@e;self.x[2]=wrap(self.x[2]);A=np.eye(len(self.x))-K@H
        self.P=A@self.P@A.T+K@R@K.T;self.P=(self.P+self.P.T)/2
    def gyro(self,z,variance=.01**2):
        H=np.zeros((1,len(self.x)));H[0,5]=H[0,6]=1
        self.update([z],[self.x[5]+self.x[6]],H,np.array([[variance]]),'gyro')
    def encoder(self,v,w,velocity_std=.03,omega_std=.05):
        th=self.x[2];c,s=math.cos(th),math.sin(th);vx,vy=self.x[3:5]
        # Third row is an explicit soft nonholonomic model constraint, not a
        # second independent encoder reading; valid for longitudinal-slip model.
        H=np.zeros((3,len(self.x)));H[0,2]=-s*vx+c*vy;H[0,3:5]=[c,s];H[1,5]=1
        H[2,2]=-c*vx-s*vy;H[2,3:5]=[-s,c]
        self.update([v,w,0.],[c*vx+s*vy,self.x[5],-s*vx+c*vy],H,np.diag([velocity_std**2,omega_std**2,.05**2]),'encoder+nonholonomic')
    def landmark(self,z,range_std=.05,bearing_std=.03):
        R=np.diag([range_std**2,bearing_std**2]);n=len(self.x)
        if z.id not in self.ids:
            a=self.x[2]+z.bearing_rad;c,s=math.cos(a),math.sin(a);r=z.range_m
            J=np.zeros((2,n));J[0,0]=J[1,1]=1;J[:,2]=[-r*s,r*c];Jz=np.array([[c,-r*s],[s,r*c]])
            cross=self.P@J.T;new=J@self.P@J.T+Jz@R@Jz.T
            self.P=np.block([[self.P,cross],[cross.T,new]]);self.x=np.r_[self.x,[self.x[0]+r*c,self.x[1]+r*s]];self.ids[z.id]=n
            return
        i=self.ids[z.id];dx,dy=self.x[i:i+2]-self.x[:2];q=dx*dx+dy*dy
        if q<1e-16:raise ValueError('zero landmark range')
        r=math.sqrt(q);H=np.zeros((2,n));H[0,:2]=[-dx/r,-dy/r];H[1,:3]=[dy/q,-dx/q,-1];H[0,i:i+2]=[dx/r,dy/r];H[1,i:i+2]=[-dy/q,dx/q]
        self.update([z.range_m,z.bearing_rad],[r,wrap(math.atan2(dy,dx)-self.x[2])],H,R,'landmark',1)
    def finite(self):
        return bool(np.isfinite(self.x).all() and np.isfinite(self.P).all() and np.allclose(self.P,self.P.T,atol=1e-9) and np.linalg.eigvalsh(self.P).min()>-1e-8)

class FusionFastSLAM(FastSLAM):
    """Conditional map core unchanged; Gaussian3D local motion adapter.

    Front-end has no landmark feedback. Posterior velocity uncertainty is used
    for approximate independent increments; temporal control correlations are
    omitted. Hence an explicitly approximate cascaded architecture, not joint
    optimal inertial FastSLAM or calibrated particle uncertainty.
    """
    def predict_local(self,mean,covariance):
        covariance=(covariance+covariance.T)/2
        if np.linalg.eigvalsh(covariance).min()<-1e-10:raise ValueError('indefinite motion covariance')
        L=np.linalg.cholesky(covariance+np.eye(3)*1e-15)
        for p in self.particles:
            dx,dy,da=np.asarray(mean)+L@np.array([self.rng.gauss(0,1) for _ in range(3)])
            c,s=math.cos(p.pose.theta),math.sin(p.pose.theta)
            p.pose=Pose(p.pose.x+c*dx-s*dy,p.pose.y+s*dx+c*dy,wrap(p.pose.theta+da))
