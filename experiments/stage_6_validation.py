"""Analytical FastSLAM regression tests and saved Stage 6 acceptance audit."""
import math
import numpy as np
from algorithms.fastslam import FastSLAM
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation as Z


def core_checks():
    checks=[]
    f=FastSLAM(Pose(1,2,.4),2,7,range_std=.08,bearing_std=.03)
    assert f.finite()
    z=Z(1,4,.2);f.update([z]);a=.6
    J=np.array([[math.cos(a),-4*math.sin(a)],[math.sin(a),4*math.cos(a)]])
    expected=J@np.diag([.08**2,.03**2])@J.T
    assert all(np.allclose(p.landmarks[1][1],expected,atol=1e-14) for p in f.particles)
    assert np.linalg.eigvalsh(expected).min()>=0 and f.finite()
    checks.append('Jacobian initialization, symmetry, PSD; finite before/after landmarks')
    # Equal residuals but different S: determinant must change normalized weights.
    f=FastSLAM(Pose(0,0,0),2,9,range_std=.1,bearing_std=.05)
    for p,scale in zip(f.particles,[.01,.4]):p.landmarks[1]=(np.array([2.,0.]),np.eye(2)*scale)
    expected_weights=[];posteriors=[]
    for p in f.particles:
        m,P=p.landmarks[1];H=np.array([[1.,0.],[0.,.5]])
        R=np.diag([.1**2,.05**2]);S=H@P@H.T+R;e=np.array([.1,.02])
        log=-.5*(e@np.linalg.solve(S,e)+np.linalg.slogdet(S)[1]+2*math.log(2*math.pi))
        expected_weights.append(math.exp(log))
        K=np.linalg.solve(S,(P@H.T).T).T
        posteriors.append((m+K@e,(np.eye(2)-K@H)@P))
    f.update([Z(1,2.1,.02)])
    expected_weights=np.array(expected_weights)/sum(expected_weights)
    assert np.allclose([p.weight for p in f.particles],expected_weights,rtol=1e-12)
    for p,(m,P) in zip(f.particles,posteriors):
        assert np.allclose(p.landmarks[1][0],m) and np.allclose(p.landmarks[1][1],P)
    checks.append('Full Gaussian analytical weights including particle-dependent logdet; scalar EKF oracle')
    # Wrapped angular residual must match a nearby angle across +/-pi.
    f=FastSLAM(Pose(0,0,math.pi-.01),1,1)
    f.particles[0].landmarks[1]=(np.array([2.,0.]),np.eye(2)*.1)
    f.update([Z(1,2,math.pi-.01)])
    assert f.finite() and np.linalg.norm(f.particles[0].landmarks[1][0]-[2,0])<.1
    checks.append('Bearing innovation wrapping')
    for target in ['x','y','theta','weight','mean','covariance']:
        f=FastSLAM(Pose(0,0,0),1,1);f.update([Z(1,2,0)])
        p=f.particles[0]
        if target in ['x','y','theta']:
            values=[0.,0.,0.];values[['x','y','theta'].index(target)]=float('nan');p.pose=Pose(*values)
        elif target=='weight':p.weight=float('nan')
        elif target=='mean':p.landmarks[1][0][0]=float('nan')
        else:p.landmarks[1][1][0,0]=float('nan')
        assert not f.finite(),target
    checks.append('Nonfinite x/y/theta/weights/means/covariances detected separately')
    for P in [np.eye(2)*-1,np.array([[0.,0.],[0.,0.]])]:
        f=FastSLAM(Pose(0,0,0),1,1,range_std=0,bearing_std=0)
        f.particles[0].landmarks[1]=(np.array([2.,0.]),P)
        try:f.update([Z(1,2,0)])
        except ValueError:pass
        else:raise AssertionError('Invalid/singular covariance was not explicitly rejected')
    checks.append('Indefinite landmark and singular innovation covariances explicitly rejected')
    a=FastSLAM(Pose(0,0,0),10,42);b=FastSLAM(Pose(0,0,0),10,42)
    for obj in [a,b]:
        for _ in range(8):obj.predict(.05,.01);obj.update([Z(1,3,.2)]);obj.resample()
    assert a.estimate_pose()==b.estimate_pose() and a.finite()
    a.particles[0].weight=.99
    for p in a.particles[1:]:p.weight=.01/9
    assert a.resample() and np.isclose(a.neff(),10)
    a.particles[0].landmarks[1][0][0]=999
    assert a.particles[-1].landmarks[1][0][0]!=999
    checks.append('Deterministic sequence; systematic resampling normalization and independent map copies')
    return {'result':'PASS','checks':checks}


if __name__=='__main__':
    import json
    print(json.dumps(core_checks(),indent=2))
