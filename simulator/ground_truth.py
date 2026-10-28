"""Analytical ideal-motion helpers and Ground Truth time-series records."""

from dataclasses import dataclass
import math

from simulator.robot import Pose


def wrap_to_pi(angle_rad: float) -> float:
	"""Wrap an angle in radians to the interval [-pi, pi)."""
	return (angle_rad + math.pi) % (2.0 * math.pi) - math.pi


@dataclass(frozen=True)
class GroundTruthSample:
	"""Actual simulated pose at a simulation time, in meters/radians/seconds."""

	time_s: float
	pose: Pose


@dataclass(frozen=True)
class GroundTruth:
	initial_pose: Pose

	def straight_line_pose(self, speed: float, duration: float) -> Pose:
		distance = speed * duration
		return Pose(
			self.initial_pose.x + distance * math.cos(self.initial_pose.theta),
			self.initial_pose.y + distance * math.sin(self.initial_pose.theta),
			self.initial_pose.theta,
		)

	def constant_twist_pose(
		self,
		linear_speed: float,
		angular_speed: float,
		duration: float,
	) -> Pose:
		"""Calculate the exact pose for constant speeds without stepping a robot."""
		return advance_constant_twist(self.initial_pose, linear_speed, angular_speed, duration)


def advance_constant_twist(
	start: Pose,
	linear_speed: float,
	angular_speed: float,
	duration_s: float,
) -> Pose:
	"""Exact unicycle update; used for analytic Ground Truth validation only."""
	delta_theta = angular_speed * duration_s
	if abs(angular_speed) < 1e-12:
		x = start.x + linear_speed * duration_s * math.cos(start.theta)
		y = start.y + linear_speed * duration_s * math.sin(start.theta)
	else:
		x = start.x + (linear_speed / angular_speed) * (
			math.sin(start.theta + delta_theta) - math.sin(start.theta)
		)
		y = start.y - (linear_speed / angular_speed) * (
			math.cos(start.theta + delta_theta) - math.cos(start.theta)
		)
	theta = wrap_to_pi(start.theta + delta_theta)
	return Pose(x, y, theta)
