"""Minimal pose and straight-line robot motion model."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Pose:
	x: float
	y: float
	theta: float


class Robot:
	def __init__(self, initial_pose: Pose) -> None:
		self.pose = initial_pose
		self.trajectory = [initial_pose]

	def move_forward(self, speed: float, time_step: float) -> Pose:
		return self.move(speed, 0.0, time_step)

	def move(self, linear_speed: float, angular_speed: float, time_step: float) -> Pose:
		if time_step <= 0:
			raise ValueError("time_step must be positive")

		start = self.pose
		delta_theta = angular_speed * time_step
		if abs(angular_speed) < 1e-12:
			# With no turn, advance along the current heading.
			x = start.x + linear_speed * time_step * math.cos(start.theta)
			y = start.y + linear_speed * time_step * math.sin(start.theta)
		else:
			# Constant linear and angular speeds trace an exact circular arc.
			x = start.x + (linear_speed / angular_speed) * (
				math.sin(start.theta + delta_theta) - math.sin(start.theta)
			)
			y = start.y - (linear_speed / angular_speed) * (
				math.cos(start.theta + delta_theta) - math.cos(start.theta)
			)

		# Positive angular speed turns counter-clockwise; keep theta in [-pi, pi).
		theta = (start.theta + delta_theta + math.pi) % (2.0 * math.pi) - math.pi
		self.pose = Pose(x, y, theta)
		self.trajectory.append(self.pose)
		return self.pose