"""Analytical rigid-body geometry, native measurement Jacobians and regressions."""
import math
from dataclasses import replace
import numpy as np
from simulator.multi_lidar import (LidarUnit,scan_unit,landmark_packet,aggregate_packets,
    fov_union_deg,validate_units)
from simulator.sensor_degradation import Degradation
from simulator.robot import Pose
from simulator.environment import Environment
from simulator.landmark_observations import Landmark,LandmarkObservation
from algorithms.fastslam import FastSLAM
from algorithms.baseline import EKFConfig
from algorithms.multi_lidar_adapters import (ExtrinsicFastSLAM,ExtrinsicEKFSLAM,
    inverse_landmark,measurement_model)
from experiments.stage_6_validation import core_checks


def validate_stage8():
    checks=[];u=LidarUnit('front',1.,.5,-math.pi/2,beam_count=1,range_std_m=0)
    pose=u.pose(Pose(0,0,math.pi/2));assert np.allclose([pose.x,pose.y,pose.theta],[-.5,1,0])
    world=Environment();world.add_wall((10,-20),(10,20))
    packet=scan_unit(u,Pose(0,0,math.pi/2),world,1,101,0)
    ray=packet['rays'][0];assert abs(ray['range_m']-10.5)<1e-12
    assert np.allclose(ray['endpoint_world'],[10,1]) and np.allclose(packet['sensor_origin_robot'],[1,.5])
    checks.append('Nonzero mount SE(2), yaw, physical ray origin; analytical vertical wall distance10.5m')
    corridor=Environment();corridor.add_wall((-20,2),(20,2));corridor.add_wall((-20,-2),(20,-2))
    up=LidarUnit('up',0,.3,math.pi/2,beam_count=1,range_std_m=0)
    down=LidarUnit('down',0,.3,-math.pi/2,beam_count=1,range_std_m=0)
    assert abs(scan_unit(up,Pose(0,0,0),corridor,1,1,0)['rays'][0]['range_m']-1.7)<1e-12
    assert abs(scan_unit(down,Pose(0,0,0),corridor,1,1,0)['rays'][0]['range_m']-2.3)<1e-12
    missing=scan_unit(replace(up,max_range_m=1),Pose(0,0,0),corridor,1,1,0)
    assert missing['rays'][0]['range_m'] is None
    checks.append('Independent corridor views1.7/2.3m, maximum range and missing returns')
    assert abs(fov_union_deg([LidarUnit('a',yaw_rad=-math.pi/6,fov_rad=2*math.pi/3),LidarUnit('b',yaw_rad=math.pi/6,fov_rad=2*math.pi/3)])-180)<1e-10
    assert abs(fov_union_deg([LidarUnit('a'),LidarUnit('b',yaw_rad=math.pi)])-360)<1e-10
    periodic=LidarUnit('360',fov_rad=2*math.pi,beam_count=120)
    p=scan_unit(periodic,Pose(0,0,0),world,1,1,0)
    assert len(p['rays'])==120 and len({round(x['angle_sensor_rad'],10) for x in p['rays']})==120
    try:validate_units([u,u])
    except ValueError:pass
    else:raise AssertionError('Duplicate sensor IDs accepted')
    checks.append('Analytical overlapping FOV union; periodic360deg without duplicate endpoint; unique physical IDs')
    noise=LidarUnit('n',0,0,0,beam_count=1)
    a=scan_unit(noise,Pose(0,0,0),world,1,101,0);b=scan_unit(noise,Pose(0,0,0),world,1,101,0)
    c=scan_unit(replace(noise,sensor_id='other'),Pose(0,0,0),world,1,101,0)
    assert a['rays']==b['rays'] and a['rays'][0]['range_m']!=c['rays'][0]['range_m']
    fused,duplicates=aggregate_packets([a,a,c],'A');assert len(fused)==2 and duplicates==1
    off=scan_unit(replace(noise,enabled=False),Pose(0,0,0),world,1,101,0)
    assert not off['active'] and off['raycast_runtime_s']==0 and all(r['status']=='DISABLED' for r in off['rays'])
    temporary=replace(noise,degradation=Degradation(failure_start_s=8,failure_end_s=16))
    assert not scan_unit(temporary,Pose(0,0,0),world,8,101,79)['active'] and scan_unit(temporary,Pose(0,0,0),world,16,101,159)['active']
    checks.append('Determinism, independent sensor noise, source-key deduplication, disable/enable/recovery')
    wall=Environment();wall.add_wall((2,-5),(2,5))
    assert not landmark_packet(noise,Pose(0,0,0),wall,[Landmark(1,3,0)],1,101,0)['observations']
    visible=landmark_packet(noise,Pose(0,0,0),world,[Landmark(1,3,0)],1,101,0)
    assert len(visible['observations'])==1
    fused,dup=aggregate_packets([visible,visible],'B');assert len(fused)==1 and dup==1
    checks.append('Mount-specific landmark FOV/range/line-of-sight and native source identity')
    # Analytic Jacobians against central finite differences, independent of filters.
    robot=Pose(1.2,2.4,.6);mount=LidarUnit('offset',.7,-.4,.35);z=np.array([4.,-.2]);mu,Gx,Gz=inverse_landmark(robot,mount,z)
    expected,Hx,Hm=measurement_model(robot,mount,mu);assert np.allclose(expected,z)
    eps=1e-6
    def diff(a,b):
        d=a-b;d[1]=(d[1]+math.pi)%(2*math.pi)-math.pi;return d/(2*eps)
    for j in range(3):
        plus=np.array([robot.x,robot.y,robot.theta]);minus=plus.copy();plus[j]+=eps;minus[j]-=eps
        numeric=diff(measurement_model(Pose(*plus),mount,mu)[0],measurement_model(Pose(*minus),mount,mu)[0])
        assert np.allclose(numeric,Hx[:,j],atol=1e-7)
        num=(inverse_landmark(Pose(*plus),mount,z)[0]-inverse_landmark(Pose(*minus),mount,z)[0])/(2*eps)
        assert np.allclose(num,Gx[:,j],atol=1e-7)
    for j in range(2):
        plus=mu.copy();minus=mu.copy();plus[j]+=eps;minus[j]-=eps
        assert np.allclose(diff(measurement_model(robot,mount,plus)[0],measurement_model(robot,mount,minus)[0]),Hm[:,j],atol=1e-7)
        plus=z.copy();minus=z.copy();plus[j]+=eps;minus[j]-=eps
        assert np.allclose((inverse_landmark(robot,mount,plus)[0]-inverse_landmark(robot,mount,minus)[0])/(2*eps),Gz[:,j],atol=1e-7)
    checks.append('Native observation/inverse Jacobians: robot pose, landmark and sensor covariance; numerical finite-difference oracle')
    R=np.diag([.05**2,.03**2]);zero=LidarUnit('center',0,0,0)
    original=FastSLAM(robot,5,42,range_std=.05,bearing_std=.03);adapter=ExtrinsicFastSLAM(robot,5,42,range_std=.05,bearing_std=.03)
    for k in range(5):
        original.predict(.05,.01);adapter.predict(.05,.01);obs=LandmarkObservation(1,4+.01*k,.2)
        original.update([obs]);adapter.update_native(zero,1,[obs.range_m,obs.bearing_rad],R)
        for p,q in zip(original.particles,adapter.particles):
            assert p.pose==q.pose and abs(p.weight-q.weight)<1e-11
            assert np.allclose(p.landmarks[1][0],q.landmarks[1][0],atol=1e-12) and np.allclose(p.landmarks[1][1],q.landmarks[1][1],atol=1e-12)
    checks.append('Zero-extrinsic FastSLAM adapter equals protected corrected core, including full Gaussian weights')
    native=ExtrinsicFastSLAM(robot,2,42);expected_weights=[];expected_maps=[]
    for p,scale in zip(native.particles,[.01,.4]):
        mean=mu+np.array([.1,-.1]);P=np.eye(2)*scale;p.landmarks[1]=(mean.copy(),P.copy())
        prediction,_,H=measurement_model(p.pose,mount,mean);e=z-prediction;e[1]=(e[1]+math.pi)%(2*math.pi)-math.pi
        S=H@P@H.T+R;expected_weights.append(math.exp(-.5*(e@np.linalg.solve(S,e)+np.linalg.slogdet(S)[1]+2*math.log(2*math.pi))))
        K=np.linalg.solve(S,(P@H.T).T).T;expected_maps.append((mean+K@e,(np.eye(2)-K@H)@P))
    native.update_native(mount,1,z,R)
    assert np.allclose([p.weight for p in native.particles],np.array(expected_weights)/sum(expected_weights),rtol=1e-12)
    for p,(mean,P) in zip(native.particles,expected_maps):
        assert np.allclose(p.landmarks[1][0],mean) and np.allclose(p.landmarks[1][1],P)
    checks.append('Nonzero-extrinsic Gaussian logdet/conditional EKF against independent scalar oracle')
    ek=ExtrinsicEKFSLAM(robot,EKFConfig(.004,.004,.05,.03));ek.P=np.diag([.1,.2,.05]);prior=ek.P.copy();ek.update_native(mount,1,z,R)
    assert np.allclose(ek.x[3:],mu) and np.allclose(ek.P[:3,3:],prior@Gx.T)
    assert np.allclose(ek.P[3:,3:],Gx@prior@Gx.T+Gz@R@Gz.T)
    ek.update_native(mount,1,z,R);assert ek.finite() and np.linalg.eigvalsh(ek.P).min()>-1e-10
    checks.append('Extrinsic EKF correlated landmark initialization and Joseph correction; joint PSD')
    return {'result':'PASS','checks':checks,'protected_core_mathematics':core_checks()}


if __name__=='__main__':
    import json
    print(json.dumps(validate_stage8(),indent=2))
