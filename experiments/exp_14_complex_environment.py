"""Experiment 1.4: scan a bounded world containing rectangular obstacles."""

import math
from time import perf_counter

from simulator.environment import Environment
from simulator.lidar import Lidar
from simulator.robot import Pose
from experiments.exp_01_lidar_utils import (
	create_run_id,
	print_scan_metrics,
	save_measurements,
	save_scan_animation,
	save_scan_figure,
)


def _point_segment_distance(point, start, end) -> float:
	segment_x = end[0] - start[0]
	segment_y = end[1] - start[1]
	length_squared = segment_x * segment_x + segment_y * segment_y
	fraction = ((point[0] - start[0]) * segment_x + (point[1] - start[1]) * segment_y) / length_squared
	fraction = min(1.0, max(0.0, fraction))
	return math.hypot(
	point[0] - (start[0] + fraction * segment_x),
	point[1] - (start[1] + fraction * segment_y),
	)


def run() -> None:
	experiment_id = "exp_14_complex_environment"
	run_id = create_run_id(experiment_id)
	environment = Environment(name="Bounded environment with obstacles")
	environment.add_boundary(0.0, 0.0, 10.0, 8.0)
	obstacles = [(3.0, 1.0, 4.0, 4.0), (6.0, 5.0, 8.0, 6.0), (6.0, 1.0, 7.0, 2.5)]
	for rectangle in obstacles:
		environment.add_rectangle(*rectangle)
	pose = Pose(1.0, 1.0, math.radians(25.0))
	lidar = Lidar(field_of_view=2.0 * math.pi, ray_count=120, max_range=8.0)

	started = perf_counter()
	scan = lidar.scan(pose, environment)
	runtime = perf_counter() - started
	metrics = print_scan_metrics(scan, runtime)
	hit_points = [point for point in scan.endpoints if point is not None]
	geometry_error = max(
		min(_point_segment_distance(point, start, end) for start, end in environment.walls)
		for point in hit_points
	) if hit_points else math.inf
	passed = bool(hit_points) and geometry_error <= 1e-9
	print(f"Maximum hit-to-wall distance: {geometry_error:.12f} m")
	print(f"Maximum range: {lidar.max_range:.3f} m")
	print(f"Result: {'PASS' if passed else 'FAIL'}")

	figure_path = save_scan_figure(
		run_id, "Experiment 1.4 - Multiple Obstacles", environment, pose, scan, lidar.max_range
	)
	animation_frames = [(pose, scan) for _ in range(16)]
	visible_counts = [max(1, round(lidar.ray_count * (index + 1) / 16)) for index in range(16)]
	gif_path = save_scan_animation(
		run_id,
		"Experiment 1.4 - LiDAR Scan Sweep",
		environment,
		animation_frames,
		lidar.max_range,
		visible_counts,
	)
	csv_path, json_path = save_measurements(
		run_id,
		experiment_id,
		[(0.0, pose, scan)],
		{
			"purpose": "Inspect nearest ray returns in a bounded multi-obstacle environment",
			"environment": {"boundary_m": [0.0, 0.0, 10.0, 8.0], "obstacle_rectangles_m": obstacles},
			"robot_initial_pose": [pose.x, pose.y, pose.theta],
			"trajectory": [[pose.x, pose.y, pose.theta]],
			"lidar": {
				"field_of_view_rad": lidar.field_of_view,
				"ray_count": lidar.ray_count,
				"angular_resolution_rad": lidar.angular_resolution,
				"max_range_m": lidar.max_range,
			},
			"metrics": metrics,
			"maximum_hit_to_wall_distance_m": geometry_error,
			"measurement_runtime_s_excludes_rendering": runtime,
			"result": "PASS" if passed else "FAIL",
		},
	)
	print(f"Run ID: {run_id}")
	print(f"Figure: {figure_path.relative_to(figure_path.parents[2])}")
	print(f"Animation: {gif_path.relative_to(gif_path.parents[2])}")
	print(f"Data CSV: {csv_path.relative_to(csv_path.parents[2])}")
	print(f"Data JSON: {json_path.relative_to(json_path.parents[2])}")
	if not passed:
		raise SystemExit(1)


if __name__ == "__main__":
	run()