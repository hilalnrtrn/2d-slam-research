# 2D SLAM Research

**A reproducible Python testbed for landmark SLAM, physical sensor models and localization failures.**

How do noise, wheel slip and sensor outages affect a robot's pose and map estimates? This project compares odometry, EKF-SLAM and corrected FastSLAM 1.0 using controlled sensor histories, then investigates encoder/IMU fusion and failure recovery.

![Moving simulated robot, diagnostic wall rays and known-ID landmark estimates](docs/assets/hero.gif)

*Recorded Stage 13 simulation: open_sparse / corridor_traversal / clean, seed 101. Scope: planar simulation and synthetic known-ID landmark SLAM; raw LiDAR is a separate geometry diagnostic.*

[Quick Start](#quick-start) · [Results](#selected-results) · [Architecture](#system-architecture) · [Documentation](docs/INDEX.md) · [Türkçe](README.tr.md)

## Overview

SLAM estimates a robot's trajectory and its map from uncertain motion and environmental measurements. Here, independent simulated ground truth makes drift and failure measurable. The value of the testbed lies in controlled comparisons, repeatable physical models and explanations of failures as well as accurate estimates.

## Demo

![Ground truth, odometry, EKF trajectory and landmark map with position and heading errors](docs/assets/ekf-slam.png)

*Recorded EKF baseline: solid ground truth and EKF paths, dashed odometry, true landmark stars and estimated map crosses. The opening animation also shows robot motion and sensor rays; the [corrected FastSLAM animation](docs/assets/fastslam.gif) adds pose particles and conditional landmark estimates. Rays are diagnostic, not estimator inputs. [Asset sources and hashes](docs/assets/manifest.csv).*

## What Is Implemented

| Component | Verified implementation |
| --- | --- |
| 2D simulator | Constant-twist motion, independent ground truth, finite-wall environments and trajectory catalogs. |
| LiDAR geometry | Ray casting, mounting transforms, multiple units, FOV, coverage and corrupted-return diagnostics. |
| Encoder and slip | Integer pulses, calibration, quantization and longitudinal wheel slip in [physical_encoder.py](simulator/physical_encoder.py). |
| Planar IMU | Gyro, accelerometer, bias and random walk in [physical_imu.py](simulator/physical_imu.py); imu.py is a placeholder. |
| Estimation | Odometry, joint-state EKF-SLAM and corrected FastSLAM **1.0**, with conditional landmark EKFs and ESS resampling. |
| Fusion and faults | Encoder/IMU/landmark fusion, approximate cascaded PF, dropout/outages, combined faults, NIS gating and recovery diagnostics. |

## System Architecture

```mermaid
flowchart LR
    C["Commands and physical robot"]
    G["Ground truth"]
    A["Track A: actual raw LiDAR rays"]
    Q["Range, coverage and fault diagnostics"]
    E["Encoder: integer counts"]
    I["IMU: gyro and acceleration"]
    L["Track B: synthetic known-ID landmarks"]
    F["EKF-SLAM / FastSLAM / fusion"]
    M["Pose, map and covariance"]
    V["Offline metrics and reports"]
    C --> G
    G --> A
    A --> Q
    G --> E
    G --> I
    G --> L
    E --> F
    I --> F
    L --> F
    F --> M
    M --> V
    G --> V
    Q --> V
```

Ground truth drives simulated measurement generation and offline evaluation. Estimators receive motion increments or sensor packets and known-ID range/bearing observations, with a controlled initial pose prior. **No raw-LiDAR feature extraction or unknown association is implemented.** [Module boundaries, coordinates and contracts](docs/ARCHITECTURE.md).

## Experimental Design

Matched methods share sensor histories; input hashes and manifests distinguish sensor realizations from estimator evaluations. Stochastic comparisons commonly use seeds 101–105; deterministic physical cells are not five independent realizations. Particle, noise, sensor, fault, environment and route sweeps are documented separately. Gate training seeds 201–205 are separate from evaluation seeds.

Metrics include position RMSE (m), wrapped-heading RMSE (rad), landmark map error (m), coverage, ESS and scoped algorithm wall time (s). Recovery criteria vary by stage. Five-seed means establish neither statistical significance nor universal superiority. [Experiments](docs/EXPERIMENTS.md) · [Metric definitions and counts](docs/RESULTS.md) · [Reproducibility](docs/REPRODUCIBILITY.md).

## Selected Results

These are existing accepted records, not experiments rerun for this presentation. Corrected Stage 5/6 results supersede historical exploratory FastSLAM outputs.

| Condition | Methods | Recorded value | Interpretation / source |
| --- | --- | --- | --- |
| O1 — Stage 3: 16 s matched route/seed; low/medium/high motion noise | Odometry | Position RMSE 0.006706 /0.033505 /0.100317 m | Single realization; the 80 s 2E run is a separate condition. [Data](results/data/stage_3_summary_20261024_185448_579879.csv) · [Figure](docs/assets/odometry-noise.png) |
| O2 — Stage 9:left_slip, curved; five observation/particle seeds | Odometry / EKF / FastSLAM | Mean position RMSE 6.686865 /0.445269 /6.408515 m | Compared within the same slipping physical input; effective replication matters. [Data](results/data/stage_9_master_20261024_213908_410193.csv) · [Figure](docs/assets/wheel-slip.png) |
| O4 — Stage 12:slip_landmark_outliers; five paired seeds | fixed_EKF / gated_EKF | Mean position RMSE 0.313297 /0.043380 m | Gating helps in this condition. [Data](results/data/stage_12_master_20261024_200250_700636.csv) · [Figure](docs/assets/gating-failures.png) |
| O5 — Stage 12:triple_failure; five paired seeds | fixed_EKF / gated_EKF | Mean position RMSE 0.395478 /5.262945 m | The same gating policy performs much worse in another condition. [Data](results/data/stage_12_master_20261024_200250_700636.csv) · [Figure](docs/assets/gating-failures.png) |

The slip comparison illustrates particle-support limitations; NIS rejection helps one fault condition but severely worsens another. Restoring a sensor does not guarantee recovery when valid observations disagree with a drifted prediction. [Recovery lockout evidence](docs/assets/recovery-lockout.png).

![Particle count versus position RMSE and recorded computation time](docs/assets/particle-tradeoff.png)

*Redrawn from accepted Stage 6 records: LOW motion noise, range noise 0.05 m, five seeds per particle count. Bars show sample SD. Timing excludes sensor generation, diagnostics, plots and I/O; it is not a real-time guarantee. [Source and redraw script](docs/ASSET_PROVENANCE.md).*

| Failure analysis / Arıza analizi | Worlds and routes / Ortamlar ve rotalar |
| --- | --- |
| ![Recorded fixed, gated and offline oracle EKF fault comparison](docs/assets/gating-failures.png) | ![Nine simulated worlds and certified feasible ground-truth paths](docs/assets/environments.png) |

*Recorded fault comparison and environment diversity; original sources are in the figure index.*

## Quick Start

From the repository root, with Python 3.13:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-reference.txt
.\.venv\Scripts\python.exe -B demo.py
```

Linux/macOS equivalent (not locally tested):

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints-reference.txt
.venv/bin/python -B demo.py
```

The headless default saves `demo_output/trajectory.png` and `demo_output/demo.json`. Seed 101, 50 particles, 116 steps at 0.1 s; no experiment suite starts. Add `--show` for a desktop window or `--output PATH` to choose the output directory. This demonstration is separate from accepted scientific records. [Setup, checks and troubleshooting](docs/GETTING_STARTED.md).

## Repository Structure

| Path | Purpose |
| --- | --- |
| [simulator/](simulator/) | Motion, physical sensors, worlds and trajectories. |
| [algorithms/](algorithms/) | Odometry, EKF, FastSLAM and fusion. |
| [experiments/](experiments/) | Runners, analytical validation, reporting and audits. |
| [results/](results/) | Curated accepted summaries; full local histories retained outside publication selection. |
| [documentation/](documentation/) | Preserved historical research logs and roadmap audits. |
| [docs/](docs/INDEX.md) | Reader guides, evidence links and selected visuals. |
| [demo.py](demo.py) | Small deterministic headless/desktop entry point. |

## Engineering Highlights

- **Kinematics and sensor modeling:** [constant-twist motion](simulator/robot.py), [encoder/slip](simulator/physical_encoder.py) and [planar IMU](simulator/physical_imu.py).
- **Probabilistic estimation:** [joint EKF](algorithms/baseline.py), [log-space Gaussian particle weights](algorithms/fastslam.py), [sensor fusion](algorithms/sensor_fusion.py).
- **Modular Python:** separated generation, estimation, reporting and [measurement contracts](docs/SENSORS.md).
- **Reproducible experiments:** [matched-input generator](experiments/stage_6_engine.py), manifests, seeds and input hashes.
- **Numerical verification:** [Gaussian/Jacobian/resampling checks](experiments/stage_6_validation.py) and [causal fault/recovery checks](experiments/stage_12_validation.py).
- **Failure analysis:** [observations and research questions](docs/RESEARCH_FINDINGS.md), with failures retained in summary tables.

## Scope and Limitations

Known landmark identities are supplied. Revisiting a route is not loop-closure detection. Physical encoder/IMU simulation is not hardware validation. Cascaded PF fusion neglects temporal increment and front-end/map correlations; it is not exact joint inertial FastSLAM. Offline oracle fault exclusion is not automatic diagnosis. NIS gating guarantees neither robustness nor recovery. Memory, NEES and real-robot performance were not measured. [Full limitations](docs/LIMITATIONS.md).

## Next Research Directions

Safe measurement re-admission after outages, particle proposal support under systematic slip, and held-out environment evaluation follow from observed failures. Raw-scan feature extraction, unknown association and actual loop detection require new implementation and validation. These are future work. [Evidence-based candidates](documentation/RESEARCH_CANDIDATES.md) · [Roadmap gaps](documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md).

## Team and References

Authorship, affiliation and advisor details have not been verified in the supplied records; no identities are inferred from local account names. No license was supplied or selected. [Contribution guidance](CONTRIBUTING.md).

Algorithm background: *Probabilistic Robotics* (Thrun, Burgard and Fox, 2005); *FastSLAM: A Factored Solution to the Simultaneous Localization and Mapping Problem* (Montemerlo et al., 2002). These are background references, not claims of full implementation equivalence. [Implementation details](docs/ALGORITHMS.md).
