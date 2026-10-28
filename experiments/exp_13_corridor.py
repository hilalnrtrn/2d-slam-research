"""Experiment 1.3: animate LiDAR measurements along a straight corridor."""

import math
from time import perf_counter

from simulator.environment import Environment
from simulator.lidar import Lidar, LidarScan
from simulator.robot import Pose, Robot
from experiments.exp_01_lidar_utils import (
	create_run_id,
	print_scan_metrics,
	save_measurements,
	save_scan_animation,
	save_scan_figure,
)


def run() -> None:
	experiment_id = "exp_13_corridor"
	run_id = create_run_id(experiment_id)
	environment = Environment(name="Parallel-wall corridor")
	environment.add_wall((-2.0, -1.0), (14.0, -1.0))
	environment.add_wall((-2.0, 1.0), (14.0, 1.0))
	initial_pose = Pose(0.0, 0.0, 0.0)
	speed = 0.5
	time_step = 0.2
	frame_count = 21
	lidar = Lidar(field_of_view=math.pi, ray_count=19, max_range=6.0)
	robot = Robot(initial_pose)
	frames: list[tuple[Pose, LidarScan]] = []
	data_frames: list[tuple[float, Pose, LidarScan]] = []
	total_scan_time = 0.0
	passed = True
	for frame_index in range(frame_count):
		if frame_index > 0:
			robot.move_forward(speed, time_step)
		started = perf_counter()
		scan = lidar.scan(robot.pose, environment)
		total_scan_time += perf_counter() - started
		frames.append((robot.pose, scan))
		data_frames.append((frame_index * time_step, robot.pose, scan))
		# The two side-looking rays are exactly perpendicular to the corridor walls.
		passed &= (
			scan.ranges[0] is not None
			and abs(scan.ranges[0] - 1.0) <= 1e-9
			and scan.ranges[-1] is not None
			and abs(scan.ranges[-1] - 1.0) <= 1e-9
		)

	last_scan = frames[-1][1]
	metrics = print_scan_metrics(last_scan, total_scan_time)
	print(f"Robot poses recorded: {len(robot.trajectory)}")
	print(f"Side-wall expected range: 1.000000 m; first/last rays: {last_scan.ranges[0]:.6f}, {last_scan.ranges[-1]:.6f} m")
	print(f"Result: {'PASS' if passed else 'FAIL'}")
	figure_path = save_scan_figure(
		run_id,
		"Experiment 1.3 - Corridor (final pose)",
		environment,
		robot.pose,
		last_scan,
		lidar.max_range,
		robot.trajectory,
	)
	gif_path = save_scan_animation(
		run_id,
		"Experiment 1.3 - LiDAR in Corridor",
		environment,
		frames,
		lidar.max_range,
		trajectory=robot.trajectory,
	)
	csv_path, json_path = save_measurements(
		run_id,
		experiment_id,
		data_frames,
		{
			"purpose": "Observe parallel-wall ranges while the robot moves along a corridor",
			"environment": {"parallel_walls_y_m": [-1.0, 1.0], "x_limits_m": [-2.0, 14.0]},
			"robot_initial_pose": [initial_pose.x, initial_pose.y, initial_pose.theta],
			"robot_trajectory": [[pose.x, pose.y, pose.theta] for pose in robot.trajectory],
			"motion": {"forward_speed_m_s": speed, "time_step_s": time_step, "frame_count": frame_count},
			"lidar": {
				"field_of_view_rad": lidar.field_of_view,
				"ray_count": lidar.ray_count,
				"angular_resolution_rad": lidar.angular_resolution,
				"max_range_m": lidar.max_range,
			},
			"final_scan_metrics": metrics,
			"total_ray_cast_runtime_s_excludes_rendering": total_scan_time,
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