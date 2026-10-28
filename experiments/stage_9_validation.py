"""Analytical physical-wheel/count validation; broader regressions run once later."""
import math
from dataclasses import replace
import numpy as np
from simulator.physical_encoder import EncoderConfig,PhysicalEncoder,SlipProfile,integrate
from simulator.robot import Pose
from simulator.ground_truth import advance_constant_twist


def validate_physical():
    checks=[];c=EncoderConfig();bot=PhysicalEncoder(c)
    s=bot.step(.4,0,.1);assert abs(s['true_ds_m']-.04)<1e-14 and abs(s['true_dtheta_rad'])<1e-14
    assert s['actual_phi_left_rad']==s['actual_phi_right_rad'] and s['delta_counts_left']==s['delta_counts_right']
    bot=PhysicalEncoder(c);s=bot.step(0,.5,.2);assert abs(s['true_ds_m'])<1e-14 and abs(s['true_dtheta_rad']-.1)<1e-14
    assert s['actual_phi_left_rad']<0<s['actual_phi_right_rad'] and s['delta_counts_left']<0<s['delta_counts_right']
    checks.append('Straight/rotation wheel kinematics, forward/reverse pulse signs')
    initial=Pose(1,2,.3)
    for ds,dtheta in [(.4,.2),(-.4,-.2),(.4,1e-12),(0,math.pi/2)]:
        x=integrate(initial,ds,dtheta);ref=advance_constant_twist(initial,ds,0 if abs(dtheta)<1e-10 else dtheta,1)
        assert np.allclose([x.x,x.y,x.theta],[ref.x,ref.y,ref.theta],atol=1e-10)
    checks.append('Exact stable constant-curvature integration and straight limit')
    low=PhysicalEncoder(replace(c,pulses_per_revolution=12))
    for _ in range(1000):s=low.step(.001,0,.1)
    expected=int(round(low.shaft_totals[0]*low.config.counts_per_revolution/(2*math.pi)))
    assert low.measured_counts[0]==expected>0
    assert abs(s['quantization_left_rad'])<=math.pi/low.config.counts_per_revolution+1e-12
    assert abs(low.odometry_pose.x-low.true_pose.x)<=c.left_radius_m*math.pi/low.config.counts_per_revolution+1e-12
    checks.append('Cumulative integer count conversion, fractional accumulation, bounded quantization without per-step rounding drift')
    left=PhysicalEncoder(c);ls=left.step(.4,0,1,.2,0)
    right=PhysicalEncoder(c);rs=right.step(.4,0,1,0,.2)
    sym=PhysicalEncoder(c);ss=sym.step(.4,0,1,.2,.2)
    assert ls['true_dtheta_rad']>0 and rs['true_dtheta_rad']<0 and abs(ss['true_ds_m']-.32)<1e-12
    assert ss['encoder_ds_m']>ss['true_ds_m']
    assert abs(ls['actual_phi_left_rad']-rs['actual_phi_left_rad'])<1e-14
    checks.append('Positive traction-loss slip, left/right ground heading signs, encoder overtravel, shafts independent of slip')
    a=PhysicalEncoder(c);b=PhysicalEncoder(replace(c,calibrated_wheelbase_m=.33))
    x=a.step(0,.5,1);y=b.step(0,.5,1)
    assert x['gt']==y['gt'] and abs(y['encoder_dtheta_rad']/x['encoder_dtheta_rad']-.30/.33)<1e-12
    noisy=PhysicalEncoder(replace(c,pulse_noise_std_counts=1),101);clean=PhysicalEncoder(c,101)
    for _ in range(20):x=noisy.step(.4,.1,.1);y=clean.step(.4,.1,.1);assert x['gt']==y['gt']
    assert noisy.measured_counts!=clean.measured_counts
    ds,dt=noisy.decode(x['delta_counts_left'],x['delta_counts_right']);assert ds==x['encoder_ds_m'] and dt==x['encoder_dtheta_rad']
    checks.append('Calibration/measurement changes do not leak into ground truth; exact integer-count estimator inputs')
    a=PhysicalEncoder(replace(c,pulse_noise_std_counts=1,motor_relative_std=.01),104);b=PhysicalEncoder(a.config,104)
    profile=SlipProfile('random_events',seed=104)
    for k in range(100):
        slip=profile.at(k*.1);assert a.step(.3,.1,.1,*slip)==b.step(.3,.1,.1,*slip)
    assert SlipProfile('intermittent',.75,.45).at(3)==(.75,.45) and SlipProfile('intermittent',.75,.45).at(5)==(0.,0.)
    try:PhysicalEncoder(c).step(.2,0,.1,1.1,0)
    except ValueError:pass
    else:raise AssertionError('Impossible slip accepted')
    checks.append('Deterministic independent random streams, intermittent boundaries, invalid slip rejection')
    from experiments.stage_9_engine import configurations,build_physical,simulate_slam
    config=next(x for x in configurations() if x['name']=='symmetric_0.2')
    b=build_physical(config,'straight',0,limit=1)
    result=simulate_slam(b,{'packets':[[]]},101,capture=False)[0][0]
    expected=integrate(Pose(2,2,0),b['rows'][0]['encoder_ds_m'],b['rows'][0]['encoder_dtheta_rad'])
    assert abs(result['ekf_x']-expected.x)<1e-12 and abs(result['ekf_x']-b['rows'][0]['gt_x'])>.001
    checks.append('No-observation integration proves SLAM receives decoded counts, not actual slipped ground motion')
    return {'result':'PASS','checks':checks}


if __name__=='__main__':
    import json
    print(json.dumps(validate_physical(),indent=2))
