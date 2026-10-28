"""Experiment 1.2: verify LiDAR hit points lie on a two-wall corner."""

import math
from time import perf_counter

from simulator.environment import Environment
from simulator.lidar import Lidar
from simulator.robot import Pose
from experiments.exp_01_lidar_utils import (
	create_run_id,
	print_scan_metrics,
	save_measurements,
	save_scan_figure,
)


def _point_segment_distance(point: tuple[float, float], start: tuple[float, float], end: tuple[float, float]) -> float:
	segment_x = end[0] - start[0]
	segment_y = end[1] - start[1]
	length_squared = segment_x * segment_x + segment_y * segment_y
	fraction = ((point[0] - start[0]) * segment_x + (point[1] - start[1]) * segment_y) / length_squared
	fraction = min(1.0, max(0.0, fraction))
	closest = (start[0] + fraction * segment_x, start[1] + fraction * segment_y)
	return math.hypot(point[0] - closest[0], point[1] - closest[1])


def run() -> None:
	experiment_id = "exp_12_corner"
	run_id = create_run_id(experiment_id)
	environment = Environment(name="Two-wall corner")
	wall_segments = [((3.0, -3.0), (3.0, 3.0)), ((0.0, 2.0), (3.0, 2.0))]
	for start, end in wall_segments:
		environment.add_wall(start, end)
	pose = Pose(0.0, 0.0, 0.0)
	lidar = Lidar(field_of_view=math.pi, ray_count=19, max_range=6.0)

	started = perf_counter()
	scan = lidar.scan(pose, environment)
	runtime = perf_counter() - started
	metrics = print_scan_metrics(scan, runtime)
	hit_points = [point for point in scan.endpoints if point is not None]
	geometry_error = max(
		min(_point_segment_distance(point, start, end) for start, end in wall_segments)
		for point in hit_points
	) if hit_points else math.inf
	passed = bool(hit_points) and geometry_error <= 1e-9
	print(f"Maximum hit-to-wall distance: {geometry_error:.12f} m")
	print("Observation: endpoints should lie on either the vertical or horizontal wall.")
	print(f"Result: {'PASS' if passed else 'FAIL'}")

	figure_path = save_scan_figure(
		run_id, "Experiment 1.2 - Two-Wall Corner", environment, pose, scan, lidar.max_range
	)
	csv_path, json_path = save_measurements(
		run_id,
		experiment_id,
		[(0.0, pose, scan)],
		{
			"purpose": "Check that corner scan endpoints correspond to wall segments",
			"environment": {"wall_segments": wall_segments},
			"robot_initial_pose": [pose.x, pose.y, pose.theta],
			"trajectory": [[pose.x, pose.y, pose.theta]],
			"lidar": {
				"field_of_view_rad": lidar.field_of_view,
				"ray_count": lidar.ray_count,
				"angular_resolution_rad": lidar.angular_resolution,
				"max_range_m": lidar.max_range,
			},
			"maximum_hit_to_wall_distance_m": geometry_error,
			"metrics": metrics,
			"measurement_runtime_s": runtime,
			"result": "PASS" if passed else "FAIL",
		},
	)
	print(f"Run ID: {run_id}")
	print(f"Figure: {figure_path.relative_to(figure_path.parents[2])}")
	print(f"Data CSV: {csv_path.relative_to(csv_path.parents[2])}")
	print(f"Data JSON: {json_path.relative_to(json_path.parents[2])}")
	if not passed:
		raise SystemExit(1)


if __name__ == "__main__":
	run()