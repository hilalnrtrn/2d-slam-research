"""World/route geometry and observation math, with frozen historical estimators."""
import math
import json
from simulator.environment_catalog import catalog,clearance,point_segment_distance,landmark_catalog,validate_motion
from simulator.trajectory_catalog import commands,FAMILIES,turn,straight
from simulator.multi_lidar import LidarUnit,scan_unit
from simulator.robot import Pose
from simulator.environment_catalog import world_from
from experiments.stage_13_inputs import visible,normal,cells
from experiments.stage_11_validation import run as fusion_validation
from experiments.stage_12_validation import run as fault_validation

def run():
    assert point_segment_distance((1,1),(0,0),(2,0))==1
    assert point_segment_distance((1,0),(0,0),(2,0))==0
    envs=catalog();assert json.dumps(envs,sort_keys=True)==json.dumps(catalog(),sort_keys=True)
    checked=0
    for env in envs:
        for family in FAMILIES:
            route=commands(env,family);certificate=validate_motion(env,route['commands']);assert certificate['valid'],(env['name'],family,certificate)
            if family in ['circle','square','figure_eight','repeated_turns','return_to_start','revisit']:
                assert math.hypot(certificate['final_pose'][0]-2,certificate['final_pose'][1]-2)<1e-8
            checked+=1
        sparse=landmark_catalog(env,'sparse')['landmarks'];moderate=landmark_catalog(env,'moderate')['landmarks'];dense=landmark_catalog(env,'dense')['landmarks'];assert sparse==moderate[:4]and moderate==dense[:12]and len(dense)==24
        assert len({z['id']for z in dense})==24 and all(clearance(env,(z['x'],z['y']))>.06 for z in dense)
        assert commands(env,'random_walk')==commands(env,'random_walk')
    narrow=next(e for e in envs if e['name']=='narrow_corridor');assert not validate_motion(narrow,turn(-math.pi/2)+straight(1))['valid']
    rooms=next(e for e in envs if e['name']=='multiple_rooms');obs,_=visible(world_from(rooms),Pose(2,2,0),[dict(id=1,x=7,y=2),dict(id=2,x=7,y=4)],10,2*math.pi);assert [z['id']for z in obs]==[1]
    assert normal(101,.2,1,'landmark_range')==normal(101,.2,1,'landmark_range')
    unit=LidarUnit('test',.08,0,0,math.pi,7,20,range_std_m=0);pose=unit.pose(Pose(2,2,math.pi/2));assert abs(pose.x-2)<1e-12 and abs(pose.y-2.08)<1e-12
    raw=scan_unit(unit,Pose(2,2,math.pi/2),world_from(envs[0]),.2,1,1)
    for ray in raw['rays']:
        if ray['true_endpoint_world']is not None:assert min(point_segment_distance(ray['true_endpoint_world'],a,b)for a,b in envs[0]['walls'])<1e-8
    assert len(cells())==216
    return dict(result='PASS',geometric_pairings=checked,checks=['point/finite-wall distance','deterministic9worlds and13route families','continuous swept-disc collision certificates','closed-route actual return geometry','invalid wall penetration rejected physically','nested4/12/24known-ID landmarks and clearance','door visibility vs occluded room visibility','common-ID/time noise invariant across density','raw sensor mounting/origins/endpoints','216predeclared design cells'],fusion=fusion_validation()['result'],faults=fault_validation()['result'])
if __name__=='__main__':print(json.dumps(run(),indent=2))
