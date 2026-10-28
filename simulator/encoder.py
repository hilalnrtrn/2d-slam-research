"""Incremental-motion measurements for Stage 3 odometry experiments.

This is deliberately an abstract encoder-equivalent model, not a claim about
a particular wheel encoder.  It supplies the motion increments available to
odometry: travelled arc length ``delta_s_m`` and heading change
``delta_theta_rad``.
"""

from dataclasses import dataclass
import random


@dataclass(frozen=True)
class MotionMeasurement:
	"""One noisy incremental motion measurement in SI units."""

	delta_s_m: float
	delta_theta_rad: float
	translation_noise_m: float
	rotation_noise_rad: float


@dataclass(frozen=True)
class MotionNoiseConfig:
	"""Relative one-standard-deviation measurement noise configuration.

	For a true increment ``d``, the measurement-noise standard deviation is
	``abs(d) * relative_std``. Translation and rotation noises are independent.
	These are simulation parameters, not calibrated hardware specifications.
	"""

	translation_relative_std: float
	rotation_relative_std: float
	label: str


class IncrementalMotionSensor:
	"""Generate reproducible, independently noisy motion increments."""

	def __init__(self, noise: MotionNoiseConfig, seed: int) -> None:
		if noise.translation_relative_std < 0.0 or noise.rotation_relative_std < 0.0:
			raise ValueError("Relative noise standard deviations must be non-negative")
		self.noise = noise
		self.seed = seed
		self._random = random.Random(seed)

	def measure(self, true_delta_s_m: float, true_delta_theta_rad: float) -> MotionMeasurement:
		"""Return a motion measurement without observing or correcting a pose."""
		translation_sigma = abs(true_delta_s_m) * self.noise.translation_relative_std
		rotation_sigma = abs(true_delta_theta_rad) * self.noise.rotation_relative_std
		translation_noise = self._random.gauss(0.0, translation_sigma)
		rotation_noise = self._random.gauss(0.0, rotation_sigma)
		return MotionMeasurement(
			delta_s_m=true_delta_s_m + translation_noise,
			delta_theta_rad=true_delta_theta_rad + rotation_noise,
			translation_noise_m=translation_noise,
			rotation_noise_rad=rotation_noise,
		)
