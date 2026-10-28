"""Thirteen reproducible, map-feasible command families; no estimator tuning."""
import math
import random
from simulator.environment_catalog import validate_motion

FAMILIES=['straight','spin','circle','square','figure_eight','S_shape','zigzag','corridor_traversal','repeated_turns','long_mixed','return_to_start','revisit','random_walk']
def straight(distance,duration=None):
    n=round(duration*10)if duration else max(1,math.ceil(abs(distance)/.03));return [(distance/(n*.1),0.)]*n
def turn(angle):
    n=max(1,math.ceil(abs(angle)/(.1*math.pi/4)));return [(0.,angle/(n*.1))]*n
def arc(radius,angle,duration):
    n=round(duration*10);w=angle/(n*.1);return [(abs(w)*radius,w)]*n
def square(side):
    return (straight(side,2)+turn(math.pi/2))*4
def waypoints(points):
    out=[];heading=0.
    for a,b in zip(points,points[1:]):
        theta=math.atan2(b[1]-a[1],b[0]-a[0]);delta=(theta-heading+math.pi)%(2*math.pi)-math.pi
        if abs(delta)>1e-12:out+=turn(delta)
        out+=straight(math.dist(a,b));heading=theta
    return out
def commands(spec,family):
    R=spec['circle_radius_m'];side=spec['local_square_side_m'];eight=arc(R,2*math.pi,12)+arc(R,-2*math.pi,12)
    if family=='straight':seq=straight(4.,20)
    elif family=='spin':seq=turn(2*math.pi)
    elif family=='circle':seq=arc(R,2*math.pi,16)
    elif family=='square':seq=square(side)
    elif family=='figure_eight':seq=eight
    elif family=='S_shape':seq=arc(R,math.pi/2,4)+arc(R,-math.pi/2,4)+arc(R,-math.pi/2,4)+arc(R,math.pi/2,4)
    elif family=='zigzag':
        length=.3 if spec['name']=='narrow_corridor'else.6;points=[(2.,2.)]
        for i in range(6):points.append((points[-1][0]+length*math.cos(math.pi/6),points[-1][1]+length*math.sin(math.pi/6)*(1 if i%2==0 else-1)))
        seq=waypoints(points)
    elif family=='corridor_traversal':seq=waypoints(spec['traversal_waypoints'])
    elif family=='repeated_turns':seq=square(side)+(straight(side,2)+turn(-math.pi/2))*4
    elif family=='long_mixed':
        cycle=square(side)+eight+turn(2*math.pi)+straight(1.2)+turn(math.pi)+straight(1.2)+turn(math.pi)
        seq=(cycle*(1120//len(cycle)+1))[:1120]
    elif family=='return_to_start':seq=straight(4)+turn(math.pi)+straight(4)+turn(math.pi)
    elif family=='revisit':seq=square(side)*3
    elif family=='random_walk':
        rng=random.Random(13007);seq=[]
        for _ in range(14):
            for attempt in range(100):
                cand=seq+turn(rng.choice([-math.pi/2,-math.pi/4,math.pi/4,math.pi/2]))+straight(rng.choice([.15,.3,.45]))
                if validate_motion(spec,cand)['valid']:seq=cand;break
            else:raise ValueError('No feasible deterministic random variant')
    else:raise ValueError('unknown trajectory family')
    return dict(family=family,commands=seq,duration_s=len(seq)*.1,variant=dict(circle_radius_m=R,local_square_side_m=side,global_start_pose=[2,2,0],catalog_random_seed=13007 if family=='random_walk'else None),
        interpretation='Map-aware offline route generation/scale for feasibility; estimators never receive route or world truth. Straight/spin/return are matched across worlds; other variant lengths and turn scales can differ. Revisitation reuses known IDs, no loop-closure detector.')
