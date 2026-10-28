"""Fault schedule, observable gating and recovery analytical checks."""
import math
import numpy as np
from simulator.combined_sensor_failures import Fault,FaultInjector,scenarios
from algorithms.robust_sensor_fusion import GatedFusionEKF,classify_recovery
from experiments.stage_12_inputs import runtime_view

def run():
    f=Fault('a','gyro','bias',1,2,.1);assert not f.active(.99) and f.active(1) and not f.active(2)
    inj=FaultInjector([f],101);assert inj.apply('gyro',0,1)[0]==.1 and inj.apply('gyro',0,2)[0]==0 and inj.apply('accel_x',0,1)[0]==0
    independent=[Fault('left','encoder_left','dropout',0,10,0,.5),Fault('gyro','gyro','dropout',0,10,0,.5)]
    correlated=[Fault('left','encoder_left','dropout',0,10,0,.5,'bus'),Fault('gyro','gyro','dropout',0,10,0,.5,'bus')]
    a=FaultInjector(independent,1);b=FaultInjector(correlated,1);match=0
    for k in range(1,400):
        t=k*.02;match+=a.apply('encoder_left',1,t)[1]==a.apply('gyro',1,t)[1]
        assert b.apply('encoder_left',1,t)[1]==b.apply('gyro',1,t)[1]
    assert 130<match<270
    def replay():
        inj=FaultInjector([Fault('rw','gyro','random_walk',0,3,.01),Fault('out','landmark','outlier',0,3,2,.2)],101)
        return [(inj.apply('gyro',0,(i+1)*.02),inj.apply('landmark',3,(i+1)*.02)) for i in range(100)]
    assert replay()==replay()
    # RW coefficients: variance of1s increments q²T across independent seeds.
    values=[]
    for seed in range(400):
        inj=FaultInjector([Fault('rw','gyro','random_walk',0,2,.02)],seed)
        for k in range(50):v,_,_=inj.apply('gyro',0,(k+1)*.02)
        values.append(v)
    assert abs(np.var(values,ddof=1)/.0004-1)<.2
    thresholds={'gyro':10.827566,'encoder+nonholonomic':16.266236,'landmark':13.815511};f=GatedFusionEKF(thresholds,0,0);f.context=(.02,1,'gyro',None);before=f.x.copy();f.gyro(100.)
    assert not f.decisions[-1]['accepted'] and np.array_equal(f.x,before)
    f.gyro(0.);assert f.decisions[-1]['accepted'] and f.finite()
    # Missing-packet whitelist never contains fault/truth/oracle fields.
    v=runtime_view(dict(sensor='imu',value=[1,2,3],offline_annotations='secret',gt=[1,2],fault_id='secret',oracle=True));assert set(v)=={'sensor','value'}
    healthy=[dict(time_s=10+k*.02,position_error_m=.1,heading_error_rad=.1) for k in range(100)]
    assert classify_recovery(healthy,10)['classification']=='already_within_threshold'
    late=[dict(r,position_error_m=1 if i<20 else .1) for i,r in enumerate(healthy)]
    assert classify_recovery(late,10)['classification']=='recovered_after_restoration'
    assert math.isclose(classify_recovery(late,10)['latency_s'],.4,abs_tol=1e-12)
    assert classify_recovery([dict(r,heading_error_rad=.3) for r in healthy],10)['classification']=='not_recovered'
    assert classify_recovery(healthy[:20],10)['classification']=='not_evaluable'
    assert classify_recovery(healthy,None)['classification']=='not_evaluable'
    assert len(scenarios())==26
    return dict(result='PASS',checks=['half-open start/end and sensor identity','independent dropout vs explicitly correlated shared masks','fault/RW deterministic replay','q sqrt(dt) RW ensemble scaling','innovation rejection and automatic per-measurement readmission','runtime whitelist excludes GT/fault/oracle labels','all four recovery classes with position AND heading1s window','26scenario coverage'])
if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
