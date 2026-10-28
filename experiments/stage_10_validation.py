"""Analytical invariants independent of experiment plots."""
import math
import statistics
from dataclasses import replace
from simulator.physical_imu import IMUConfig,PhysicalIMU,rotate

def run():
    ideal=PhysicalIMU(IMUConfig())
    z=ideal.measure(.1,.1,0,0,(0,0));assert z['gyro_rad_s']==z['ax_m_s2']==z['ay_m_s2']==0
    z=ideal.measure(.2,.1,math.pi/2,2,(1,0));assert abs(z['ax_m_s2'])<1e-12 and abs(z['ay_m_s2']+1)<1e-12 and z['gyro_rad_s']==2
    c=IMUConfig(mounting_yaw_rad=math.pi/2,gyro_bias_rad_s=-.01,accel_bias_x_m_s2=.2)
    z=PhysicalIMU(c).measure(1,1,0,1,(1,0));assert abs(z['ax_m_s2']-.2)<1e-12 and abs(z['ay_m_s2']+1)<1e-12 and z['gyro_rad_s']==.99
    # omega2*r centripetal and alpha cross r tangential at an instant.
    z=PhysicalIMU(IMUConfig()).measure(1,1,0,2,(0,0),(-.8,.6));assert z['ax_m_s2']==-.8 and z['ay_m_s2']==.6
    assert rotate(1,2,.7)==rotate(1,2,.7)
    # Sample STD configured per exposure, not noise density; remains invariant with dt.
    for dt in [.01,.1]:
        s=PhysicalIMU(IMUConfig(gyro_noise_std_rad_s=.2),123);values=[s.measure((k+1)*dt,dt,0,0,(0,0))['gyro_rad_s'] for k in range(12000)]
        assert abs(statistics.stdev(values)-.2)<.008
    # RW increments: Var(delta b)=q^2 dt; same physical1s endpoint ensemble.
    for dt in [.1,.02]:
        vals=[]
        for seed in range(500):
            s=PhysicalIMU(IMUConfig(gyro_rw_rad_s_sqrt_s=.02),seed)
            for k in range(round(1/dt)):z=s.measure((k+1)*dt,dt,0,0,(0,0))
            vals.append(z['gyro_bias_rad_s'])
        assert abs(statistics.variance(vals)/.0004-1)<.2
    for sign in [-1,1]:
        s=PhysicalIMU(IMUConfig(gyro_bias_rad_s=sign*.01,accel_bias_x_m_s2=sign*.02));h=v=p=0
        for k in range(100):
            z=s.measure((k+1)*.1,.1,0,0,(0,0));h+=z['gyro_rad_s']*.1;p+=v*.1+.5*z['ax_m_s2']*.01;v+=z['ax_m_s2']*.1
        assert abs(h-sign*.1)<1e-12 and abs(p-sign*1)<1e-12
    s=PhysicalIMU(IMUConfig(failure_start_s=.2,failure_end_s=.4));a=[s.measure((k+1)*.1,.1,0,0,(0,0))['available'] for k in range(5)];assert a==[True,False,False,True,True]
    assert not PhysicalIMU(IMUConfig(dropout_probability=1)).measure(1,1,0,0,(0,0))['available']
    def seq():
        s=PhysicalIMU(IMUConfig(gyro_noise_std_rad_s=.1,accel_rw_m_s2_sqrt_s=.01,dropout_probability=.3),99)
        return [s.measure((k+1)*.1,.1,.4,.2,(.2,.3)) for k in range(20)]
    assert seq()==seq()
    for bad in [dict(rate_hz=0),dict(gyro_noise_std_rad_s=-1),dict(dropout_probability=2),dict(rate_hz=float('nan'))]:
        try:IMUConfig(**bad)
        except ValueError:pass
        else:raise AssertionError('invalid config accepted')
    return dict(result='PASS',checks=['zero motion','constant omega/acceleration','body-world-sensor transforms','offset tangential/centripetal terms','bias signs and10s analytical integration','white sample STD across rates','RW q sqrt(dt) ensemble variance','temporary/full dropout and restoration','deterministic replay','invalid/nonfinite parameter rejection'])

if __name__=='__main__':
    import json
    print(json.dumps(run(),indent=2))
