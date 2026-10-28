"""Reconstruct integer pulse readouts at arbitrary scheduled acquisition times.

Stage9 shafts have exactly known constant angular velocity in each0.1s
interval. Interpolate physical shaft PHASE, then quantize cumulative counts;
never interpolate already quantized count values. Selected Stage11 profiles
have no pulse-count or motor noise; all stochasticity lies in other sensors.
"""
import gzip
import json
import math
from functools import lru_cache

@lru_cache(maxsize=16)
def geometry(source):
    with gzip.open(source,'rt',encoding='utf-8') as f:b=json.load(f)
    return b['configuration']['encoder']

def pulse_packet(b,t,exposure):
    cfg=geometry(b['source']);rows=b['rows'];dt=b['dt'];cpr=cfg['pulses_per_revolution']*cfg['quadrature_factor']
    assert cfg['pulse_noise_std_counts']==0 and cfg['motor_relative_std']==0
    def cumulative(t,side):
        u=max(0.,min(t,len(rows)*dt))/dt
        if abs(u-round(u))<1e-8:u=float(round(u))
        k=min(int(u),len(rows)-1);frac=u-k;start=0. if k==0 else rows[k-1]['shaft_total_'+side+'_rad'];phase=start+frac*rows[k]['actual_phi_'+side+'_rad']
        return int(round(phase*cpr/(2*math.pi)))
    left=cumulative(t,'left')-cumulative(t-exposure,'left');right=cumulative(t,'right')-cumulative(t-exposure,'right')
    l=left*2*math.pi/cpr*cfg['calibrated_left_radius_m'];r=right*2*math.pi/cpr*cfg['calibrated_right_radius_m']
    ds=(l+r)/2;da=(r-l)/cfg['calibrated_wheelbase_m']
    return dict(delta_counts_left=left,delta_counts_right=right,decoded_ds_m=ds,decoded_dtheta_rad=da,value=[ds/exposure,da/exposure])
