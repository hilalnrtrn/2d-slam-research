"""Deterministic 2D ray-casting LiDAR for finite wall segments."""

from dataclasses import dataclass
import math

from simulator.environment import Environment, Point
from simulator.robot import Pose


@dataclass(frozen=True)
class LidarScan:
	"""One scan; ``None`` distance/endpoint means that the ray found no wall."""

	angles: list[float]
	ranges: list[float | None]
	endpoints: list[Point | None]


class Lidar:
	"""A planar fan of rays measured relative to the robot heading.

	``field_of_view`` and ray angles are in radians. Rays include both FOV
	endpoints, so angular spacing is FOV / (ray_count - 1) when ray_count > 1.
	"""

	def __init__(
		self,
		field_of_view: float,
		ray_count: int,
	max_range: float,
	) -> None:
		if not 0.0 < field_of_view <= 2.0 * math.pi:
			raise ValueError("field_of_view must be in (0, 2*pi]")
		if ray_count < 1:
			raise ValueError("ray_count must be at least 1")
		if max_range <= 0.0:
			raise ValueError("max_range must be positive")
		self.field_of_view = field_of_view
		self.ray_count = ray_count
		self.max_range = max_range

	@property
	def angular_resolution(self) -> float:
		if self.ray_count == 1:
			return 0.0
		return self.field_of_view / (self.ray_count - 1)

	def scan(self, pose: Pose, environment: Environment) -> LidarScan:
		if self.ray_count == 1:
			relative_angles = [0.0]
		else:
			first_angle = -self.field_of_view / 2.0
			relative_angles = [
				first_angle + index * self.angular_resolution
				for index in range(self.ray_count)
			]

		angles = [pose.theta + angle for angle in relative_angles]
		ranges: list[float | None] = []
		endpoints: list[Point | None] = []
		for angle in angles:
			direction = (math.cos(angle), math.sin(angle))
			distance = self._nearest_intersection(pose, direction, environment)
			if distance is None or distance > self.max_range:
				ranges.append(None)
				endpoints.append(None)
			else:
				ranges.append(distance)
				endpoints.append(
					(pose.x + distance * direction[0], pose.y + distance * direction[1])
				)
		return LidarScan(angles, ranges, endpoints)

	def _nearest_intersection(
		self,
		pose: Pose,
		direction: Point,
		environment: Environment,
	) -> float | None:
		nearest = math.inf
		origin = (pose.x, pose.y)
		for start, end in environment.walls:
			segment = (end[0] - start[0], end[1] - start[1])
			to_start = (start[0] - origin[0], start[1] - origin[1])
			denominator = _cross(direction, segment)

			if abs(denominator) < 1e-12:
				# Parallel lines do not cross. If they overlap, project endpoints
				# onto the ray and keep the nearest point that is not behind it.
				if abs(_cross(to_start, direction)) < 1e-12:
					projections = [
						(point[0] - origin[0]) * direction[0]
						+ (point[1] - origin[1]) * direction[1]
						for point in (start, end)
					]
					if min(projections) <= 0.0 <= max(projections):
						nearest = min(nearest, 0.0)
					else:
						forward_projections = [value for value in projections if value > 0.0]
						if forward_projections:
							nearest = min(nearest, min(forward_projections))
				continue

			# Solve origin + t*direction = start + u*segment.
			distance = _cross(to_start, segment) / denominator
			segment_fraction = _cross(to_start, direction) / denominator
			if distance >= 0.0 and -1e-12 <= segment_fraction <= 1.0 + 1e-12:
				nearest = min(nearest, distance)

		if math.isfinite(nearest) and nearest <= self.max_range:
			return nearest
		return None


def _cross(first: Point, second: Point) -> float:
	"""2D cross product; its scalar result supports the ray/segment equations."""
	return first[0] * second[1] - first[1] * second[0]