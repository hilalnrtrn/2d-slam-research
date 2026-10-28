"""Private Stage 3 plotting, animation, and append-only artifact helpers."""

from datetime import datetime
import csv
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle

from simulator.environment import Environment
from simulator.lidar import Lidar, LidarScan
from simulator.robot import Pose

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "figures"
DATA = ROOT / "results" / "data"


def create_run_id(experiment_id: str) -> str:
	"""Create an append-only identifier shared by a run's artifacts."""
	while True:
		run_id = f"{experiment_id}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
		if not any(path.exists() for path in (*FIGURES.glob(f"{run_id}.*"), *DATA.glob(f"{run_id}.*"))):
			return run_id


def _draw_environment(axis, environment: Environment) -> None:
	for index, rectangle in enumerate(environment.rectangles):
		xmin, ymin, xmax, ymax = rectangle
		axis.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
			facecolor="#e7a66b", edgecolor="#704214", alpha=0.40,
			label="Obstacle" if index == 0 else None))
	for index, (start, end) in enumerate(environment.walls):
		axis.plot([start[0], end[0]], [start[1], end[1]], color="#333333", linewidth=2,
			label="Wall" if index == 0 else None)


def _draw_pose(axis, pose: Pose, color: str, label: str, marker: str = "o") -> None:
	axis.scatter(pose.x, pose.y, marker=marker, s=55, color=color, zorder=5, label=label)
	axis.quiver(pose.x, pose.y, math.cos(pose.theta), math.sin(pose.theta),
		angles="xy", scale_units="xy", scale=2.8, color=color, zorder=6)


def _draw_lidar(axis, pose: Pose, scan: LidarScan, max_range: float) -> None:
	for angle, distance, endpoint in zip(scan.angles, scan.ranges, scan.endpoints):
		end = endpoint if endpoint is not None else (
			pose.x + max_range * math.cos(angle), pose.y + max_range * math.sin(angle)
		)
		axis.plot([pose.x, end[0]], [pose.y, end[1]], color="#d4a500", linewidth=0.65, alpha=0.65)
		if endpoint is not None:
			axis.scatter(endpoint[0], endpoint[1], color="#c43d3d", s=9, zorder=4)


def save_summary_figure(run_id: str, title: str, samples: list, long_duration: bool = False) -> Path:
	"""Save trajectory plus position/orientation error plots for one run."""
	path = FIGURES / f"{run_id}.png"
	figure, axes = plt.subplots(1, 3, figsize=(16, 5), dpi=150)
	times = [sample.time_s for sample in samples]
	gt = [sample.ground_truth_pose for sample in samples]
	odom = [sample.odometry_pose for sample in samples]
	axes[0].plot([p.x for p in gt], [p.y for p in gt], color="#1261a0", linestyle="-", linewidth=2, label="Ground Truth")
	axes[0].plot([p.x for p in odom], [p.y for p in odom], "--", color="#e07a20", linewidth=2, label="Odometry")
	axes[0].scatter(gt[0].x, gt[0].y, color="#258f5a", s=45, label="Start")
	axes[0].set(title="Trajectory comparison", xlabel="X (m)", ylabel="Y (m)")
	axes[0].set_aspect("equal", adjustable="datalim")
	axes[0].grid(True, linestyle=":", alpha=0.6)
	axes[0].legend()
	axes[1].plot(times, [sample.position_error_m for sample in samples], color="#8b2f2f")
	axes[1].set(title="Position error", xlabel="Time (s)", ylabel="Error (m)")
	axes[1].grid(True, linestyle=":", alpha=0.6)
	axes[2].plot(times, [abs(sample.orientation_error_rad) for sample in samples], color="#5e3b97")
	axes[2].set(title="Absolute orientation error", xlabel="Time (s)", ylabel="Error (rad)")
	axes[2].grid(True, linestyle=":", alpha=0.6)
	figure.suptitle(title + (" — long-duration drift" if long_duration else ""))
	figure.tight_layout()
	figure.savefig(path, bbox_inches="tight")
	plt.close(figure)
	return path


def save_animation(run_id: str, title: str, environment: Environment, lidar: Lidar,
	samples: list, max_frames: int = 80, show: bool = False) -> Path:
	"""Save a GIF; optional interactive display uses the same live animation."""
	path = FIGURES / f"{run_id}.gif"
	frame_indices = list(range(len(samples)))
	if len(frame_indices) > max_frames:
		stride = math.ceil(len(frame_indices) / max_frames)
		frame_indices = frame_indices[::stride]
		if frame_indices[-1] != len(samples) - 1:
			frame_indices.append(len(samples) - 1)
	figure, axis = plt.subplots(figsize=(8, 6), dpi=100)
	all_x = [p.x for s in samples for p in (s.ground_truth_pose, s.odometry_pose)]
	all_y = [p.y for s in samples for p in (s.ground_truth_pose, s.odometry_pose)]
	pad = 1.3
	axis_limits = (min(all_x) - pad, max(all_x) + pad, min(all_y) - pad, max(all_y) + pad)

	def update(animation_index: int):
		axis.clear()
		sample = samples[frame_indices[animation_index]]
		_draw_environment(axis, environment)
		axis.plot([s.ground_truth_pose.x for s in samples[:sample.index + 1]],
			[s.ground_truth_pose.y for s in samples[:sample.index + 1]], color="#1261a0", linestyle="-", linewidth=2,
			label="Ground Truth")
		axis.plot([s.odometry_pose.x for s in samples[:sample.index + 1]],
			[s.odometry_pose.y for s in samples[:sample.index + 1]], "--", color="#e07a20", linewidth=2,
			label="Odometry")
		scan = lidar.scan(sample.ground_truth_pose, environment)
		_draw_lidar(axis, sample.ground_truth_pose, scan, lidar.max_range)
		_draw_pose(axis, sample.ground_truth_pose, "#1261a0", "Actual robot")
		_draw_pose(axis, sample.odometry_pose, "#e07a20", "Estimated pose", "x")
		axis.set(xlim=axis_limits[:2], ylim=axis_limits[2:], aspect="equal",
			xlabel="X (m)", ylabel="Y (m)")
		axis.grid(True, linestyle=":", alpha=0.5)
		axis.set_title(f"{title}\nt={sample.time_s:.1f} s | position error={sample.position_error_m:.4f} m | orientation error={abs(sample.orientation_error_rad):.4f} rad")
		axis.legend(loc="best")

	animation = FuncAnimation(figure, update, frames=len(frame_indices), interval=100, repeat=False)
	animation.save(path, writer=PillowWriter(fps=8))
	if show:
		plt.show()
	plt.close(figure)
	return path


def save_timeseries(run_id: str, experiment_id: str, samples: list, metadata: dict) -> tuple[Path, Path]:
	"""Write Excel-compatible numerical rows and run metadata without overwriting."""
	csv_path = DATA / f"{run_id}.csv"
	json_path = DATA / f"{run_id}.json"
	fields = ["experiment_id", "run_id", "step", "time_s", "ground_truth_x_m", "ground_truth_y_m",
		"ground_truth_theta_rad", "odometry_x_m", "odometry_y_m", "odometry_theta_rad",
		"true_delta_s_m", "true_delta_theta_rad", "measured_delta_s_m", "measured_delta_theta_rad",
		"translation_noise_m", "rotation_noise_rad", "position_error_m", "orientation_error_rad"]
	with csv_path.open("x", newline="", encoding="utf-8") as output:
		writer = csv.DictWriter(output, fieldnames=fields)
		writer.writeheader()
		for s in samples:
			writer.writerow({"experiment_id": experiment_id, "run_id": run_id, "step": s.index,
				"time_s": f"{s.time_s:.6f}", "ground_truth_x_m": f"{s.ground_truth_pose.x:.9f}",
				"ground_truth_y_m": f"{s.ground_truth_pose.y:.9f}", "ground_truth_theta_rad": f"{s.ground_truth_pose.theta:.9f}",
				"odometry_x_m": f"{s.odometry_pose.x:.9f}", "odometry_y_m": f"{s.odometry_pose.y:.9f}",
				"odometry_theta_rad": f"{s.odometry_pose.theta:.9f}", "true_delta_s_m": f"{s.true_delta_s_m:.9f}",
				"true_delta_theta_rad": f"{s.true_delta_theta_rad:.9f}", "measured_delta_s_m": f"{s.measured_delta_s_m:.9f}",
				"measured_delta_theta_rad": f"{s.measured_delta_theta_rad:.9f}",
				"translation_noise_m": f"{s.translation_noise_m:.9f}", "rotation_noise_rad": f"{s.rotation_noise_rad:.9f}",
				"position_error_m": f"{s.position_error_m:.9f}", "orientation_error_rad": f"{s.orientation_error_rad:.9f}"})
	with json_path.open("x", encoding="utf-8") as output:
		json.dump(metadata, output, indent=2)
	return csv_path, json_path
