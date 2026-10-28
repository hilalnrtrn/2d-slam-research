"""Analytical adapter checks; no completed Stage1-6 experiments rerun."""
import copy
import math
import numpy as np
from simulator.sensor_degradation import Degradation, DegradationInjector
from simulator.robot import Pose
from simulator.landmark_observations import LandmarkObservation
from algorithms.fastslam import FastSLAM
from experiments.stage_6_validation import core_checks


def validate_framework():
    checks=[]
    clean=DegradationInjector(Degradation(),101,'A')
    event=clean.apply(3,.2,1,7)
    assert event['range_m']==3 and abs(event['bearing_rad']-.2)<1e-14 and event['status']=='VALID'
    assert clean.apply(None,.3,1,2)['status']=='NO_RETURN'
    checks.append('Clean identity and natural no-return preservation')
    for bias in [-.2,.2]:
        obj=DegradationInjector(Degradation(range_bias_m=bias,bearing_bias_rad=.05),101,'B')
        e=obj.apply(3,math.pi-.01,1,7)
        assert abs(e['range_m']-(3+bias))<1e-14 and abs(e['bearing_rad']-(-math.pi+.04))<1e-14
    checks.append('Signed range/bearing bias and angle wrapping')
    profile=Degradation(range_std_m=.1,bearing_std_rad=.02,dropout_rate=.2,outlier_rate=.1)
    a=DegradationInjector(profile,103,'B');b=DegradationInjector(profile,103,'B')
    values=[a.apply(3,.2,1,i) for i in range(4000)]
    assert values==[b.apply(3,.2,1,i) for i in range(4000)]
    gaussian=np.array([e['gaussian_range_error_m'] for e in values])
    assert abs(gaussian.mean())<.01 and abs(gaussian.std()-.1)<.01
    assert abs(np.mean([e['is_dropout'] for e in values])-.2)<.03
    assert abs(np.mean([e['is_outlier'] for e in values])-.1)<.03
    for e in values:
        if e['status']=='VALID' and e['is_outlier']:assert e['range_m']-3-e['gaussian_range_error_m']>=2
    checks.append('Reproducible independent RNG streams; measured Gaussian/mask statistics; explicit gross-error flags')
    none=DegradationInjector(Degradation(dropout_rate=1),4,'A')
    assert all(none.apply(3,0,1,i)['status']=='DROPOUT' for i in range(5))
    none=DegradationInjector(Degradation(range_bias_m=-4),4,'A')
    assert none.apply(3,0,1,0)['status']=='INVALID_RANGE'
    checks.append('100% dropout and invalid-range censoring explicitly labeled')
    failure=DegradationInjector(Degradation(failure_start_s=2,failure_end_s=4),1,'B')
    assert [failure.apply(3,0,t,1)['status'] for t in [1.9,2,3.9,4]]==['VALID','FAILURE','FAILURE','VALID']
    fs=FastSLAM(Pose(0,0,0),10,3)
    fs.update([LandmarkObservation(1,3,.2)])
    old=copy.deepcopy(fs.particles)
    for _ in range(8):fs.predict(.05,.01)
    assert fs.finite() and fs.particles[0].pose!=old[0].pose
    for p,q in zip(fs.particles,old):
        assert np.array_equal(p.landmarks[1][0],q.landmarks[1][0]) and np.array_equal(p.landmarks[1][1],q.landmarks[1][1])
        assert p.weight==q.weight
    checks.append('Failure interval boundaries/recovery; prediction continues while maps/weights remain unchanged without updates')
    return {'result':'PASS','adapter_checks':checks,'corrected_fastslam_tests':core_checks()}


if __name__=='__main__':
    import json
    print(json.dumps(validate_framework(),indent=2))
