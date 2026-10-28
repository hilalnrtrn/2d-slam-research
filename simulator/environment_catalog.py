"""Deterministic Stage13 worlds, landmark catalog and swept-disc feasibility."""
import math
import random
from simulator.environment import Environment
from simulator.robot import Pose
from simulator.physical_encoder import integrate

ROBOT_RADIUS_M=.12
def polygon_inside(p,vertices):
    x,y=p;inside=False
    for a,b in zip(vertices,vertices[1:]+vertices[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:inside=not inside
    return inside
def point_segment_distance(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1];q=dx*dx+dy*dy
    if q==0:raise ValueError('zero-length wall')
    t=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/q))
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
def world_from(spec):
    return Environment(walls=[(tuple(a),tuple(b))for a,b in spec['walls']],rectangles=[tuple(r)for r in spec['rectangles']],name=spec['name'])
def clearance(spec,p):
    if not polygon_inside(p,spec['free_polygon']):return -1.
    if any(x0<=p[0]<=x1 and y0<=p[1]<=y1 for x0,y0,x1,y1 in spec['rectangles']):return -1.
    return min(point_segment_distance(p,a,b)for a,b in spec['walls'])
def catalog():
    rows=[];outer=[(0,0),(14,0),(14,12),(0,12)]
    def add(name,polygon=outer,radius=.45,side=.8,route=None,rectangles=(),walls=(),mapping='supplementary'):
        world=Environment(name=name)
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):world.add_wall(a,b)
        for r in rectangles:world.add_rectangle(*r)
        for a,b in walls:world.add_wall(a,b)
        rows.append(dict(name=name,walls=world.walls,rectangles=world.rectangles,free_polygon=polygon,circle_radius_m=radius,local_square_side_m=side,
            traversal_waypoints=route or [(2,2),(11,2),(11,9)],robot_disc_radius_m=ROBOT_RADIUS_M,roadmap_mapping=mapping))
    add('open_sparse',rectangles=[(5,5,6,6),(8,9,9,10)],mapping='roadmap open room')
    add('straight_corridor',[(1,1.1),(13,1.1),(13,2.9),(1,2.9)],.3,.5,[(2,2),(11,2)],mapping='roadmap corridor')
    add('narrow_corridor',[(1,1.55),(13,1.55),(13,2.45),(1,2.45)],.15,.25,[(2,2),(11,2)])
    add('L_corridor',[(1,1.2),(8,1.2),(8,10.8),(6.4,10.8),(6.4,2.8),(1,2.8)],.3,.5,[(2,2),(7.2,2),(7.2,9.5)])
    add('T_junction',[(1,1.2),(13,1.2),(13,2.8),(7.8,2.8),(7.8,10.5),(6.2,10.5),(6.2,2.8),(1,2.8)],.3,.5,[(2,2),(7,2),(7,9.5)])
    walls=[((x,0),(x,1.4))for x in [5,9]]+[((x,2.6),(x,12))for x in [5,9]]
    walls+=[((0,6),(1.4,6)),((2.6,6),(5,6)),((5,6),(6.4,6)),((7.6,6),(9,6)),((9,6),(10.4,6)),((11.6,6),(14,6))]
    add('multiple_rooms',walls=walls,route=[(2,2),(12,2)])
    add('cluttered',rectangles=[(x,y,x+.8,y+.8)for x in [3.8,6.5,8.8]for y in [4.5,7.2,9.5]],mapping='roadmap many corners')
    add('symmetric',rectangles=[(x,y,x+.6,y+.6)for x in [4,7,10]for y in [4,7]],mapping='roadmap symmetric/repetitive geometry; IDs remain known')
    add('complex_loop',rectangles=[(5,4,9,8),(1,6,2,7),(1,8,2,9)],walls=[((9.8,4.5),(10.3,5.2)),((3.8,8.7),(4.8,9.4))],route=[(2,2),(11,2),(11,10),(3,10),(3,2),(2,2)],mapping='roadmap loop environment and mixed corners')
    for spec in rows:
        assert clearance(spec,(2,2))>.12
        for a,b in spec['walls']:assert a!=b and all(math.isfinite(v)for v in [*a,*b])
    return rows

LANDMARK_MODES=['sparse','moderate','dense','asymmetric','weak_repetitive','limited_visibility','temporary_missing']
def landmark_catalog(spec,mode):
    if mode not in LANDMARK_MODES:raise ValueError('unknown landmark distribution')
    rng=random.Random(13031);candidates=[]
    attempts=0
    while len(candidates)<160:
        attempts+=1
        if attempts>100000:raise ValueError('Could not place deterministic landmark candidates')
        p=(rng.uniform(.3,13.7),rng.uniform(.3,11.7))
        if clearance(spec,p)>.06 and all(math.dist(p,q)>.15 for q in candidates):candidates.append(p)
    # Farthest-point coverage creates nested4/12/24 landmark sets.
    chosen=[min(candidates,key=lambda p:math.dist(p,(3,2.7)))]
    while len(chosen)<24:
        chosen.append(max((p for p in candidates if p not in chosen),key=lambda p:min(math.dist(p,q)for q in chosen)))
    if mode=='asymmetric':
        ordered=sorted(candidates,key=lambda p:(p[0],p[1]),reverse=True);points=ordered[:12];prefix=100
    elif mode=='weak_repetitive':
        points=[(1.5+i*.5,2.2)for i in range(12)if clearance(spec,(1.5+i*.5,2.2))>.06];prefix=200
        assert len(points)==12
    else:points=chosen[:{'sparse':4,'dense':24}.get(mode,12)];prefix=0
    return dict(mode=mode,landmarks=[dict(id=prefix+i+1,x=p[0],y=p[1])for i,p in enumerate(points)],max_range_m=3. if mode=='limited_visibility'else 10.,fov_rad=math.pi/2 if mode=='limited_visibility'else 1.5*math.pi,
        missing_window_s=[5,10]if mode=='temporary_missing'else None,
        semantics='Synthetic known-ID points, not wall-extracted features. Sparse/moderate/dense are nested; common-ID noise keyed by seed/time/ID. Weak repetitive geometry is not unknown association.')

def validate_motion(spec,commands,radius=ROBOT_RADIUS_M):
    p=Pose(2,2,0);minimum=float('inf');checks=0
    for step,(v,w)in enumerate(commands):
        ds=v*.1;da=w*.1;n=max(1,math.ceil(abs(ds)/.02),math.ceil(abs(da)/.05));bound=abs(ds)/(2*n)
        for j in range(n+1):
            q=integrate(p,ds*j/n,da*j/n);distance=clearance(spec,(q.x,q.y));minimum=min(minimum,distance);checks+=1
            if distance<radius+bound-1e-9:return dict(valid=False,reason=f'swept-disc clearance at step{step} below radius+continuous-path bound',minimum_sample_clearance_m=minimum,checks=checks)
        p=integrate(p,ds,da)
    return dict(valid=True,minimum_sample_clearance_m=minimum,checks=checks,final_pose=[p.x,p.y,p.theta],certificate='Sample spacing≤0.02m,heading step≤0.05rad; subtract half subarc travel using1-Lipschitz wall distance. Disc radius0.12m includes raw sensor offsets±0.08m.')
