"""Differential-drive shafts, ground contact and cumulative integer encoders.

Positive wheel rotation means forward rolling for either wheel. Slip in[0,1]
reduces signed ground travel by(1-slip) without reducing shaft rotation. This is
a longitudinal kinematic contact model, not tire-force/lateral-slip dynamics.
"""
from dataclasses import dataclass,asdict
import hashlib
import math
import random
from simulator.robot import Pose
from simulator.landmark_observations import wrap


def seed_for(seed,channel):
    return int.from_bytes(hashlib.sha256(f'{seed}:{channel}'.encode()).digest()[:8],'big')


def integrate(pose,ds,dtheta):
    if not all(math.isfinite(v) for v in [ds,dtheta,pose.x,pose.y,pose.theta]):
        raise ValueError('Finite motion and pose required')
    half=dtheta/2
    scale=1-half*half/6+half**4/120 if abs(half)<1e-6 else math.sin(half)/half
    return Pose(pose.x+ds*scale*math.cos(pose.theta+half),pose.y+ds*scale*math.sin(pose.theta+half),wrap(pose.theta+dtheta))


@dataclass(frozen=True)
class EncoderConfig:
    left_radius_m: float = .05
    right_radius_m: float = .05
    actual_wheelbase_m: float = .30
    command_left_radius_m: float = .05
    command_right_radius_m: float = .05
    nominal_wheelbase_m: float = .30
    calibrated_left_radius_m: float = .05
    calibrated_right_radius_m: float = .05
    calibrated_wheelbase_m: float = .30
    pulses_per_revolution: int = 1024
    quadrature_factor: int = 4
    pulse_noise_std_counts: float = 0.
    motor_relative_std: float = 0.

    def __post_init__(self):
        geometry=[self.left_radius_m,self.right_radius_m,self.actual_wheelbase_m,self.command_left_radius_m,self.command_right_radius_m,self.nominal_wheelbase_m,self.calibrated_left_radius_m,self.calibrated_right_radius_m,self.calibrated_wheelbase_m]
        if not all(math.isfinite(v) and v>0 for v in geometry):raise ValueError('Wheel dimensions must be finite and positive SI lengths')
        if type(self.pulses_per_revolution) is not int or self.pulses_per_revolution<1 or self.quadrature_factor not in [1,2,4]:raise ValueError('Positive integer PPR; quadrature1/2/4 required')
        if not all(math.isfinite(v) and v>=0 for v in [self.pulse_noise_std_counts,self.motor_relative_std]):raise ValueError('Noise standard deviations must be finite and nonnegative')

    @property
    def counts_per_revolution(self):return self.pulses_per_revolution*self.quadrature_factor


class PhysicalEncoder:
    def __init__(self,config,seed=0):
        self.config=config;self.true_pose=Pose(2,2,0);self.odometry_pose=Pose(2,2,0)
        self.shaft_totals=[0.,0.];self.ideal_counts=[0,0];self.measured_counts=[0,0]
        self.streams={name:random.Random(seed_for(seed,name)) for name in ['motor_left','motor_right','pulse_left','pulse_right']}

    def decode(self,left_delta_counts,right_delta_counts):
        if type(left_delta_counts) is not int or type(right_delta_counts) is not int:raise ValueError('Encoder input must be integer count increments')
        c=self.config;scale=2*math.pi/c.counts_per_revolution
        left=c.calibrated_left_radius_m*left_delta_counts*scale;right=c.calibrated_right_radius_m*right_delta_counts*scale
        return (left+right)/2,(right-left)/c.calibrated_wheelbase_m

    def step(self,v,w,dt,left_slip=0.,right_slip=0.):
        c=self.config
        if not all(math.isfinite(x) for x in [v,w,dt,left_slip,right_slip]) or dt<=0 or not 0<=left_slip<=1 or not 0<=right_slip<=1:raise ValueError('Invalid command/time or longitudinal slip fraction')
        commanded=[(v-w*c.nominal_wheelbase_m/2)*dt/c.command_left_radius_m,(v+w*c.nominal_wheelbase_m/2)*dt/c.command_right_radius_m]
        actual=[p+self.streams[name].gauss(0,abs(p)*c.motor_relative_std) for p,name in zip(commanded,['motor_left','motor_right'])]
        ground=[c.left_radius_m*actual[0]*(1-left_slip),c.right_radius_m*actual[1]*(1-right_slip)]
        true_ds=sum(ground)/2;true_dtheta=(ground[1]-ground[0])/c.actual_wheelbase_m
        deltas=[];noise=[];quant=[]
        for i,name in enumerate(['pulse_left','pulse_right']):
            self.shaft_totals[i]+=actual[i]
            # Quantize absolute shaft phase, preserving fractional pulses and sign.
            ideal=int(round(self.shaft_totals[i]*c.counts_per_revolution/(2*math.pi)))
            error=int(round(self.streams[name].gauss(0,c.pulse_noise_std_counts)))
            delta=ideal-self.ideal_counts[i]+error
            self.ideal_counts[i]=ideal;self.measured_counts[i]+=delta
            deltas.append(delta);noise.append(error)
            quant.append(ideal*2*math.pi/c.counts_per_revolution-self.shaft_totals[i])
        encoder_ds,encoder_dtheta=self.decode(*deltas)
        self.true_pose=integrate(self.true_pose,true_ds,true_dtheta)
        self.odometry_pose=integrate(self.odometry_pose,encoder_ds,encoder_dtheta)
        return {'commanded_phi_left_rad':commanded[0],'commanded_phi_right_rad':commanded[1],
            'actual_phi_left_rad':actual[0],'actual_phi_right_rad':actual[1],
            'actual_omega_left_rad_s':actual[0]/dt,'actual_omega_right_rad_s':actual[1]/dt,
            'shaft_total_left_rad':self.shaft_totals[0],'shaft_total_right_rad':self.shaft_totals[1],
            'ground_left_m':ground[0],'ground_right_m':ground[1],
            'measured_phi_left_rad':deltas[0]*2*math.pi/c.counts_per_revolution,'measured_phi_right_rad':deltas[1]*2*math.pi/c.counts_per_revolution,
            'delta_counts_left':deltas[0],'delta_counts_right':deltas[1],
            'total_counts_left':self.measured_counts[0],'total_counts_right':self.measured_counts[1],
            'ideal_total_counts_left':self.ideal_counts[0],'ideal_total_counts_right':self.ideal_counts[1],
            'pulse_noise_left_counts':noise[0],'pulse_noise_right_counts':noise[1],
            'quantization_left_rad':quant[0],'quantization_right_rad':quant[1],
            'true_ds_m':true_ds,'true_dtheta_rad':true_dtheta,'encoder_ds_m':encoder_ds,'encoder_dtheta_rad':encoder_dtheta,
            'left_slip':left_slip,'right_slip':right_slip,'gt':asdict(self.true_pose),'odometry':asdict(self.odometry_pose)}


class SlipProfile:
    def __init__(self,kind='constant',left=0.,right=0.,seed=0):
        if kind not in ['constant','varying','intermittent','random_events']:raise ValueError('Unknown slip profile')
        if not 0<=left<=1 or not 0<=right<=1:raise ValueError('Slip fractions must be in[0,1]')
        self.kind,self.left,self.right,self.seed=kind,left,right,seed

    def at(self,t):
        if self.kind=='constant':return self.left,self.right
        if self.kind=='varying':return .15+.10*math.sin(2*math.pi*t/8),.15+.10*math.sin(2*math.pi*t/8+.8)
        if self.kind=='intermittent':return (self.left,self.right) if 3<=t%20<5 or 9<=t%20<11 else (0.,0.)
        block=int(t/2);values=[]
        for side in ['left','right']:
            r=random.Random(seed_for(self.seed,f'slip_{side}_{block}'));values.append(r.uniform(.1,.5) if r.random()<.35 else 0.)
        return tuple(values)
