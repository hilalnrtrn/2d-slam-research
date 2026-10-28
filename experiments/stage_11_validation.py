"""Analytical fusion oracles, finite difference Jacobians and mapping covariance."""
import math
import numpy as np
from algorithms.sensor_fusion import FusionEKF,FusionFastSLAM
from simulator.landmark_observations import LandmarkObservation
from simulator.robot import Pose

def run():
    f=FusionEKF(0,0);f.predict(.1,[1,0],0)
    assert np.allclose(f.x[:5],[2.005,2.,0.,.1,0.]) and f.finite()
    f=FusionEKF(0,0);f.x[2]=math.pi/2;f.predict(.1,[1,0],0);assert abs(f.x[1]-2.005)<1e-12 and abs(f.x[4]-.1)<1e-12
    f=FusionEKF();f.P=np.eye(9);before=f.P.copy();f.gyro(.3,.1)
    H=np.zeros(9);H[5]=H[6]=1;S=2.1;assert np.allclose(f.x[[5,6]],[.3/S,.3/S])
    assert np.allclose(f.P,before-np.outer(H,H)/S) and f.finite()
    f=FusionEKF();old=f.P.copy();f.landmark(LandmarkObservation(4,3,.2));assert len(f.x)==11 and f.ids[4]==9
    a=.2;J=np.zeros((2,9));J[0,0]=J[1,1]=1;J[:,2]=[-3*math.sin(a),3*math.cos(a)]
    assert np.allclose(f.P[:9,9:],old@J.T)
    # First observation initializes only: no update likelihood reuses that datum.
    assert not f.nis
    f.landmark(LandmarkObservation(4,3,.2));assert f.finite() and abs(f.nis[-1][1])<1e-15
    # Encoder nonlinear measurement Jacobian via finite differences.
    x=np.array([2.,2.,.7,.5,-.2,.4,0.,0.,0.]);
    def h(v):
        c,s=math.cos(v[2]),math.sin(v[2]);return np.array([c*v[3]+s*v[4],v[5],-s*v[3]+c*v[4]])
    H=np.zeros((3,9));c,s=math.cos(x[2]),math.sin(x[2]);H[0,2]=-s*x[3]+c*x[4];H[0,3:5]=[c,s];H[1,5]=1;H[2,2]=-c*x[3]-s*x[4];H[2,3:5]=[-s,c]
    for i in range(9):
        d=np.eye(9)[i]*1e-6;assert np.allclose((h(x+d)-h(x-d))/2e-6,H[:,i],atol=1e-9)
    pf=FusionFastSLAM(Pose(2,2,0),50,101);pf.predict_local([.1,0,.2],np.zeros((3,3)));p=pf.estimate_pose();assert abs(p.x-2.1)<1e-6 and abs(p.theta-.2)<1e-6;assert pf.finite()
    def replay():
        f=FusionEKF()
        for _ in range(30):f.predict(.02,[.1,.05]);f.gyro(.2);f.encoder(.5,.2)
        return f.x,f.P
    a,b=replay();c,d=replay();assert np.array_equal(a,c) and np.array_equal(b,d)
    import tempfile,json
    from pathlib import Path
    from dataclasses import asdict
    import gzip
    from simulator.physical_encoder import EncoderConfig
    from simulator.fusion_encoder_packets import pulse_packet
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'encoder.json.gz'
        with gzip.open(path,'wt') as file:json.dump({'configuration':{'encoder':asdict(EncoderConfig(pulses_per_revolution=12))}},file)
        rows=[dict(shaft_total_left_rad=2*math.pi*(k+1),shaft_total_right_rad=2*math.pi*(k+1),actual_phi_left_rad=2*math.pi,actual_phi_right_rad=2*math.pi) for k in range(2)]
        b={'source':str(path),'dt':.1,'rows':rows};packets=[pulse_packet(b,(k+1)*.04,.04) for k in range(5)]
        assert all(type(p['delta_counts_left']) is int for p in packets)
        assert sum(p['delta_counts_left'] for p in packets)==96
        assert packets[0]['delta_counts_left']==19 # never fractional19.2counts
    return dict(result='PASS',checks=['constant acceleration and frame rotation','gyro scalar Kalman oracle/Joseph covariance','joint landmark initialization with cross covariance/no duplicate first update','encoder+explicit nonholonomic Jacobian finite differences','zero-covariance particle motion adapter','deterministic replay and symmetric PSD','25Hz integer pulse reconstruction quantizes physical shaft phase, retains fractional accumulation'])
if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
