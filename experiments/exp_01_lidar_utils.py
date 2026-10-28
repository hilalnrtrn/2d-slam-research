"""Shared plotting and append-only artifact helpers for LiDAR experiments."""

from datetime import datetime
import csv
import json
from pathlib import Path
import math

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle

from simulator.environment import Environment
from simulator.lidar import LidarScan
from simulator.robot import Pose

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "figures"
DATA = ROOT / "results" / "data"


def create_run_id(experiment_id: str) -> str:
	"""Use a timestamp and ensure none of this run's artifact paths exist."""
	while True:
		run_id = f"{experiment_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
		stems = [FIGURES / f"{run_id}.png", FIGURES / f"{run_id}.gif"]
		stems.extend([DATA / f"{run_id}.csv", DATA / f"{run_id}.json"])
		if not any(path.exists() for path in stems):
			return run_id


def scan_metrics(scan: LidarScan) -> dict[str, float | int | None]:
	valid = [distance for distance in scan.ranges if distance is not None]
	return {
		"ray_count": len(scan.ranges),
		"valid_count": len(valid),
		"no_hit_count": len(scan.ranges) - len(valid),
		"minimum_valid_distance_m": min(valid) if valid else None,
		"maximum_valid_distance_m": max(valid) if valid else None,
		"average_valid_distance_m": sum(valid) / len(valid) if valid else None,
	}


def draw_environment(axis, environment: Environment) -> None:
	for index, rectangle in enumerate(environment.rectangles):
		xmin, ymin, xmax, ymax = rectangle
		axis.add_patch(
			Rectangle(
				(xmin, ymin), xmax - xmin, ymax - ymin,
				facecolor="#e7a66b", edgecolor="#704214", alpha=0.45,
				linewidth=1.5, label="Obstacle" if index == 0 else None,
			)
		)
	for index, (start, end) in enumerate(environment.walls):
		axis.plot(
			[start[0], end[0]], [start[1], end[1]],
			color="#333333", linewidth=2.5,
			label="Wall" if index == 0 else None,
		)


def draw_scan(
	axis,
	environment: Environment,
	pose: Pose,
	scan: LidarScan,
	max_range: float,
	trajectory: list[Pose] | None = None,
) -> None:
	draw_environment(axis, environment)
	if trajectory:
		axis.plot(
			[point.x for point in trajectory],
			[point.y for point in trajectory],
			color="#1261a0",
			linewidth=1.5,
			alpha=0.75,
			label="Recorded robot path",
		)
		axis.scatter(trajectory[0].x, trajectory[0].y, color="seagreen", s=45, label="Start")
	axis.scatter(pose.x, pose.y, marker="o", s=70, color="#1261a0", label="Robot")
	axis.quiver(
		pose.x, pose.y, math.cos(pose.theta), math.sin(pose.theta),
		angles="xy", scale_units="xy", scale=2.5, color="#1261a0", label="Heading",
	)
	for angle, distance, endpoint in zip(scan.angles, scan.ranges, scan.endpoints):
		end = endpoint if endpoint is not None else (
			pose.x + max_range * math.cos(angle),
			pose.y + max_range * math.sin(angle),
		)
		axis.plot([pose.x, end[0]], [pose.y, end[1]], color="#76a9d2", linewidth=0.8, alpha=0.7)
		if endpoint is not None:
			axis.scatter(endpoint[0], endpoint[1], color="#c43d3d", s=13, zorder=3)
	axis.scatter([], [], color="#c43d3d", s=18, label="LiDAR hit")
	axis.set_aspect("equal", adjustable="datalim")
	axis.set_xlabel("X position (m)")
	axis.set_ylabel("Y position (m)")
	axis.grid(True, linestyle=":", alpha=0.5)
	axis.legend(loc="best")

def save_scan_figure(
	run_id: str,
	experiment_title: str,
	environment: Environment,
	pose: Pose,
	scan: LidarScan,
	max_range: float,
	trajectory: list[Pose] | None = None,
) -> Path:
	path = FIGURES / f"{run_id}.png"
	if path.exists():
		raise FileExistsError(path)
	figure, axis = plt.subplots(figsize=(9, 7), dpi=150)
	draw_scan(axis, environment, pose, scan, max_range, trajectory)
	axis.set_title(experiment_title)
	figure.tight_layout()
	figure.savefig(path, bbox_inches="tight")
	plt.close(figure)
	return path


def save_scan_animation(
	run_id: str,
	experiment_title: str,
	environment: Environment,
	frames: list[tuple[Pose, LidarScan]],
	max_range: float,
	visible_ray_counts: list[int] | None = None,
	trajectory: list[Pose] | None = None,
) -> Path:
	path = FIGURES / f"{run_id}.gif"
	if path.exists():
		raise FileExistsError(path)
	figure, axis = plt.subplots(figsize=(8, 6), dpi=100)
	if visible_ray_counts is None:
		visible_ray_counts = [len(scan.angles) for _, scan in frames]

	def update(frame_index: int):
		axis.clear()
		pose, full_scan = frames[frame_index]
		visible = visible_ray_counts[frame_index]
		partial_scan = LidarScan(
			full_scan.angles[:visible], full_scan.ranges[:visible], full_scan.endpoints[:visible]
		)
		path_so_far = trajectory[:frame_index + 1] if trajectory is not None else None
		draw_scan(axis, environment, pose, partial_scan, max_range, path_so_far)
		axis.set_title(f"{experiment_title} - frame {frame_index + 1}/{len(frames)}")
		return axis

	animation = FuncAnimation(figure, update, frames=len(frames), interval=150, repeat=False)
	animation.save(path, writer=PillowWriter(fps=6))
	# Keep the figure open long enough to play interactively; the GIF is the fallback.
	plt.show(block=False)
	plt.pause(max(2.0, len(frames) * 0.16))
	plt.close(figure)
	return path


def save_measurements(
	run_id: str,
	experiment_id: str,
	frames: list[tuple[float, Pose, LidarScan]],
	metadata: dict,
) -> tuple[Path, Path]:
	csv_path = DATA / f"{run_id}.csv"
	json_path = DATA / f"{run_id}.json"
	if csv_path.exists() or json_path.exists():
		raise FileExistsError(f"Refusing to overwrite artifacts for {run_id}")
	with csv_path.open("w", newline="", encoding="utf-8") as output:
		writer = csv.DictWriter(
			output,
			fieldnames=[
				"experiment_id", "run_id", "frame", "time_s", "robot_x_m", "robot_y_m",
				"robot_theta_rad", "ray_index", "ray_angle_rad", "range_m", "hit_x_m", "hit_y_m",
			],
		)
		writer.writeheader()
		for frame_index, (time_s, pose, scan) in enumerate(frames):
			for ray_index, (angle, distance, endpoint) in enumerate(
				zip(scan.angles, scan.ranges, scan.endpoints)
			):
				writer.writerow({
					"experiment_id": experiment_id,
					"run_id": run_id,
					"frame": frame_index,
					"time_s": f"{time_s:.6f}",
					"robot_x_m": f"{pose.x:.9f}",
					"robot_y_m": f"{pose.y:.9f}",
					"robot_theta_rad": f"{pose.theta:.9f}",
					"ray_index": ray_index,
					"ray_angle_rad": f"{angle:.9f}",
					"range_m": "" if distance is None else f"{distance:.9f}",
					"hit_x_m": "" if endpoint is None else f"{endpoint[0]:.9f}",
					"hit_y_m": "" if endpoint is None else f"{endpoint[1]:.9f}",
				})
		metadata_path_data = dict(metadata)
		metadata_path_data.update({"experiment_id": experiment_id, "run_id": run_id})
		json_path.write_text(json.dumps(metadata_path_data, indent=2), encoding="utf-8")
	return csv_path, json_path


def print_scan_metrics(scan: LidarScan, runtime_seconds: float) -> dict:
	metrics = scan_metrics(scan)
	print(f"Ray count: {metrics['ray_count']}")
	print(f"Valid hits: {metrics['valid_count']}")
	print(f"No-hit rays: {metrics['no_hit_count']}")
	print(f"Minimum valid distance: {format_metric(metrics['minimum_valid_distance_m'])} m")
	print(f"Maximum valid distance: {format_metric(metrics['maximum_valid_distance_m'])} m")
	print(f"Average valid distance: {format_metric(metrics['average_valid_distance_m'])} m")
	print(f"Measurement runtime (scan only): {runtime_seconds:.9f} s")
	return metrics


def format_metric(value: float | int | None) -> str:
	return "n/a" if value is None else f"{value:.6f}"