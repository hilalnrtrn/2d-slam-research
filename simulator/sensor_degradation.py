"""Isolated deterministic range/bearing degradation; existing sensors unchanged.

Independent random streams separate Gaussian errors, masks and outlier values.
The same injection profile/seed reproduces measurements across estimator models.
No-return beams stay no-return; no features or landmark identities are invented.
"""
from dataclasses import dataclass, asdict
import hashlib
import json
import math
import random
from simulator.landmark_observations import wrap


@dataclass(frozen=True)
class Degradation:
    range_std_m: float = 0.
    bearing_std_rad: float = 0.
    outlier_rate: float = 0.
    dropout_rate: float = 0.
    range_bias_m: float = 0.
    bearing_bias_rad: float = 0.
    failure_start_s: float | None = None
    failure_end_s: float | None = None

    def __post_init__(self):
        if not all(math.isfinite(v) for v in [self.range_std_m,self.bearing_std_rad,self.outlier_rate,self.dropout_rate,self.range_bias_m,self.bearing_bias_rad]):
            raise ValueError('Degradation parameters must be finite')
        if self.range_std_m<0 or self.bearing_std_rad<0 or not 0<=self.outlier_rate<=1 or not 0<=self.dropout_rate<=1:
            raise ValueError('Invalid standard deviation or probability')
        if self.failure_end_s is not None and (self.failure_start_s is None or self.failure_end_s<=self.failure_start_s):
            raise ValueError('Failure interval requires start < end')

    def failed(self,time_s):
        return self.failure_start_s is not None and time_s>=self.failure_start_s and (self.failure_end_s is None or time_s<self.failure_end_s)


class DegradationInjector:
    def __init__(self,profile,seed,track):
        self.profile=profile
        fingerprint=json.dumps(asdict(profile),sort_keys=True)
        self.seeds={name:int.from_bytes(hashlib.sha256(f'{seed}:{track}:{fingerprint}:{name}'.encode()).digest()[:8],'big') for name in ['gaussian_range','gaussian_bearing','dropout_mask','outlier_mask','outlier_range','outlier_bearing']}
        self.rng={name:random.Random(value) for name,value in self.seeds.items()}

    def apply(self,range_m,bearing_rad,time_s,identifier,reference_range_m=None,reference_bearing_rad=None):
        p=self.profile
        event={'id':identifier,'input_range_m':range_m,'input_bearing_rad':bearing_rad,
               'reference_range_m':reference_range_m if reference_range_m is not None else range_m,
               'reference_bearing_rad':reference_bearing_rad if reference_bearing_rad is not None else bearing_rad,
               'range_m':None,'bearing_rad':None,'gaussian_range_error_m':0.,'gaussian_bearing_error_rad':0.,
               'is_outlier':False,'is_dropout':False,'failure_active':p.failed(time_s),'status':'NO_RETURN'}
        if range_m is None:return event
        if not math.isfinite(range_m) or not math.isfinite(bearing_rad) or range_m<=0:
            raise ValueError('Adapter input must be a finite positive return or None')
        gr=self.rng['gaussian_range'].gauss(0,p.range_std_m)
        gb=self.rng['gaussian_bearing'].gauss(0,p.bearing_std_rad)
        drop=self.rng['dropout_mask'].random()<p.dropout_rate
        outlier=self.rng['outlier_mask'].random()<p.outlier_rate
        # Explicit gross errors, distinct from Gaussian noise: range +2..5m,
        # bearing signed0.25..0.75rad. No robust gating or hidden clipping.
        gross_range=self.rng['outlier_range'].uniform(2,5)
        gross_bearing=self.rng['outlier_bearing'].uniform(.25,.75)*(-1 if self.rng['outlier_bearing'].random()<.5 else 1)
        event.update(gaussian_range_error_m=gr,gaussian_bearing_error_rad=gb,is_outlier=outlier,is_dropout=drop)
        r=range_m+gr+p.range_bias_m+(gross_range if outlier else 0)
        b=wrap(bearing_rad+gb+p.bearing_bias_rad+(gross_bearing if outlier else 0))
        if event['failure_active']:event['status']='FAILURE'
        elif drop:event['status']='DROPOUT'
        elif r<=0 or not math.isfinite(r):event['status']='INVALID_RANGE'
        else:event.update(range_m=r,bearing_rad=b,status='VALID')
        return event
