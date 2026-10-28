"""Physical SE(2) mounts, independent ray casts and identity-preserving fusion.

Raw rays and known-ID landmark measurements are separate interfaces. Every
native measurement remains in its own sensor frame; no unrelated ranges average.
"""
from dataclasses import dataclass,field,asdict
import hashlib
import math
import random
import time
import numpy as np
from simulator.robot import Pose
from simulator.lidar import Lidar
from simulator.landmark_observations import wrap
from simulator.sensor_degradation import Degradation,DegradationInjector


@dataclass(frozen=True)
class LidarUnit:
    sensor_id: str
    offset_x_m: float = .25
    offset_y_m: float = 0.
    yaw_rad: float = 0.
    fov_rad: float = math.pi
    beam_count: int = 61
    max_range_m: float = 12.
    range_std_m: float = .05
    landmark_bearing_std_rad: float = .03
    enabled: bool = True
    degradation: Degradation = field(default_factory=Degradation)

    def __post_init__(self):
        if not self.sensor_id or not 0<self.fov_rad<=2*math.pi or self.beam_count<1 or self.max_range_m<=0:
            raise ValueError('Invalid sensor ID/FOV/beam count/range')
        if not all(math.isfinite(v) for v in [self.offset_x_m,self.offset_y_m,self.yaw_rad,self.range_std_m,self.landmark_bearing_std_rad]) or self.range_std_m<0 or self.landmark_bearing_std_rad<0:
            raise ValueError('Invalid sensor geometry or standard deviation')

    def active(self,t):return self.enabled and not self.degradation.failed(t)

    def pose(self,robot):
        c,s=math.cos(robot.theta),math.sin(robot.theta)
        return Pose(robot.x+c*self.offset_x_m-s*self.offset_y_m,robot.y+s*self.offset_x_m+c*self.offset_y_m,wrap(robot.theta+self.yaw_rad))

    def point_robot(self,x,y):
        c,s=math.cos(self.yaw_rad),math.sin(self.yaw_rad)
        return [self.offset_x_m+c*x-s*y,self.offset_y_m+s*x+c*y]

    def serialize(self):return asdict(self)

    @classmethod
    def deserialize(cls,value):
        v=dict(value);v['degradation']=Degradation(**v.get('degradation',{}));return cls(**v)


def stable_seed(seed,sensor_id,step,channel):
    return int.from_bytes(hashlib.sha256(f'{seed}:{sensor_id}:{step}:{channel}'.encode()).digest()[:8],'big')


def validate_units(units):
    if not units or len({u.sensor_id for u in units})!=len(units):
        raise ValueError('A configuration requires nonempty, unique physical sensor IDs')


def local_angles(unit):
    if unit.beam_count==1:return [0.]
    # 360deg is periodic: omit the duplicated +pi endpoint, retaining N beams.
    if abs(unit.fov_rad-2*math.pi)<1e-12:
        return [-math.pi+i*2*math.pi/unit.beam_count for i in range(unit.beam_count)]
    return [-unit.fov_rad/2+i*unit.fov_rad/(unit.beam_count-1) for i in range(unit.beam_count)]


def fov_union_deg(units):
    segments=[]
    for unit in units:
        if abs(unit.fov_rad-2*math.pi)<1e-12:return 360.
        a=(unit.yaw_rad-unit.fov_rad/2)%(2*math.pi);b=a+unit.fov_rad
        segments.extend([(a,min(b,2*math.pi))]+([(0,b-2*math.pi)] if b>2*math.pi else []))
    end=-1.;total=0.
    for a,b in sorted(segments):
        if a>end:total+=b-a;end=b
        elif b>end:total+=b-end;end=b
    return math.degrees(total)


def scan_unit(unit,robot,world,t,seed,step):
    pose=unit.pose(robot);active=unit.active(t);angles=local_angles(unit);raycast_s=0.
    if active:
        periodic=abs(unit.fov_rad-2*math.pi)<1e-12 and unit.beam_count>1
        lidar=Lidar(unit.fov_rad,unit.beam_count+int(periodic),unit.max_range_m)
        start=time.perf_counter_ns();scan=lidar.scan(pose,world);raycast_s=(time.perf_counter_ns()-start)*1e-9
        ranges=scan.ranges[:unit.beam_count]
        angles=[a-pose.theta for a in scan.angles[:unit.beam_count]]
    else:ranges=[None]*unit.beam_count
    base=random.Random(stable_seed(seed,unit.sensor_id,step,'A_nominal'))
    inject=DegradationInjector(unit.degradation,stable_seed(seed,unit.sensor_id,step,'A_degradation'),'A')
    rays=[]
    for i,(a,truth) in enumerate(zip(angles,ranges)):
        nominal=truth+base.gauss(0,unit.range_std_m) if truth is not None else None
        e=inject.apply(nominal,a,t,i,truth,a)
        if not active:e['status']='DISABLED' if not unit.enabled else 'FAILURE'
        true_endpoint=[pose.x+truth*math.cos(pose.theta+a),pose.y+truth*math.sin(pose.theta+a)] if truth is not None else None
        endpoint_sensor=endpoint_robot=endpoint_world=None
        if e['status']=='VALID':
            endpoint_sensor=[e['range_m']*math.cos(e['bearing_rad']),e['range_m']*math.sin(e['bearing_rad'])]
            endpoint_robot=unit.point_robot(*endpoint_sensor)
            c,s=math.cos(robot.theta),math.sin(robot.theta)
            endpoint_world=[robot.x+c*endpoint_robot[0]-s*endpoint_robot[1],robot.y+s*endpoint_robot[0]+c*endpoint_robot[1]]
        rays.append({'beam_index':i,'angle_sensor_rad':a,'reported_angle_sensor_rad':e['bearing_rad'],'range_m':e['range_m'],'true_range_m':truth,
            'status':e['status'],'outlier':e['is_outlier'],'dropout':e['is_dropout'],'endpoint_sensor':endpoint_sensor,'endpoint_robot':endpoint_robot,'endpoint_world':endpoint_world,'true_endpoint_world':true_endpoint})
    return {'sensor_id':unit.sensor_id,'time_s':t,'sensor_origin_sensor':[0.,0.],'sensor_origin_robot':[unit.offset_x_m,unit.offset_y_m],
        'sensor_pose_world':asdict(pose),'mount_yaw_rad':unit.yaw_rad,'fov_rad':unit.fov_rad,'configured_beams':unit.beam_count,'active':active,
        'uncertainty':{'nominal_range_variance_m2':unit.range_std_m**2,'added_range_variance_m2':unit.degradation.range_std_m**2,'added_bearing_variance_rad2':unit.degradation.bearing_std_rad**2},
        'raycast_runtime_s':raycast_s,'rays':rays}


def landmark_packet(unit,robot,world,marks,t,seed,step,assumption_mode='nominal'):
    pose=unit.pose(robot);events=[];active=unit.active(t)
    base=random.Random(stable_seed(seed,unit.sensor_id,step,'B_nominal'))
    inject=DegradationInjector(unit.degradation,stable_seed(seed,unit.sensor_id,step,'B_degradation'),'B')
    if active:
        for mark in marks:
            dx,dy=mark.x-pose.x,mark.y-pose.y;r=math.hypot(dx,dy);bearing=wrap(math.atan2(dy,dx)-pose.theta)
            if r>unit.max_range_m or r<=1e-12 or abs(bearing)>unit.fov_rad/2+1e-12:continue
            # Known-ID landmarks remain synthetic, but respect actual line of sight.
            ray=Lidar(1.,1,unit.max_range_m).scan(Pose(pose.x,pose.y,math.atan2(dy,dx)),world)
            if ray.ranges[0] is not None and ray.ranges[0]<r-1e-8:continue
            nr=r+base.gauss(0,unit.range_std_m);nb=wrap(bearing+base.gauss(0,unit.landmark_bearing_std_rad))
            if nr<=0:raise ValueError('Nonpositive nominal landmark range')
            e=inject.apply(nr,nb,t,mark.id,r,bearing)
            events.append({'landmark_id':mark.id,'range_m':e['range_m'],'bearing_rad':e['bearing_rad'],'true_range_m':r,'true_bearing_rad':bearing,
                'status':e['status'],'outlier':e['is_outlier'],'dropout':e['is_dropout']})
    sr=math.hypot(unit.range_std_m,unit.degradation.range_std_m) if assumption_mode=='matched' else unit.range_std_m
    sb=math.hypot(unit.landmark_bearing_std_rad,unit.degradation.bearing_std_rad) if assumption_mode=='matched' else unit.landmark_bearing_std_rad
    return {'sensor_id':unit.sensor_id,'time_s':t,'sensor_pose_world':asdict(pose),'active':active,'native_covariance':[[sr**2,0.],[0.,sb**2]],'observations':events}


def aggregate_packets(packets,track,excluded=()):
    measurements=[];seen={};duplicates=0
    for packet in packets:
        sid=packet['sensor_id']
        for event in packet['rays'] if track=='A' else packet['observations']:
            index=event['beam_index'] if track=='A' else event['landmark_id']
            key=(packet['time_s'],sid,index)
            if key in seen:
                if seen[key]!=event:raise ValueError('Conflicting duplicate measurement source')
                duplicates+=1;continue
            seen[key]=event
            if sid in excluded or event['status']!='VALID':continue
            measurements.append({'sensor_id':sid,'time_s':packet['time_s'],'source_index':index,'event':event,
                'native_covariance':packet.get('native_covariance'),'sensor_pose_world':packet['sensor_pose_world']})
    return measurements,duplicates


def wall_bin(point,walls,bin_m=.25):
    best=None
    for i,(a,b) in enumerate(walls):
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
        u=max(0.,min(1.,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/(length*length)))
        distance=math.hypot(point[0]-(a[0]+u*dx),point[1]-(a[1]+u*dy))
        candidate=(distance,i,min(int(u*length/bin_m),max(0,math.ceil(length/bin_m)-1)))
        if best is None or candidate<best:best=candidate
    if best is None or best[0]>1e-6:raise ValueError('Clean ray endpoint does not lie on a wall')
    return (best[1],best[2])


def coverage_metrics(measurements,walls):
    bins={};accurate=set();errors=[]
    for item in measurements:
        e=item['event'];truth=e['true_endpoint_world']
        if truth is None:continue
        key=wall_bin(truth,walls);bins.setdefault(key,set()).add(item['sensor_id'])
        error=math.dist(e['endpoint_world'],truth);errors.append(error)
        if error<=.15:accurate.add(key)
    total=sum(math.ceil(math.dist(a,b)/.25) for a,b in walls)
    redundant=sum(len(bins[wall_bin(x['event']['true_endpoint_world'],walls)])>1 for x in measurements if x['event']['true_endpoint_world'] is not None)
    return {'wall_bins_count':len(bins),'wall_bin_fraction':len(bins)/total,'accurate_wall_bin_fraction':len(accurate)/total,
        'cross_sensor_shared_bins':sum(len(s)>1 for s in bins.values()),'cross_sensor_redundant_return_fraction':redundant/len(measurements) if measurements else 0.,
        'all_return_redundancy_fraction':1-len(bins)/len(measurements) if measurements else 0.,
        'endpoint_rmse_m':float(np.sqrt(np.mean(np.square(errors)))) if errors else None,'wall_bin_size_m':.25,'accuracy_gate_m':.15}
