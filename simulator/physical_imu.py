"""Planar interval-averaged IMU, SI units, horizontal level plane.

World gravity=(0,0,-9.80665); horizontal specific force equals linear
acceleration. R(theta) maps body to world. Finite exposure acceleration is
the sensor-point world velocity difference/dt, expressed in midpoint sensor
axes. This includes tangential and centripetal offset acceleration exactly
as an interval integral, including idealized wheel-command discontinuities.
Not an instantaneous sample or an electrical anti-aliasing model.
"""
from dataclasses import dataclass, asdict
import math
import random
from simulator.physical_encoder import seed_for

def rotate(x, y, angle):
    c,s=math.cos(angle),math.sin(angle)
    return c*x-s*y,s*x+c*y

@dataclass(frozen=True)
class IMUConfig:
    rate_hz: float=50.
    mounting_yaw_rad: float=0.
    offset_x_m: float=0.
    offset_y_m: float=0.
    gyro_noise_std_rad_s: float=0.
    accel_noise_std_m_s2: float=0.
    gyro_bias_rad_s: float=0.
    accel_bias_x_m_s2: float=0.
    accel_bias_y_m_s2: float=0.
    gyro_rw_rad_s_sqrt_s: float=0.
    accel_rw_m_s2_sqrt_s: float=0.
    gyro_bias_slope_rad_s2: float=0.
    accel_bias_slope_m_s3: float=0.
    gyro_quantum_rad_s: float=0.
    accel_quantum_m_s2: float=0.
    dropout_probability: float=0.
    failure_start_s: float=-1.
    failure_end_s: float=-1.

    def __post_init__(self):
        if not all(math.isfinite(x) for x in asdict(self).values()):raise ValueError('finite IMU parameters required')
        if self.rate_hz<=0 or not 0<=self.dropout_probability<=1:raise ValueError('invalid rate/dropout')
        for k,v in asdict(self).items():
            if any(w in k for w in ['noise_std','_rw_','quantum']) and v<0:raise ValueError('nonnegative noise/RW/quantum required')
        if self.failure_start_s>=0 and self.failure_end_s<=self.failure_start_s:raise ValueError('failure interval must have positive duration')

class PhysicalIMU:
    def __init__(self,config,seed=0):
        self.config=config;self.bias=[0.,0.,0.]
        self.rng={n:random.Random(seed_for(seed,'imu_'+n)) for n in ['gyro_white','accel_x_white','accel_y_white','gyro_rw','accel_x_rw','accel_y_rw','dropout']}
        self.last_time=0.

    def measure(self,t,dt,theta_mid,omega_mean,world_accel,offset_world_accel=(0.,0.)):
        if dt<=0 or abs(t-self.last_time-dt)>1e-7:raise ValueError('contiguous increasing exposure timestamps required')
        if not all(math.isfinite(v) for v in [t,dt,theta_mid,omega_mean,*world_accel,*offset_world_accel]):raise ValueError('nonfinite physical input')
        self.last_time=t;c=self.config
        for i,n in enumerate(['gyro_rw','accel_x_rw','accel_y_rw']):
            q=c.gyro_rw_rad_s_sqrt_s if i==0 else c.accel_rw_m_s2_sqrt_s
            self.bias[i]+=self.rng[n].gauss(0,q*math.sqrt(dt))
        bias=[c.gyro_bias_rad_s+self.bias[0]+c.gyro_bias_slope_rad_s2*t,
              c.accel_bias_x_m_s2+self.bias[1]+c.accel_bias_slope_m_s3*t,
              c.accel_bias_y_m_s2+self.bias[2]+c.accel_bias_slope_m_s3*t]
        a=rotate(world_accel[0]+offset_world_accel[0],world_accel[1]+offset_world_accel[1],-theta_mid-c.mounting_yaw_rad)
        clean=[omega_mean,*a]
        noisy=[clean[0]+bias[0]+self.rng['gyro_white'].gauss(0,c.gyro_noise_std_rad_s),
               clean[1]+bias[1]+self.rng['accel_x_white'].gauss(0,c.accel_noise_std_m_s2),
               clean[2]+bias[2]+self.rng['accel_y_white'].gauss(0,c.accel_noise_std_m_s2)]
        quanta=[c.gyro_quantum_rad_s,c.accel_quantum_m_s2,c.accel_quantum_m_s2]
        values=[round(v/q)*q if q else v for v,q in zip(noisy,quanta)]
        fail=c.failure_start_s>=0 and c.failure_start_s<=t<c.failure_end_s
        drop=self.rng['dropout'].random()<c.dropout_probability
        available=not(fail or drop)
        return {'time_s':t,'exposure_s':dt,'available':available,'status':'FAILURE' if fail else 'DROPOUT' if drop else 'VALID',
                'gyro_rad_s':values[0] if available else None,'ax_m_s2':values[1] if available else None,'ay_m_s2':values[2] if available else None,
                'true_gyro_rad_s':clean[0],'true_ax_m_s2':clean[1],'true_ay_m_s2':clean[2],
                'gyro_bias_rad_s':bias[0],'ax_bias_m_s2':bias[1],'ay_bias_m_s2':bias[2]}
