"""Ideal-ID range/bearing landmark observations for Stage 4 EKF-SLAM.

These synthetic observations are not raw LiDAR returns.  They are generated
from Ground Truth only to simulate a separate landmark sensor and are used by
the estimator solely as range/bearing values with known landmark IDs.
"""
from dataclasses import dataclass
import math
import random
from simulator.robot import Pose

def wrap(angle: float) -> float:
	return (angle + math.pi) % (2 * math.pi) - math.pi

@dataclass(frozen=True)
class Landmark:
	id: int; x: float; y: float
@dataclass(frozen=True)
class LandmarkObservation:
	id: int; range_m: float; bearing_rad: float
@dataclass(frozen=True)
class ObservationConfig:
	max_range_m: float; field_of_view_rad: float; range_std_m: float; bearing_std_rad: float

def observe(pose: Pose, landmarks: list[Landmark], config: ObservationConfig, rng: random.Random) -> list[LandmarkObservation]:
	items=[]
	for mark in landmarks:
		dx,dy=mark.x-pose.x,mark.y-pose.y; r=math.hypot(dx,dy)
		b=wrap(math.atan2(dy,dx)-pose.theta)
		if r <= config.max_range_m and abs(b) <= config.field_of_view_rad/2:
			items.append(LandmarkObservation(mark.id, r+rng.gauss(0,config.range_std_m), wrap(b+rng.gauss(0,config.bearing_std_rad))))
	return items
