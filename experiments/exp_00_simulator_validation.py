"""Experiment 0.1: validate straight-line robot motion."""

import argparse
import math

import matplotlib.pyplot as plt

from simulator.ground_truth import GroundTruth
from simulator.robot import Pose, Robot


def _position_error(expected: Pose, calculated: Pose) -> float:
	return math.hypot(expected.x - calculated.x, expected.y - calculated.y)


def _heading_error(expected: Pose, calculated: Pose) -> float:
	wrapped_difference = (expected.theta - calculated.theta + math.pi) % (2.0 * math.pi) - math.pi
	return abs(wrapped_difference)


def _print_result(name: str, initial: Pose, expected: Pose, calculated: Pose, tolerance: float) -> bool:
	position_error = _position_error(expected, calculated)
	heading_error = _heading_error(expected, calculated)
	passed = position_error <= tolerance and heading_error <= tolerance
	print(f"{name}")
	print(f"Initial pose:    ({initial.x:.6f}, {initial.y:.6f}, {initial.theta:.6f})")
	print(f"Expected pose:   ({expected.x:.6f}, {expected.y:.6f}, {expected.theta:.6f})")
	print(f"Calculated pose: ({calculated.x:.6f}, {calculated.y:.6f}, {calculated.theta:.6f})")
	print(f"Position error: {position_error:.12f} m")
	print(f"Heading error:  {heading_error:.12f} rad")
	print(f"Result: {'PASS' if passed else 'FAIL'} (tolerance={tolerance:g})")
	return passed


def _draw_trajectory(axis, trajectory: list[Pose], label: str, color: str) -> None:
	"""Draw recorded poses plus start, final robot position, and heading."""
	x_values = [pose.x for pose in trajectory]
	y_values = [pose.y for pose in trajectory]
	final_pose = trajectory[-1]
	axis.plot(x_values, y_values, color=color, linewidth=2, label=f"{label} trajectory")
	axis.scatter(x_values[0], y_values[0], color="seagreen", s=65, label="Start")
	axis.scatter(x_values[-1], y_values[-1], color="firebrick", s=65, label="Final position")
	axis.scatter(final_pose.x, final_pose.y, color=color, s=24, label="Robot")
	axis.quiver(
		final_pose.x,
		final_pose.y,
		math.cos(final_pose.theta),
		math.sin(final_pose.theta),
		angles="xy",
		scale_units="xy",
		scale=2,
		color="black",
		label="Heading",
	)
	axis.set_xlabel("X position (m)")
	axis.set_ylabel("Y position (m)")
	axis.set_aspect("equal", adjustable="datalim")
	axis.grid(True, linestyle=":", alpha=0.6)
	axis.legend()


def run() -> None:
	initial_pose = Pose(0.0, 0.0, 0.0)
	speed = 1.0
	duration = 2.0
	time_step = 0.1
	tolerance = 1e-9

	robot = Robot(initial_pose)
	ground_truth = GroundTruth(initial_pose)
	steps = round(duration / time_step)
	for _ in range(steps):
		robot.move_forward(speed, time_step)

	expected_pose = ground_truth.straight_line_pose(speed, duration)
	calculated_pose = robot.pose
	position_error = math.hypot(
		expected_pose.x - calculated_pose.x,
		expected_pose.y - calculated_pose.y,
	)
	heading_error = abs(expected_pose.theta - calculated_pose.theta)
	passed = position_error <= tolerance and heading_error <= tolerance

	print(f"Expected pose:   ({expected_pose.x:.6f}, {expected_pose.y:.6f}, {expected_pose.theta:.6f})")
	print(f"Calculated pose: ({calculated_pose.x:.6f}, {calculated_pose.y:.6f}, {calculated_pose.theta:.6f})")
	print(f"Position error: {position_error:.12f} m")
	print(f"Heading error:  {heading_error:.12f} rad")
	print(f"Result: {'PASS' if passed else 'FAIL'} (tolerance={tolerance:g})")

	trajectory_x = [pose.x for pose in robot.trajectory]
	trajectory_y = [pose.y for pose in robot.trajectory]
	figure, axis = plt.subplots()
	axis.plot(trajectory_x, trajectory_y, color="steelblue", linewidth=2, label="Robot trajectory")
	axis.scatter(*trajectory_x[:1], *trajectory_y[:1], color="seagreen", s=70, label="Start")
	axis.scatter(*trajectory_x[-1:], *trajectory_y[-1:], color="firebrick", s=70, label="Final position")
	axis.scatter(calculated_pose.x, calculated_pose.y, color="steelblue", s=24, label="Robot")
	axis.quiver(
		calculated_pose.x,
		calculated_pose.y,
		math.cos(calculated_pose.theta),
		math.sin(calculated_pose.theta),
		angles="xy",
		scale_units="xy",
		scale=2,
		color="black",
		label="Heading",
	)
	axis.set_title("Experiment 0.1 - Straight-Line Robot Motion")
	axis.set_xlabel("X position (m)")
	axis.set_ylabel("Y position (m)")
	axis.set_aspect("equal", adjustable="datalim")
	axis.grid(True, linestyle=":", alpha=0.6)
	axis.legend()
	figure.tight_layout()
	plt.show()


def run_turning() -> None:
	initial_pose = Pose(0.0, 0.0, 0.0)
	linear_speed = 1.0
	duration = 2.0
	time_step = 0.1
	angular_speed = math.pi / 4.0
	tolerance = 1e-9

	figure, axes = plt.subplots(1, 2, figsize=(11, 5))
	all_passed = True
	for axis, direction, label, color in (
		(axes[0], 1.0, "Left turn", "steelblue"),
		(axes[1], -1.0, "Right turn", "darkorange"),
	):
		turn_rate = direction * angular_speed
		robot = Robot(initial_pose)
		steps = round(duration / time_step)
		for _ in range(steps):
			robot.move(linear_speed, turn_rate, time_step)

		expected_pose = GroundTruth(initial_pose).constant_twist_pose(
			linear_speed, turn_rate, duration
		)
		all_passed &= _print_result(
			f"Experiment 0.2 - {label} ({turn_rate:+.6f} rad/s)",
			initial_pose,
			expected_pose,
			robot.pose,
			tolerance,
		)
		axis.set_title(label)
		_draw_trajectory(axis, robot.trajectory, label, color)

	figure.suptitle("Experiment 0.2 - Constant-Speed Turning")
	figure.tight_layout()
	plt.show()
	if not all_passed:
		raise SystemExit(1)


def run_square() -> None:
	initial_pose = Pose(0.0, 0.0, 0.0)
	speed = 1.0
	side_length = 1.0
	time_step = 0.1
	turn_rate = math.pi / 2.0
	turn_duration = math.pi / (2.0 * turn_rate)
	tolerance = 1e-9
	side_duration = side_length / speed
	steps_per_side = round(side_duration / time_step)
	steps_per_turn = round(turn_duration / time_step)

	robot = Robot(initial_pose)
	expected_pose = initial_pose
	for _ in range(4):
		for _ in range(steps_per_side):
			robot.move(speed, 0.0, time_step)
		expected_pose = GroundTruth(expected_pose).constant_twist_pose(speed, 0.0, side_duration)

		for _ in range(steps_per_turn):
			robot.move(0.0, turn_rate, time_step)
		expected_pose = GroundTruth(expected_pose).constant_twist_pose(0.0, turn_rate, turn_duration)

	position_error = _position_error(initial_pose, robot.pose)
	heading_error = _heading_error(initial_pose, robot.pose)
	passed = position_error <= tolerance and heading_error <= tolerance
	print("Experiment 0.3 - Square Trajectory")
	print(f"Initial pose:    ({initial_pose.x:.6f}, {initial_pose.y:.6f}, {initial_pose.theta:.6f})")
	print(f"Expected pose:   ({initial_pose.x:.6f}, {initial_pose.y:.6f}, {initial_pose.theta:.6f})")
	print(f"Calculated pose: ({robot.pose.x:.6f}, {robot.pose.y:.6f}, {robot.pose.theta:.6f})")
	print(f"Position error: {position_error:.12f} m")
	print(f"Heading error:  {heading_error:.12f} rad")
	print(f"Result: {'PASS' if passed else 'FAIL'} (tolerance={tolerance:g})")
	print(f"Side length: {side_length:.1f} m")
	print(
		f"Turn per corner: {math.degrees(turn_rate * turn_duration):.1f} degrees "
		f"at {turn_rate:.6f} rad/s for {turn_duration:.1f} s"
	)

	figure, axis = plt.subplots()
	_draw_trajectory(axis, robot.trajectory, "Square path", "steelblue")
	axis.set_title("Experiment 0.3 - Square Trajectory")
	figure.tight_layout()
	plt.show()
	if not passed:
		raise SystemExit(1)


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Run a staged robot motion experiment")
	parser.add_argument("--experiment", choices=("0.1", "0.2", "0.3"), default="0.1")
	selected_experiment = parser.parse_args().experiment
	if selected_experiment == "0.2":
		run_turning()
	elif selected_experiment == "0.3":
		run_square()
	else:
		run()