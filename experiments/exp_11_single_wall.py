"""Experiment 1.1: compare a forward LiDAR ray with a single wall."""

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


def run() -> None:
	experiment_id = "exp_11_single_wall"
	run_id = create_run_id(experiment_id)
	environment = Environment(name="Single vertical wall")
	environment.add_wall((3.0, -4.0), (3.0, 4.0))
	pose = Pose(0.0, 0.0, 0.0)
	lidar = Lidar(field_of_view=math.radians(90.0), ray_count=9, max_range=6.0)

	started = perf_counter()
	scan = lidar.scan(pose, environment)
	runtime = perf_counter() - started
	metrics = print_scan_metrics(scan, runtime)
	center_range = scan.ranges[len(scan.ranges) // 2]
	passed = (
		metrics["valid_count"] == lidar.ray_count
		and center_range is not None
		and abs(center_range - 3.0) <= 1e-9
	)
	print(f"Center-ray expected distance: 3.000000 m; measured: {center_range:.6f} m")
	print(f"Result: {'PASS' if passed else 'FAIL'}")

	figure_path = save_scan_figure(
		run_id, "Experiment 1.1 - Single Wall", environment, pose, scan, lidar.max_range
	)
	csv_path, json_path = save_measurements(
		run_id,
		experiment_id,
		[(0.0, pose, scan)],
		{
			"purpose": "Validate ray distance against a vertical wall",
			"environment": {"wall": [[3.0, -4.0], [3.0, 4.0]]},
			"robot_initial_pose": [pose.x, pose.y, pose.theta],
			"trajectory": [[pose.x, pose.y, pose.theta]],
			"lidar": {
				"field_of_view_rad": lidar.field_of_view,
				"ray_count": lidar.ray_count,
				"angular_resolution_rad": lidar.angular_resolution,
				"max_range_m": lidar.max_range,
			},
			"expected_center_ray_range_m": 3.0,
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