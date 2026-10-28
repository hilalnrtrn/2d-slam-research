"""Stage 3: independent Ground Truth versus incremental-motion odometry."""

import argparse
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt

from experiments.stage_3_visualization import (
	DATA,
	FIGURES,
	create_run_id,
	save_animation,
	save_summary_figure,
	save_timeseries,
)
from simulator.encoder import IncrementalMotionSensor, MotionNoiseConfig
from simulator.environment import Environment
from simulator.ground_truth import wrap_to_pi
from simulator.lidar import Lidar
from simulator.robot import Pose, Robot


@dataclass(frozen=True)
class Command:
	"""A constant-twist command applied once per integration step."""

	linear_speed_m_s: float
	angular_speed_rad_s: float
	steps: int


@dataclass(frozen=True)
class Sample:
	index: int
	time_s: float
	ground_truth_pose: Pose
	odometry_pose: Pose
	true_delta_s_m: float
	true_delta_theta_rad: float
	measured_delta_s_m: float
	measured_delta_theta_rad: float
	translation_noise_m: float
	rotation_noise_rad: float
	position_error_m: float
	orientation_error_rad: float


CONFIGURATIONS = {
	"2A": ("exp_2a_perfect_odometry", "Experiment 2A — Perfect motion / perfect odometry",
		MotionNoiseConfig(0.0, 0.0, "perfect"), 314159, 1),
	"2B": ("exp_2b_low_motion_noise", "Experiment 2B — Low motion-measurement noise",
		MotionNoiseConfig(0.01, 0.01, "low"), 314159, 1),
	"2C": ("exp_2c_medium_motion_noise", "Experiment 2C — Medium motion-measurement noise",
		MotionNoiseConfig(0.05, 0.05, "medium"), 314159, 1),
	"2D": ("exp_2d_high_motion_noise", "Experiment 2D — High motion-measurement noise",
		MotionNoiseConfig(0.15, 0.15, "high"), 314159, 1),
	"2E": ("exp_2e_long_duration_drift", "Experiment 2E — Long-duration accumulated drift",
		MotionNoiseConfig(0.05, 0.05, "medium"), 271828, 5),
}


def base_route() -> list[Command]:
	"""A 16 s route with straight motion and two opposing 90-degree arcs."""
	return [
		Command(0.5, 0.0, 50),
		Command(0.45, math.pi / 6.0, 30),
		Command(0.5, 0.0, 50),
		Command(0.45, -math.pi / 6.0, 30),
	]


def integrate_odometry(pose: Pose, delta_s_m: float, delta_theta_rad: float) -> Pose:
	"""Integrate only an incremental measurement, never a Ground Truth pose.

	For a nonzero heading increment this is the exact constant-curvature arc
	defined by the measured arc length and heading increment.
	"""
	if abs(delta_theta_rad) < 1e-12:
		x = pose.x + delta_s_m * math.cos(pose.theta)
		y = pose.y + delta_s_m * math.sin(pose.theta)
	else:
		radius = delta_s_m / delta_theta_rad
		x = pose.x + radius * (math.sin(pose.theta + delta_theta_rad) - math.sin(pose.theta))
		y = pose.y - radius * (math.cos(pose.theta + delta_theta_rad) - math.cos(pose.theta))
	return Pose(x, y, wrap_to_pi(pose.theta + delta_theta_rad))


def build_environment() -> Environment:
	"""A broad static world solely for LiDAR visualization; it does not correct odometry."""
	environment = Environment(name="Stage 3 odometry route")
	environment.add_boundary(-5.0, -5.0, 42.0, 30.0)
	environment.add_rectangle(12.0, 3.0, 14.0, 6.0)
	environment.add_rectangle(22.0, 14.0, 25.0, 16.0)
	return environment


def run_simulation(noise: MotionNoiseConfig, seed: int, laps: int) -> tuple[list[Sample], dict]:
	"""Generate true motion and independently integrate noisy measurements."""
	time_step_s = 0.1
	initial_pose = Pose(2.0, 2.0, 0.0)
	robot = Robot(initial_pose)  # Actual simulated robot: Ground Truth source.
	odometry_pose = initial_pose  # Initial alignment is the sole shared pose.
	sensor = IncrementalMotionSensor(noise, seed)
	samples = [Sample(0, 0.0, initial_pose, odometry_pose, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)]
	total_distance_m = 0.0
	step = 0
	for _ in range(laps):
		for command in base_route():
			for _ in range(command.steps):
				true_delta_s_m = command.linear_speed_m_s * time_step_s
				true_delta_theta_rad = command.angular_speed_rad_s * time_step_s
				# The actual robot executes the command independently of the estimator.
				ground_truth_pose = robot.move(
					command.linear_speed_m_s, command.angular_speed_rad_s, time_step_s
				)
				measurement = sensor.measure(true_delta_s_m, true_delta_theta_rad)
				odometry_pose = integrate_odometry(
					odometry_pose, measurement.delta_s_m, measurement.delta_theta_rad
				)
				step += 1
				total_distance_m += abs(true_delta_s_m)
				position_error_m = math.hypot(
					odometry_pose.x - ground_truth_pose.x, odometry_pose.y - ground_truth_pose.y
				)
				orientation_error_rad = wrap_to_pi(odometry_pose.theta - ground_truth_pose.theta)
				samples.append(Sample(
					step, step * time_step_s, ground_truth_pose, odometry_pose,
					true_delta_s_m, true_delta_theta_rad, measurement.delta_s_m,
					measurement.delta_theta_rad, measurement.translation_noise_m,
					measurement.rotation_noise_rad, position_error_m, orientation_error_rad,
				))
	return samples, {
		"time_step_s": time_step_s,
		"duration_s": samples[-1].time_s,
		"integration_steps": len(samples) - 1,
		"total_ground_truth_distance_m": total_distance_m,
		"initial_pose": [initial_pose.x, initial_pose.y, initial_pose.theta],
		"commands_per_lap": [asdict(command) for command in base_route()],
		"laps": laps,
	}


def metrics_for(samples: list[Sample]) -> dict:
	position_errors = [sample.position_error_m for sample in samples]
	orientation_errors = [sample.orientation_error_rad for sample in samples]
	return {
		"position_rmse_m": math.sqrt(sum(error * error for error in position_errors) / len(position_errors)),
		"orientation_rmse_rad": math.sqrt(sum(error * error for error in orientation_errors) / len(orientation_errors)),
		"maximum_position_error_m": max(position_errors),
		"mean_position_error_m": sum(position_errors) / len(position_errors),
		"maximum_absolute_orientation_error_rad": max(abs(error) for error in orientation_errors),
		"final_position_error_m": position_errors[-1],
		"final_orientation_error_rad": abs(orientation_errors[-1]),
		"initial_position_error_m": position_errors[0],
		"initial_orientation_error_rad": abs(orientation_errors[0]),
		"final_ground_truth_pose": list(asdict(samples[-1].ground_truth_pose).values()),
		"final_odometry_pose": list(asdict(samples[-1].odometry_pose).values()),
	}


def run_experiment(key: str, show: bool = False) -> dict:
	experiment_id, title, noise, seed, laps = CONFIGURATIONS[key]
	run_id = create_run_id(experiment_id)
	samples, motion = run_simulation(noise, seed, laps)
	metrics = metrics_for(samples)
	perfect_validation = (
		metrics["maximum_position_error_m"] <= 1e-10
		and metrics["maximum_absolute_orientation_error_rad"] <= 1e-10
	)
	validation = {
		"finite_metrics": all(math.isfinite(value) for value in (
			metrics["position_rmse_m"], metrics["orientation_rmse_rad"],
			metrics["maximum_position_error_m"], metrics["final_position_error_m"])),
		"perfect_odometry_tolerance_m_and_rad": 1e-10 if key == "2A" else None,
		"perfect_odometry_matches_ground_truth": perfect_validation if key == "2A" else None,
	}
	result = "PASS" if validation["finite_metrics"] and (key != "2A" or perfect_validation) else "FAIL"
	environment = build_environment()
	lidar = Lidar(field_of_view=math.pi, ray_count=45, max_range=10.0)
	png_path = save_summary_figure(run_id, title, samples, long_duration=(key == "2E"))
	gif_path = save_animation(run_id, title, environment, lidar, samples, show=show)
	metadata = {
		"experiment_id": experiment_id,
		"run_id": run_id,
		"purpose": "Compare actual simulated Ground Truth against independently integrated incremental-motion odometry.",
		"units": {"position": "m", "orientation": "rad", "time": "s"},
		"ground_truth_definition": "Pose returned by Robot.move from ideal commanded constant-twist motion; it is not used to correct odometry.",
		"odometry_integration": "Exact constant-curvature integration of independently measured delta_s_m and delta_theta_rad.",
		"noise_model": {
			"assumption": "Only motion measurements are noisy; actual robot motion remains deterministic.",
			"translation_noise": "Gaussian(0, abs(true_delta_s_m) * translation_relative_std)",
			"rotation_noise": "Gaussian(0, abs(true_delta_theta_rad) * rotation_relative_std)",
			"configuration": asdict(noise), "random_seed": seed,
		},
		"motion": motion,
		"metrics": metrics,
		"metric_definitions": {
			"position_error_m": "sqrt((x_odom-x_gt)^2 + (y_odom-y_gt)^2)",
			"position_rmse_m": "sqrt(mean(position_error_m^2))",
			"orientation_error_rad": "wrap_to_pi(theta_odom-theta_gt)",
		},
		"validation_checks": validation,
		"result": result,
		"artifacts": {"png": str(png_path.relative_to(png_path.parents[2])), "gif": str(gif_path.relative_to(gif_path.parents[2])),
			"csv": f"results/data/{run_id}.csv", "json": f"results/data/{run_id}.json"},
		"limitations": [
			"This is an abstract incremental-motion measurement model, not calibrated wheel-encoder hardware.",
			"No collision dynamics, wheel slip, IMU, localization correction, mapping, or SLAM is modeled.",
		],
	}
	csv_path, json_path = save_timeseries(run_id, experiment_id, samples, metadata)
	if not all(path.exists() and path.stat().st_size > 0 for path in (png_path, gif_path, csv_path, json_path)):
		raise RuntimeError("A required Stage 3 artifact was not created")
	print(f"{key}: {result} | run_id={run_id}")
	print(json.dumps(metrics, indent=2))
	return {"key": key, "experiment_id": experiment_id, "run_id": run_id, "noise": noise,
		"seed": seed, "motion": motion, "metrics": metrics, "result": result,
		"artifacts": metadata["artifacts"]}


def save_comparison(results: list[dict]) -> tuple[Path, Path]:
	"""Save the required 2A–2D comparison PNG and all-five summary CSV."""
	comparison_id = f"stage_3_summary_{Path(create_run_id('stage_3_summary')).name.removeprefix('stage_3_summary_')}"
	csv_path = DATA / f"{comparison_id}.csv"
	with csv_path.open("x", newline="", encoding="utf-8") as output:
		fields = ["experiment_key", "experiment_id", "run_id", "noise_label", "translation_relative_std",
			"rotation_relative_std", "random_seed", "duration_s", "integration_steps", "position_rmse_m",
			"final_position_error_m", "final_orientation_error_rad", "maximum_position_error_m", "result"]
		writer = __import__("csv").DictWriter(output, fieldnames=fields)
		writer.writeheader()
		for result in results:
			writer.writerow({"experiment_key": result["key"], "experiment_id": result["experiment_id"], "run_id": result["run_id"],
				"noise_label": result["noise"].label, "translation_relative_std": result["noise"].translation_relative_std,
				"rotation_relative_std": result["noise"].rotation_relative_std, "random_seed": result["seed"],
				"duration_s": result["motion"]["duration_s"], "integration_steps": result["motion"]["integration_steps"],
				"position_rmse_m": result["metrics"]["position_rmse_m"], "final_position_error_m": result["metrics"]["final_position_error_m"],
				"final_orientation_error_rad": result["metrics"]["final_orientation_error_rad"],
				"maximum_position_error_m": result["metrics"]["maximum_position_error_m"], "result": result["result"]})
	figure_path = FIGURES / f"{comparison_id}.png"
	short = [result for result in results if result["key"] in {"2A", "2B", "2C", "2D"}]
	figure, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=150)
	keys = [result["key"] for result in short]
	axes[0].bar(keys, [result["metrics"]["position_rmse_m"] for result in short], color="#1261a0")
	axes[0].set(title="2A–2D position RMSE", xlabel="Experiment", ylabel="RMSE (m)")
	axes[1].bar(keys, [result["metrics"]["final_position_error_m"] for result in short], color="#e07a20")
	axes[1].set(title="2A–2D final position error", xlabel="Experiment", ylabel="Error (m)")
	for axis in axes:
		axis.grid(True, axis="y", linestyle=":", alpha=0.6)
	figure.tight_layout()
	figure.savefig(figure_path, bbox_inches="tight")
	plt.close(figure)
	return figure_path, csv_path


def result_from_json(path_text: str) -> dict:
	"""Recover completed-run metadata to make a summary without rerunning it."""
	with Path(path_text).open(encoding="utf-8") as input_file:
		metadata = json.load(input_file)
	noise = metadata["noise_model"]["configuration"]
	key = next(key for key, value in CONFIGURATIONS.items() if value[0] == metadata["experiment_id"])
	return {
		"key": key,
		"experiment_id": metadata["experiment_id"],
		"run_id": metadata["run_id"],
		"noise": MotionNoiseConfig(**noise),
		"seed": metadata["noise_model"]["random_seed"],
		"motion": metadata["motion"],
		"metrics": metadata["metrics"],
		"result": metadata["result"],
	}


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Run Stage 3 Ground Truth vs odometry experiments")
	parser.add_argument("--experiment", choices=(*CONFIGURATIONS, "all"), default="all")
	parser.add_argument("--show", action="store_true", help="Open the live Matplotlib animation window")
	parser.add_argument("--summary-json", nargs=5, metavar="JSON", help="Create only the summary from five completed run JSON files")
	arguments = parser.parse_args()
	if arguments.summary_json:
		figure, summary = save_comparison([result_from_json(path) for path in arguments.summary_json])
		print(f"Comparison figure: {figure}")
		print(f"Summary CSV: {summary}")
		raise SystemExit(0)
	selected = arguments.experiment
	keys = list(CONFIGURATIONS) if selected == "all" else [selected]
	results = [run_experiment(key, show=arguments.show) for key in keys]
	if selected == "all":
		figure, summary = save_comparison(results)
		print(f"Comparison figure: {figure}")
		print(f"Summary CSV: {summary}")
	if any(result["result"] != "PASS" for result in results):
		raise SystemExit(1)
