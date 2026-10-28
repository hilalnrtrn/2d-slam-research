"""Timestamped fault schedules, independent hash streams and evaluator labels.

Only availability and corrupted measurements reach deployable filters. Fault
identity/labels live in offline annotations. Correlation groups explicitly
share random draws at the same timestamp; otherwise channels are independent.
"""
from dataclasses import dataclass,asdict
import math
import random
from simulator.physical_encoder import seed_for

SENSORS={'encoder_left','encoder_right','gyro','accel_x','accel_y','landmark','raw_lidar','wheel_left','wheel_right'}
TYPES={'noise','bias','random_walk','outlier','dropout','failure','slip'}
@dataclass(frozen=True)
class Fault:
    fault_id: str
    sensor: str
    kind: str
    start_s: float
    end_s: float
    magnitude: float
    probability: float=1.
    correlation_group: str|None=None
    units: str='SI'
    status_to_estimator: str='hidden except missing-packet availability'
    recovery_behavior: str='fault removed; nominal sensing resumes; no estimator reset'
    def __post_init__(self):
        if self.sensor not in SENSORS or self.kind not in TYPES:raise ValueError('unknown sensor/fault type')
        if not all(math.isfinite(v) for v in [self.start_s,self.end_s,self.magnitude,self.probability]) or not 0<=self.start_s<self.end_s or not 0<=self.probability<=1:raise ValueError('invalid fault timing/magnitude/probability')
        if self.kind in ['noise','random_walk'] and self.magnitude<0:raise ValueError('nonnegative noise/RW required')
        if self.kind=='slip' and (not self.sensor.startswith('wheel_') or not 0<=self.magnitude<=1):raise ValueError('slip is a physical wheel-ground fraction')
    def active(self,t):return self.start_s<=t<self.end_s
    def exposure_affected(self,t,dt):return t>self.start_s and t-dt<self.end_s

class FaultInjector:
    def __init__(self,faults,seed):
        self.faults=[f if isinstance(f,Fault) else Fault(**f) for f in faults];self.seed=seed;self.walk={};self.last={}
        if len({f.fault_id for f in self.faults})!=len(self.faults):raise ValueError('unique fault IDs required')
    def draw(self,f,t,channel):
        identity=f.correlation_group or f.fault_id
        return random.Random(seed_for(self.seed,f'fault:{identity}:{t:.8f}:{channel}'))
    def apply(self,sensor,value,t,component='value'):
        result=value;available=True;active=[];changed=[]
        for f in self.faults:
            if f.sensor!=sensor or f.kind=='slip' or not f.active(t):continue
            active.append(f.fault_id);draw=self.draw(f,t,component)
            before=result
            if f.kind=='failure':available=False;changed.append(f.fault_id)
            elif f.kind=='dropout':
                if self.draw(f,t,'availability').random()<f.probability:available=False;changed.append(f.fault_id)
            elif f.kind=='noise':result+=draw.gauss(0,f.magnitude)
            elif f.kind=='bias':result+=f.magnitude
            elif f.kind=='outlier':
                if draw.random()<f.probability:result+=f.magnitude*(1 if draw.random()>.5 else -1)
            elif f.kind=='random_walk':
                key=(f.fault_id,component);dt=t-self.last.get(key,f.start_s)
                if dt< -1e-8:raise ValueError('RW fault samples must be ordered')
                self.walk[key]=self.walk.get(key,0.)+draw.gauss(0,f.magnitude*math.sqrt(max(dt,0.)));self.last[key]=t;result+=self.walk[key]
            if result!=before:changed.append(f.fault_id)
        if not math.isfinite(result):raise ValueError('nonfinite injected measurement')
        return result,available,dict(active_fault_ids=active,corrupting_fault_ids=sorted(set(changed)),corrupted=bool(changed))
    def physical_slip(self,t,side):
        return max([f.magnitude for f in self.faults if f.sensor=='wheel_'+side and f.kind=='slip' and f.active(t)]+[0.])
    def encoder_model_faults(self,t,dt):
        return [f.fault_id for f in self.faults if f.kind=='slip' and f.exposure_affected(t,dt) and f.magnitude>0]
    def manifest(self):
        return [dict(**asdict(f),seed=seed_for(self.seed,f.correlation_group or f.fault_id),stream_rule='SHA256(base evaluation seed, fault/group identity, acquisition timestamp, component)') for f in self.faults]

def scenarios():
    rows=[]
    def add(name,experiment,specs,tr='curved'):
        faults=[]
        for i,spec in enumerate(specs):
            sensor,kind,mag,*tail=spec;opts=tail[0] if tail else {};opts=dict(opts);start=opts.pop('start_s',3.);end=opts.pop('end_s',11.)
            unit='counts' if sensor.startswith('encoder_') else 'rad/s' if sensor=='gyro' else 'm/s2' if sensor.startswith('accel_') else 'dimensionless traction loss' if sensor.startswith('wheel_') else 'm'
            if kind=='random_walk':unit+='/sqrt(s)'
            opts.setdefault('units',unit)
            faults.append(asdict(Fault(f'{name}_{i:02d}',sensor,kind,start,end,mag,**opts)))
        rows.append(dict(name=name,experiment_id=experiment,trajectory=tr,faults=faults))
    slip=[('wheel_left','slip',.3),('wheel_right','slip',.1)]
    gyro=[('gyro','bias',.04)]
    accel=[('accel_x','bias',.12),('accel_y','bias',-.08)]
    lm_drop=[('landmark','dropout',0.,dict(probability=.6)),('raw_lidar','dropout',0.,dict(probability=.6))]
    lm_out=[('landmark','outlier',3.,dict(probability=.2)),('raw_lidar','outlier',3.,dict(probability=.2))]
    enc_drop=[('encoder_left','dropout',0.,dict(probability=.4)),('encoder_right','dropout',0.,dict(probability=.4))]
    imu_drop=[(s,'dropout',0.,dict(probability=.4)) for s in ['gyro','accel_x','accel_y']]
    def fail(sensors,start=5.,end=10.,group=None):return [(s,'failure',0.,dict(start_s=start,end_s=end,correlation_group=group)) for s in sensors]
    add('clean','11.1',[])
    add('slip_gyro_bias','11.2',slip+gyro)
    add('slip_accel_bias','11.3',slip+accel)
    add('slip_landmark_dropout','11.4',slip+lm_drop)
    add('slip_landmark_outliers','11.5',slip+lm_out)
    add('gyro_landmark_dropout','11.6',gyro+lm_drop)
    add('gyro_landmark_outliers','11.7',gyro+lm_out)
    add('encoder_imu_dropout','11.8',[(s,'dropout',0.,dict(probability=.4,correlation_group='shared_bus')) for s in ['encoder_left','encoder_right','gyro','accel_x','accel_y']])
    add('encoder_landmark_dropout','11.9',enc_drop+lm_drop)
    add('imu_landmark_dropout','11.10',imu_drop+lm_drop)
    add('encoder_imu_failure','11.11',fail(['encoder_left','encoder_right','gyro','accel_x','accel_y'],group='power_bus'))
    add('triple_failure','11.12',fail(['encoder_left','encoder_right','gyro','accel_x','accel_y','landmark','raw_lidar'],group='power_bus'))
    add('cascading','11.13',fail(['encoder_left','encoder_right'],3,7)+[('gyro','bias',.08,dict(start_s=6,end_s=12))]+fail(['landmark','raw_lidar'],9,15))
    add('temporary_multi_recovery','11.14',[('encoder_left','noise',3.,dict(start_s=3,end_s=5)),('gyro','bias',.04,dict(start_s=3,end_s=5)),('landmark','dropout',0.,dict(start_s=3,end_s=5,probability=.5))]+fail(['encoder_left','encoder_right','gyro','accel_x','accel_y','landmark','raw_lidar'],5,10))
    severe=[('wheel_left','slip',.6,dict(end_s=15)),('wheel_right','slip',.6,dict(end_s=15)),('encoder_left','noise',4.,dict(end_s=15)),('encoder_right','outlier',100.,dict(end_s=15,probability=.1)),('gyro','bias',.1,dict(end_s=15)),('gyro','random_walk',.01,dict(end_s=15)),('accel_x','noise',.4,dict(end_s=15)),('accel_y','bias',.2,dict(end_s=15)),('landmark','dropout',0.,dict(end_s=15,probability=.5)),('landmark','outlier',4.,dict(end_s=15,probability=.25)),('raw_lidar','outlier',4.,dict(end_s=15,probability=.25))]
    add('severe_combined','11.15',severe)
    long=[(s,k,v,dict((tail[0] if tail else {}),end_s=90.)) for s,k,v,*tail in severe]
    add('long_combined','11.16',long,'long')
    add('landmark_noise','roadmap_B',[('landmark','noise',.25),('raw_lidar','noise',.25)])
    add('encoder_drift','roadmap_C',[('encoder_left','bias',2.),('encoder_right','random_walk',.5)])
    add('imu_drift','roadmap_D',[('gyro','random_walk',.008),('accel_x','random_walk',.02),('accel_y','bias',.05)])
    add('landmark_dropout','roadmap_E',lm_drop)
    add('encoder_dropout','roadmap_F',enc_drop)
    add('imu_dropout','roadmap_G',imu_drop)
    # Additional long references do not replace any named case.
    for source in ['clean','triple_failure','cascading','temporary_multi_recovery']:
        ref=next(r for r in rows if r['name']==source);rows.append(dict(ref,name=source+'_long',trajectory='long',experiment_id=ref['experiment_id']+',long_supplement'))
    assert len(rows)==26
    return rows
