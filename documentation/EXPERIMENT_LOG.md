# Experiment Log

Record each run with its date, commit, configuration, command, and result.

| Date | Experiment | Commit | Configuration | Command | Result / notes |
| --- | --- | --- | --- | --- | --- |
| 2026-10-24 | Project scaffold | Not recorded | Default settings | Not recorded | Initial project scaffold created. |
| 2026-10-24 | Experiment 0.1 - Straight-line robot motion | Not recorded | Initial pose (0, 0, 0); speed 1.0 m/s; duration 2.0 s; time step 0.1 s; tolerance 1e-9 | `python -m experiments.exp_00_simulator_validation` | PASS; expected and calculated final poses (2, 0, 0); position error 0.000000000000 m; heading error 0.000000000000 rad. |
| 2026-10-24 | Experiment 0.2 - Turning | Not recorded | Initial pose (0, 0, 0); linear speed 1.0 m/s; duration 2.0 s; time step 0.1 s; angular speeds +pi/4 and -pi/4 rad/s; tolerance 1e-9 | `& 'C:/Users/Hilal Nur TURAN/AppData/Local/Programs/Python/Python313/python.exe' -B -m experiments.exp_00_simulator_validation --experiment 0.2` | PASS for left and right tests; both expected and calculated poses matched; both position and heading errors were 0.000000000000. |
| 2026-10-24 | Experiment 0.3 - Square trajectory | Not recorded | Initial pose (0, 0, 0); speed 1.0 m/s; side length 1.0 m; time step 0.1 s; turn rate pi/2 rad/s for 1.0 s at each corner; tolerance 1e-9 | `& 'C:/Users/Hilal Nur TURAN/AppData/Local/Programs/Python/Python313/python.exe' -B -m experiments.exp_00_simulator_validation --experiment 0.3` | PASS; returned to start; expected and calculated final poses matched; position and wrapped heading errors were 0.000000000000. |

## Experiment 0.1 Details

- **Initial pose:** (0, 0, 0)
- **Forward speed:** 1.0 m/s
- **Duration:** 2.0 s
- **Time step:** 0.1 s
- **Expected final pose:** (2, 0, 0)
- **Calculated final pose:** (2, 0, 0)
- **Position error:** 0.000000000000 m
- **Heading error:** 0.000000000000 rad
- **Result:** PASS
- **Tolerance:** 1e-9
- **Trajectory visualization:** Uses the poses recorded at each simulation step. The plot is displayed and no figure filename is recorded because no figure file was saved.

### Observations

- No motion-model error was observed for this deterministic straight-line test.

### Limitations

- This test validates deterministic straight-line motion only. It does not validate turning, sensors, odometry, mapping, or SLAM.
- No live animation, sensor measurements, or saved figure/data artifact was produced.

## Experiment 0.2 - Turning

### Parameters and results

- **Initial pose:** (0, 0, 0)
- **Linear speed:** 1.0 m/s
- **Duration:** 2.0 s per test
- **Time step:** 0.1 s
- **Left-turn angular speed:** +pi/4 rad/s; positive means counter-clockwise.
- **Right-turn angular speed:** -pi/4 rad/s.
- **Tolerance:** 1e-9 for position and wrapped heading errors.
- **Command:** `& 'C:/Users/Hilal Nur TURAN/AppData/Local/Programs/Python/Python313/python.exe' -B -m experiments.exp_00_simulator_validation --experiment 0.2`

| Direction | Expected final pose (x, y, theta) | Calculated final pose (x, y, theta) | Position error | Heading error | Result |
| --- | --- | --- | --- | --- | --- |
| Left | (1.273240, 1.273240, 1.570796) | (1.273240, 1.273240, 1.570796) | 0.000000000000 m | 0.000000000000 rad | PASS |
| Right | (1.273240, -1.273240, -1.570796) | (1.273240, -1.273240, -1.570796) | 0.000000000000 m | 0.000000000000 rad | PASS |

### Observations

- The deterministic constant-speed motion model matched the independently calculated circular-arc endpoints in both turn directions.
- Each displayed trajectory is built from poses recorded during simulation.

### Limitations

- This test covers ideal constant linear and angular speeds only. It does not test actuator dynamics, wheel slip, sensors, odometry, mapping, or SLAM.
- The trajectory plot is displayed; no figure file or live animation was generated.

## Experiment 0.3 - Square Trajectory

### Parameters and results

- **Initial pose:** (0, 0, 0)
- **Forward speed:** 1.0 m/s
- **Side length:** 1.0 m, four sides.
- **Time step:** 0.1 s.
- **Turn per corner:** 90 degrees counter-clockwise, implemented as a deterministic in-place turn.
- **Angular speed and turn duration:** pi/2 rad/s for 1.0 s per corner.
- **Expected final pose:** (0, 0, 0), returning to the initial pose.
- **Calculated final pose:** (0.000000, 0.000000, 0.000000) as printed to six decimal places.
- **Position closure error:** 0.000000000000 m.
- **Absolute wrapped heading difference:** 0.000000000000 rad.
- **Tolerance:** 1e-9 for both errors.
- **Result:** PASS.
- **Command:** `& 'C:/Users/Hilal Nur TURAN/AppData/Local/Programs/Python/Python313/python.exe' -B -m experiments.exp_00_simulator_validation --experiment 0.3`
- **Trajectory visualization:** Uses each recorded simulated pose; no figure file or live animation was generated.

### Observations

- Four straight segments and four deterministic 90-degree turns returned the simulated pose to the start within the stated tolerances.

### Limitations

- This is an ideal kinematic test, not evidence about real wheel-slip, actuator, sensor, odometry, mapping, or SLAM behavior.
- The displayed plot is not saved as a data or figure artifact.

## End-of-Experiment Checklist

- [ ] Record actual experiment parameters and results.
- [ ] Record observations and limitations separately.
- [ ] Update the problem tree only when evidence warrants it.
- [ ] Add research candidates only when supported by observations.
- [ ] Record generated figure/data filenames only if those files actually exist.
- [ ] Identify the next experiment and its exit criteria.

## Next Experiment

- Experiments 0.1, 0.2, and 0.3 are recorded above as completed.
- The next experiment after 0.3 is not specified in the current roadmap notes; define its scope and exit criteria before implementation.

## Experiment 1.1 - Single Wall

- **Run ID:** `exp_11_single_wall_20261024_151649_893657`
- **Purpose and geometry:** Check the forward center ray against the vertical wall segment from (3, -4) to (3, 4) m.
- **Robot pose/trajectory:** Initial and only pose (0, 0, 0); stationary.
- **LiDAR:** 90-degree FOV, 9 rays, 11.25-degree (0.196350 rad) spacing, 6.0 m maximum range.
- **Method:** Deterministic ray/finite-segment intersection; runtime is measured around one `scan()` call only, excluding plotting and file output.
- **Command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_11_single_wall`
- **Expected result:** Center ray intersects the wall at 3.0 m; all 9 rays hit the long wall segment.
- **Actual result:** PASS. 9 rays, 9 valid hits, 0 no-hit; minimum 3.000000 m, maximum 4.242641 m, average 3.479258 m; center ray 3.000000 m; measured scan runtime 0.000042200 s.
- **PASS rationale:** The center ray exactly matched the analytic 3.0 m distance and all rays hit the wall, as expected from the chosen segment extent.
- **Observation:** Oblique rays travel farther to the same vertical wall.
- **Limitations/untested assumptions:** Ideal geometry only; no noise, sensor calibration, robot motion, or occlusion beyond the single wall is tested.
- **Artifacts:** `results/figures/exp_11_single_wall_20261024_151649_893657.png`; `results/data/exp_11_single_wall_20261024_151649_893657.csv`; `results/data/exp_11_single_wall_20261024_151649_893657.json`.
- **Next question:** How do two intersecting finite wall segments divide the valid-hit and no-hit rays?

## Experiment 1.2 - Corner

- **Run ID:** `exp_12_corner_20261024_151713_748359`
- **Purpose and geometry:** Inspect a corner formed by vertical segment (3, -3) to (3, 3) m and horizontal segment (0, 2) to (3, 2) m.
- **Robot pose/trajectory:** Initial and only pose (0, 0, 0); stationary.
- **LiDAR:** 180-degree FOV, 19 rays, 10-degree (0.174533 rad) spacing, 6.0 m maximum range.
- **Method:** Deterministic nearest ray/segment intersection; runtime covers one `scan()` call only, excluding plotting and file output. Every hit is checked against both finite wall segments.
- **Command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_12_corner`
- **Expected result:** Each valid endpoint lies on at least one wall segment; rays missing both finite segments are reported as no-hit.
- **Actual result:** PASS. 19 rays, 14 valid hits, 5 no-hit; minimum 2.000000 m, maximum 3.916222 m, average 2.893780 m; maximum hit-to-wall distance 0.000000000000 m; measured scan runtime 0.000057600 s.
- **PASS rationale:** All returned points had zero distance to a finite wall segment within the measured precision, and no-hit rays were retained.
- **Observation:** Both perpendicular surfaces receive hits; finite segment endpoints create no-hit directions.
- **Limitations/untested assumptions:** This validates only the selected ideal corner geometry; it does not test noise, materials, real sensor effects, localization, or mapping.
- **Artifacts:** `results/figures/exp_12_corner_20261024_151713_748359.png`; `results/data/exp_12_corner_20261024_151713_748359.csv`; `results/data/exp_12_corner_20261024_151713_748359.json`.
- **Next question:** How do side-wall ranges change as the robot advances through a parallel-wall corridor?

## Experiment 1.3 - Corridor

- **Run ID:** `exp_13_corridor_20261024_151742_430667`
- **Purpose and geometry:** Observe LiDAR measurements between parallel walls at y=-1 m and y=+1 m, spanning x=-2 m to x=14 m.
- **Robot pose/trajectory:** Starts at (0, 0, 0), advances straight at 0.5 m/s for 20 steps of 0.2 s; 21 poses including the initial pose, ending at (2.0, 0.0, 0.0).
- **LiDAR:** 180-degree FOV, 19 rays, 10-degree (0.174533 rad) spacing, 6.0 m maximum range.
- **Method:** A scan is computed at each recorded robot pose. The reported cumulative scan runtime sums only `scan()` calls, excluding animation rendering and artifact writing.
- **Command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_13_corridor`
- **Expected result:** The two side-looking rays remain 1.0 m from their respective parallel walls throughout the straight trajectory.
- **Actual result:** PASS. 21 poses recorded. Final scan: 19 rays, 18 valid hits, 1 no-hit; minimum 1.000000 m, maximum 5.758770 m, average 1.975335 m; first and last rays each measured 1.000000 m; summed scan runtime 0.003315900 s.
- **PASS rationale:** Both analytic side-wall distances were 1.0 m, and measured values were 1.000000 m at each sampled pose.
- **Observation:** The side distances remain constant while the forward-facing return distances vary with corridor position.
- **Limitations/untested assumptions:** Straight, ideal, constant-speed motion only; does not validate turning, sensor noise, odometry, mapping, or SLAM. Rendering time is not part of the runtime metric.
- **Artifacts:** `results/figures/exp_13_corridor_20261024_151742_430667.png`; `results/figures/exp_13_corridor_20261024_151742_430667.gif`; `results/data/exp_13_corridor_20261024_151742_430667.csv` (399 ray rows); `results/data/exp_13_corridor_20261024_151742_430667.json`.
- **Next question:** How do multiple obstacles change nearest-return selection across a full 360-degree scan?

## Experiment 1.4 - Multiple Obstacles / Complex Environment

- **Run ID:** `exp_14_complex_environment_20261024_151758_782262`
- **Purpose and geometry:** Inspect the nearest returns in a 10 m by 8 m bounded environment with rectangular obstacles (3,1)-(4,4), (6,5)-(8,6), and (6,1)-(7,2.5) m.
- **Robot pose/trajectory:** Stationary at initial pose (1, 1, 0.436332 rad); trajectory contains that one pose.
- **LiDAR:** 360-degree FOV, 120 rays, 3.025-degree (0.052800 rad) spacing, 8.0 m maximum range.
- **Method:** Deterministic nearest intersection across all boundary and obstacle segments. Runtime measures one `scan()` call only and excludes figure/GIF rendering and file output. Hit endpoints are checked against all finite wall segments.
- **Command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_14_complex_environment`
- **Expected result:** Every returned endpoint lies on a boundary or obstacle segment; rays without an in-range intersection are no-hit.
- **Actual result:** PASS. 120 rays, 115 valid hits, 5 no-hit; minimum 1.000097 m, maximum 7.869262 m, average 2.311491 m; maximum hit-to-wall distance 0.000000000000 m; scan runtime 0.000698800 s.
- **PASS rationale:** Every valid endpoint corresponded to a finite boundary/obstacle segment within the measured precision, and out-of-range/no-hit rays were represented separately.
- **Observation:** The scan returns the nearest visible segment along each ray; the boundary and obstacle layout creates both hits and no-hits within the selected range/FOV.
- **Limitations/untested assumptions:** Static ideal geometry only; no moving robot, noise, physical sensor effects, mapping, localization, or SLAM is tested. GIF frames visualize a ray sweep from the same stationary pose, not robot motion.
- **Artifacts:** `results/figures/exp_14_complex_environment_20261024_151758_782262.png`; `results/figures/exp_14_complex_environment_20261024_151758_782262.gif`; `results/data/exp_14_complex_environment_20261024_151758_782262.csv` (120 ray rows); `results/data/exp_14_complex_environment_20261024_151758_782262.json`.
- **Next question:** Which sensing and mapping questions should be studied next? No new research candidate is justified by these basic geometry checks alone.

## Experiment 1.1 - Single Wall (Final Verified Run)

- **Run ID:** `exp_11_single_wall_20261024_152806_759377`
- **Purpose/environment:** Validate the center ray against vertical wall segment (3, -4) to (3, 4) m.
- **Robot initial pose and trajectory:** (0, 0, 0); stationary, one scan pose.
- **LiDAR parameters:** 90-degree FOV; 9 rays; 11.25-degree (0.196350 rad) angular spacing; maximum range 6.0 m.
- **Method:** Deterministic nearest finite-segment ray cast. Runtime uses `perf_counter` around only one `scan()` call, excluding rendering and saving.
- **Exact command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_11_single_wall`
- **Expected:** Center ray is 3.0 m; all rays hit the long segment.
- **Actual:** 9 rays; 9 hits; 0 no-hit; minimum 3.000000 m; maximum 4.242641 m; average 3.479258 m; center ray 3.000000 m; scan runtime 0.000037200 s.
- **Result/rationale:** PASS; center range equals analytic distance 3.0 m and all rays hit the selected segment.
- **Observation:** Oblique rays travel farther to the same wall.
- **Limitations/untested:** Static ideal geometry only; no noise, calibration, moving robot, or physical sensor effects.
- **Verified artifacts:** `results/figures/exp_11_single_wall_20261024_152806_759377.png`; `results/data/exp_11_single_wall_20261024_152806_759377.csv` (9 ray rows); `results/data/exp_11_single_wall_20261024_152806_759377.json`.
- **Next question:** How do two finite perpendicular wall segments divide hit and no-hit rays?

## Experiment 1.2 - Corner (Final Verified Run)

- **Run ID:** `exp_12_corner_20261024_153030_685353`
- **Purpose/environment:** Check returns against vertical wall (3, -3) to (3, 3) m and horizontal wall (0, 2) to (3, 2) m.
- **Robot initial pose and trajectory:** (0, 0, 0); stationary, one scan pose.
- **LiDAR parameters:** 180-degree FOV; 19 rays; 10-degree (0.174533 rad) spacing; maximum range 6.0 m.
- **Method:** Deterministic nearest ray/segment intersection; returned points checked against both finite segments. Scan-only runtime excludes plotting and saving.
- **Exact command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_12_corner`
- **Expected:** Hits lie on a wall segment; directions missing both finite walls produce no-hit.
- **Actual:** 19 rays; 14 hits; 5 no-hit; minimum 2.000000 m; maximum 3.916222 m; average 2.893780 m; maximum hit-to-wall distance 0.000000000000 m; scan runtime 0.000053700 s.
- **Result/rationale:** PASS; all hit endpoints correspond to a wall segment within 1e-9 m.
- **Observation:** Both perpendicular walls are detected, while finite endpoints leave some directions without a hit.
- **Limitations/untested:** No noise, physical sensor effects, localization, or mapping.
- **Verified artifacts:** `results/figures/exp_12_corner_20261024_153030_685353.png`; `results/data/exp_12_corner_20261024_153030_685353.csv` (19 ray rows); `results/data/exp_12_corner_20261024_153030_685353.json`.
- **Next question:** How do side ranges behave as the robot advances in a corridor?

## Experiment 1.3 - Corridor (Final Verified Run)

- **Run ID:** `exp_13_corridor_20261024_152700_092417`
- **Purpose/environment:** Observe parallel walls at y=-1 m and y=+1 m, extending from x=-2 m to x=14 m.
- **Robot initial pose and trajectory:** Starts at (0, 0, 0); moves straight at 0.5 m/s, 0.2 s per step, 20 steps; 21 poses including start; final pose (2.0, 0.0, 0.0).
- **LiDAR parameters:** 180-degree FOV; 19 rays; 10-degree (0.174533 rad) spacing; maximum range 6.0 m.
- **Method:** Scan at each recorded pose. Runtime is the sum of `scan()` call durations only; animation and file rendering are excluded.
- **Exact command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_13_corridor`
- **Expected:** Two side-looking rays remain 1.0 m from the parallel walls.
- **Actual:** 21 poses; final scan has 19 rays, 18 hits, 1 no-hit; minimum 1.000000 m; maximum 5.758770 m; average 1.975335 m; side rays each 1.000000 m; summed scan runtime 0.002856200 s.
- **Result/rationale:** PASS; both side ranges were 1.0 m for all sampled poses.
- **Observation:** Side ranges stay constant while forward-return ranges vary with position. The animation and trajectory use recorded poses.
- **Limitations/untested:** Straight ideal motion only; no turning, noise, wheel slip, odometry, mapping, or SLAM.
- **Verified artifacts:** `results/figures/exp_13_corridor_20261024_152700_092417.png`; `results/figures/exp_13_corridor_20261024_152700_092417.gif`; `results/data/exp_13_corridor_20261024_152700_092417.csv` (399 ray rows); `results/data/exp_13_corridor_20261024_152700_092417.json`.
- **Next question:** How does nearest-return selection behave among multiple obstacles over a full scan?

## Experiment 1.4 - Multiple Obstacles / Complex Environment (Final Verified Run)

- **Run ID:** `exp_14_complex_environment_20261024_153052_120884`
- **Purpose/environment:** Scan a 10 m by 8 m boundary containing rectangles (3,1)-(4,4), (6,5)-(8,6), and (6,1)-(7,2.5) m.
- **Robot initial pose and trajectory:** (1, 1, 0.436332 rad); stationary, one scan pose. GIF shows a ray sweep from this pose, not robot motion.
- **LiDAR parameters:** 360-degree FOV; 120 rays; 3.025-degree (0.052800 rad) spacing; maximum range 8.0 m.
- **Method:** Deterministic nearest intersection across boundary and obstacle segments. Runtime measures only the scan call; rendering and saving are excluded. Endpoints are checked against all wall segments.
- **Exact command:** `& 'c:/Projects/2d-slam-research/.venv/Scripts/python.exe' -B -m experiments.exp_14_complex_environment`
- **Expected:** Each valid return belongs to the nearest boundary/obstacle segment; no in-range intersection is represented as no-hit.
- **Actual:** 120 rays; 115 hits; 5 no-hit; minimum 1.000097 m; maximum 7.869262 m; average 2.311491 m; maximum hit-to-wall distance 0.000000000000 m; scan runtime 0.000699200 s.
- **Result/rationale:** PASS; every valid endpoint matched a finite wall segment within 1e-9 m.
- **Observation:** Nearest intersections are selected in the bounded multi-obstacle layout.
- **Limitations/untested:** Static ideal geometry only; no noise, physical sensor effects, moving robot, localization, mapping, or SLAM.
- **Verified artifacts:** `results/figures/exp_14_complex_environment_20261024_153052_120884.png`; `results/figures/exp_14_complex_environment_20261024_153052_120884.gif`; `results/data/exp_14_complex_environment_20261024_153052_120884.csv` (120 ray rows); `results/data/exp_14_complex_environment_20261024_153052_120884.json`.
- **Next question:** Define the next roadmap step after reviewing these sensor-only observations; do not infer a new research candidate from basic geometry validation alone.

## Stage 3 — Ground Truth vs Odometry (2026-10-24)

**Shared model.** Ground Truth is the actual pose returned by the ideal `Robot.move()` constant-twist model. Odometry starts at the same initial pose but integrates only independent incremental motion measurements (`delta_s_m`, `delta_theta_rad`); Ground Truth is never used as a correction. Measurement noise is independent zero-mean Gaussian noise with standard deviations `abs(delta_s)*translation_relative_std` and `abs(delta_theta)*rotation_relative_std`. Parameters are simulation assumptions, not calibrated physical encoder specifications. Position error is Euclidean pose-position difference; orientation error is wrapped to [-pi, pi).

### Experiment 2A — Perfect Motion / Perfect Odometry

- **Run ID:** `exp_2a_perfect_odometry_20261024_185201_533235`; **command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --experiment 2A`.
- **Setup:** 16.0 s, 160 integration steps, initial pose (2,2,0), one route containing straight segments and opposing constant-curvature turns; translation/rotation relative noise 0/0; seed 314159.
- **Expected / PASS criterion:** Independent integration agrees with Ground Truth within 1e-10 m and rad; all required artifacts exist.
- **Actual:** PASS. Position RMSE 0.000000 m, orientation RMSE 0.000000 rad, maximum/final position error 0.000000 m, final orientation error 0.000000 rad.
- **Artifacts:** `results/figures/exp_2a_perfect_odometry_20261024_185201_533235.png`, `.gif`; `results/data/exp_2a_perfect_odometry_20261024_185201_533235.csv`, `.json`.

### Experiment 2B — Low Motion Noise

- **Run ID:** `exp_2b_low_motion_noise_20261024_185237_032063`; same route, duration, and seed as 2A; relative translation/rotation noise 0.01/0.01.
- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --experiment 2B`.
- **Actual:** PASS (finite measurements/metrics and artifacts). Position RMSE 0.006706 m; maximum/mean/final position error 0.011456/0.005694/0.009781 m; orientation RMSE 0.001524 rad; maximum/final absolute orientation error 0.004136/0.003636 rad.
- **Observation:** The first measurable divergence is consistent with noisy incremental measurements; it is not a real-hardware calibration result.
- **Artifacts:** `results/figures/exp_2b_low_motion_noise_20261024_185237_032063.png`, `.gif`; `results/data/exp_2b_low_motion_noise_20261024_185237_032063.csv`, `.json`.

### Experiment 2C — Medium Motion Noise

- **Run ID:** `exp_2c_medium_motion_noise_20261024_185307_422771`; same route, duration, and seed; relative translation/rotation noise 0.05/0.05.
- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --experiment 2C`.
- **Actual:** PASS. Position RMSE 0.033505 m; maximum/mean/final position error 0.057249/0.028446/0.048797 m; orientation RMSE 0.007619 rad; maximum/final absolute orientation error 0.020678/0.018179 rad.
- **Observation:** This realization has larger errors than 2B. A single stochastic trajectory need not be monotonically ordered in every metric.
- **Artifacts:** `results/figures/exp_2c_medium_motion_noise_20261024_185307_422771.png`, `.gif`; `results/data/exp_2c_medium_motion_noise_20261024_185307_422771.csv`, `.json`.

### Experiment 2D — High Motion Noise

- **Run ID:** `exp_2d_high_motion_noise_20261024_185334_465138`; same route, duration, and seed; relative translation/rotation noise 0.15/0.15.
- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --experiment 2D`.
- **Actual:** PASS. Position RMSE 0.100317 m; maximum/mean/final position error 0.171511/0.085155/0.145597 m; orientation RMSE 0.022856 rad; maximum/final absolute orientation error 0.062034/0.054538 rad.
- **Observation:** The observed trajectory divergence is larger than 2B/2C under the selected common seed and route.
- **Artifacts:** `results/figures/exp_2d_high_motion_noise_20261024_185334_465138.png`, `.gif`; `results/data/exp_2d_high_motion_noise_20261024_185334_465138.csv`, `.json`.

### Experiment 2E — Long-Duration Motion and Accumulated Drift

- **Run ID:** `exp_2e_long_duration_drift_20261024_185351_843743`; five repetitions of the route, 80.0 s, 800 steps, total Ground Truth travelled distance 86.0 m; medium relative noise 0.05/0.05; seed 271828.
- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --experiment 2E`.
- **Actual:** PASS. Position RMSE 0.743489 m; maximum/mean/final position error 1.499772/0.585867/1.499653 m; orientation RMSE 0.054897 rad; maximum/final absolute orientation error 0.085274/0.059540 rad.
- **Observation:** In this actual realization, position drift grows overall across repeated navigation; orientation error fluctuates and sometimes partially cancels. Instantaneous error, final drift, and uncertainty are distinct quantities.
- **Artifacts:** `results/figures/exp_2e_long_duration_drift_20261024_185351_843743.png`, `.gif`; `results/data/exp_2e_long_duration_drift_20261024_185351_843743.csv`, `.json`.

### Cross-experiment summary

- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.exp_02_odometry --summary-json ...` (the five run JSON paths above).
- **Artifacts:** `results/figures/stage_3_summary_20261024_185448_579879.png`; `results/data/stage_3_summary_20261024_185448_579879.csv`.
- **Limitations / next question:** The model is incremental-motion simulation only: no wheel geometry/quantization, slip, IMU, collision dynamics, mapping, localization correction, or SLAM. Next, decide whether controlled encoder quantization or systematic calibration bias should be isolated before any sensor-fusion stage.

### Stage 3 correction note

- The 2E paragraph above mistakenly stated 86.0 m as total Ground Truth distance. The permanent JSON/CSV calculation is authoritative: five 7.7 m routes give **38.5 m** (floating-point stored value 38.50000000000029 m). All other listed 2E duration, step count, and error metrics are unchanged.

## Stage 4 — Known-data-association EKF-SLAM baseline

- **Model:** joint-state EKF-SLAM with synthetic landmark range/bearing observations and ideal landmark IDs. These observations are not raw LiDAR returns; LiDAR remains a separate animation layer. Ground Truth generated observations only; it never corrected EKF state.
- **Command:** `$env:MPLBACKEND='Agg'; & .\.venv\Scripts\python.exe -B -m experiments.stage_4_validation`; validation PASS (prediction, landmark/state/covariance expansion, correction, bearing wrapping, symmetry, finite values).
- **3.1A** `exp_3_1a_20261024_190428_024970`: PASS; ideal motion/near-zero observation noise. EKF position RMSE `7.47e-08 m`, landmark RMSE `3.34e-06 m`, 6 landmarks, 428 updates. Artifacts use this run ID under `results/figures` and `results/data`.
- **3.1B** `exp_3_1b_20261024_190526_741172`: PASS; noisy matched odometry/EKF. Odometry/EKF position RMSE `0.113522/0.040250 m`; final position error `0.195459/0.021554 m`; map RMSE `0.042632 m`.
- **3.1C** `exp_3_1c_20261024_190509_759480`: PASS; higher motion-noise sensitivity condition. Odometry/EKF RMSE `0.037201/0.031625 m`; map RMSE `0.034624 m`. One seed is not a monotonicity proof.
- **3.1D** `exp_3_1d_20261024_190533_467592`: PASS; high observation noise. Odometry/EKF RMSE `0.052336/0.017623 m`; map RMSE rose to `0.375344 m`.
- **3.1E** `exp_3_1e_20261024_190555_298824`: PASS; reduced FOV/range. Only 1 landmark/36 updates; odometry/EKF RMSE `0.093279/0.056339 m`.
- **3.1F** `exp_3_1f_20261024_190736_231983`: PASS; 580-step long route. Odometry/EKF RMSE `0.567089/0.059612 m`; final error `1.015226/0.124716 m`; map RMSE `0.047704 m`; 1277 updates.
- **3.1G** `exp_3_1g_multiseed_20261024_190742_661491`: seeds 101–105; mean±std odometry RMSE `0.039996±0.015957 m`, EKF RMSE `0.025378±0.006130 m`. CSV/JSON recorded. This is limited reproducibility evidence, not universal robustness.
- **Limitations:** ideal IDs, synthetic observations, no feature extraction, real calibration, data association ambiguity, loop closure, or FastSLAM.


## Stage 5 FastSLAM completion — 20261024_194816_297919

Actual result report: `results\data\stage_5_report_20261024_194816_297919.json`. Master CSV: `results\data\stage_5_master_20261024_194816_297919.csv`. Recovered Stage 4 3.1A–G: `results\data\stage_4_master_recovered_20261024_194816_297919.csv`. Command: `.venv/Scripts/python.exe -B -m experiments.stage_5_completion`.

C/D/F deterministic diagnostic replays exactly matched the historical trajectory CSVs. Saved real particle poses/weights/maps, pre/post ESS, entropy, weighted spatial covariance and PSD checks. Functional runs with 10, 50 and 100 particles passed every-step invariants. Historical scientific files and protected source hashes remained unchanged. B/G moving robot GIFs and scientific PNGs were generated from saved results.

4.0E matched seed 5: threshold 0: RMSE 0.016614 m, 0 resamples, mean pre-ESS 14.776; threshold 0.2: RMSE 0.016975 m, 3 resamples, mean pre-ESS 33.054; threshold 0.8: RMSE 0.017734 m, 13 resamples, mean pre-ESS 45.078.

4.0H preserved seeds 101–105 (no reruns): odometry_rmse_m: 0.045493 ± 0.012722 m (sample SD, n=5); ekf_rmse_m: 0.025097 ± 0.009818 m (sample SD, n=5); fastslam_rmse_m: 0.028816 ± 0.013017 m (sample SD, n=5).

4.0F best-particle map RMSE 0.070915 m; conditional landmark details: `results\data\stage_5_landmarks_20261024_194816_297919.csv`.

Interpretation: ESS policy affects resampling frequency and the realized estimate under matched external inputs. These single-seed comparisons do not establish a universally optimal threshold. Research question: test correctly normalized likelihoods and propagated initialization covariance under repeated noise/visibility conditions before real-sensor claims.

Limitations and audit findings:
- Synthetic range/bearing observations and ideal landmark IDs; no raw-LiDAR feature extraction or ambiguous association.
- Historical FastSLAM likelihood omits Gaussian determinant normalization and initializes landmark covariance isotropically instead of propagating range/bearing Jacobians; conditional ellipses are diagnostic, not calibrated coverage claims.
- Historical motion prior std 0.02 differs from injected relative odometry noise 0.08. Historical odometry uses Euler translation while GT/FastSLAM use arc integration.
- Historical 116-step route turns positively only during steps 30–57; G repeats this route three times and is not a closed-loop test.
- Particle snapshots/maps are after measurement update before resampling; historical pose estimate/ESS are after resampling. Particle slots do not represent persistent ancestry.
- Historical CSV time labels lag elapsed time by 0.1 s; new plots explicitly add 0.1 s. Five seeds support descriptive statistics only.
- The external 46-page roadmap was not present in this workspace; completion covers the supplied remaining requirements.


### Stage 5 quantitative diagnostic audit — 20261024_194816_297919

Audit: `results\data\stage_5_audit_20261024_194816_297919.json`. Distribution and covariance evolution CSVs/PNGs are listed there. C initial/final RMS particle spread: 0.001211/0.010144 m; final weighted position error: 0.029008 m. F: 0/4 true landmarks lie within the best particle's nominal 95% conditional ellipses; this realization shows overconfidence. Mixture covariance diagnostics separately include within-particle and between-particle uncertainty.

All nine supplemental runs passed independent ESS/weight identities, threshold decision/event-count checks and CSV RMSE recomputation. FastSLAM core, EKF core and simulator 0.1/0.2/0.3 regression commands exited successfully. Both robot GIFs contain distinct moving frames. Historical and protected SHA256 checks passed again after regression.


# Stage 6 scientific report — 20261024_200300_526719

Roadmap: `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf` (46 pages). Sequential Stage6 pp8–9; detailed particle/motion/LiDAR-noise list pp25–26. User experiment labels5.1–5.6 map to roadmap4.1–4.3 and extra crossed/timing analyses. Units and repeats are explicit implementation choices, not text invented in the roadmap.

Purpose: measure count/noise/accuracy/runtime trade-offs using matched inputs. World: fixed wall-ray boundary and obstacles, four known-ID landmarks; route116 steps,dt0.1s,straight and opposing arc turns. Sensors: noisy incremental controls, synthetic range/bearing landmarks, separate actual wall-ray LiDAR. Algorithms: protected EKF and corrected FastSLAM1.0.

Expected result: increasing particle count costs computation; accuracy need not improve monotonically. Actual: 210/210 Stage6 and19/19 corrected Stage5 runs completed, zero failed configurations. Six counts×three motion levels at rangeσ0.05m and six counts×five range-noise levels at medium motion, five matched seeds each; six duplicate baseline cells reused.

Mathematical corrections: full Gaussian logdet using Cholesky/solves, Jacobian-propagated landmark initialization, Joseph symmetric posterior covariance, separate finite-state checks and explicit invalid-covariance errors. Analytical oracle and regression tests pass. Historical files are pre-correction and untouched.

Corrected Stage5 mean±sample SD position RMSE (m): odometry_rmse_m: 0.045493±0.012722; ekf_rmse_m: 0.025097±0.009818; localization_rmse_m: 0.030577±0.013235.

|N|Position RMSE mean±SD (m)|Map RMSE (m)|Runtime mean (s)|Mean ESS/N|Distinct pose fraction|
|---:|---:|---:|---:|---:|---:|
|10|0.037725±0.008114|0.056829|0.071682|0.7115|0.9381|
|25|0.015583±0.001896|0.016452|0.094942|0.6927|0.9359|
|50|0.017888±0.003123|0.027636|0.139726|0.6936|0.9317|
|100|0.018931±0.004742|0.023350|0.219121|0.6840|0.9309|
|250|0.020452±0.007376|0.028309|0.457259|0.6899|0.9266|
|500|0.021063±0.005219|0.033895|0.860590|0.6896|0.9266|

Motion sensitivity at N50:

- relative std 0.02: position RMSE 0.008358±0.003441m; ESS/N 0.8071.
- relative std 0.08: position RMSE 0.017888±0.003123m; ESS/N 0.6936.
- relative std 0.15: position RMSE 0.034187±0.006822m; ESS/N 0.6287.

Landmark range-noise sensitivity at N50 (bearingσ remains0.03rad):

- σ=0.0m: position RMSE 0.055477±0.050723m; map RMSE 0.121869m.
- σ=0.01m: position RMSE 0.015804±0.006985m; map RMSE 0.024135m.
- σ=0.05m: position RMSE 0.017888±0.003123m; map RMSE 0.027636m.
- σ=0.1m: position RMSE 0.019339±0.003970m; map RMSE 0.028788m.
- σ=0.2m: position RMSE 0.022621±0.007528m; map RMSE 0.045887m.

Lowest measured mean baseline RMSE occurred at N=25; this is not a universal recommendation. Empirical Pareto counts: [10, 25]. FastSLAM had lower mean position RMSE than EKF in 37/42 aggregate conditions; no significance claim.

Crossed conditions (N, motion-relative-std, rangeσm, positionRMSEm, low-ESS fraction) are fully tabulated, without choosing a success threshold after seeing errors:

- 10, 0.02, 0.05: 0.008624; ESS<0.1N fraction 0.0000.
- 10, 0.08, 0.0: 0.063216; ESS<0.1N fraction 0.0000.
- 10, 0.08, 0.01: 0.018599; ESS<0.1N fraction 0.0000.
- 10, 0.08, 0.05: 0.037725; ESS<0.1N fraction 0.0000.
- 10, 0.08, 0.1: 0.032248; ESS<0.1N fraction 0.0000.
- 10, 0.08, 0.2: 0.033771; ESS<0.1N fraction 0.0000.
- 10, 0.15, 0.05: 0.039480; ESS<0.1N fraction 0.0000.
- 25, 0.02, 0.05: 0.007645; ESS<0.1N fraction 0.0000.
- 25, 0.08, 0.0: 0.045737; ESS<0.1N fraction 0.9897.
- 25, 0.08, 0.01: 0.015774; ESS<0.1N fraction 0.0000.
- 25, 0.08, 0.05: 0.015583; ESS<0.1N fraction 0.0000.
- 25, 0.08, 0.1: 0.023568; ESS<0.1N fraction 0.0000.
- 25, 0.08, 0.2: 0.021062; ESS<0.1N fraction 0.0000.
- 25, 0.15, 0.05: 0.034747; ESS<0.1N fraction 0.0000.
- 50, 0.02, 0.05: 0.008358; ESS<0.1N fraction 0.0000.
- 50, 0.08, 0.0: 0.055477; ESS<0.1N fraction 0.9914.
- 50, 0.08, 0.01: 0.015804; ESS<0.1N fraction 0.0000.
- 50, 0.08, 0.05: 0.017888; ESS<0.1N fraction 0.0000.
- 50, 0.08, 0.1: 0.019339; ESS<0.1N fraction 0.0000.
- 50, 0.08, 0.2: 0.022621; ESS<0.1N fraction 0.0000.
- 50, 0.15, 0.05: 0.034187; ESS<0.1N fraction 0.0034.
- 100, 0.02, 0.05: 0.007603; ESS<0.1N fraction 0.0000.
- 100, 0.08, 0.0: 0.035900; ESS<0.1N fraction 0.9897.
- 100, 0.08, 0.01: 0.014323; ESS<0.1N fraction 0.0017.
- 100, 0.08, 0.05: 0.018931; ESS<0.1N fraction 0.0000.
- 100, 0.08, 0.1: 0.023667; ESS<0.1N fraction 0.0000.
- 100, 0.08, 0.2: 0.022669; ESS<0.1N fraction 0.0000.
- 100, 0.15, 0.05: 0.028478; ESS<0.1N fraction 0.0000.
- 250, 0.02, 0.05: 0.008441; ESS<0.1N fraction 0.0000.
- 250, 0.08, 0.0: 0.039167; ESS<0.1N fraction 0.9879.
- 250, 0.08, 0.01: 0.013534; ESS<0.1N fraction 0.0052.
- 250, 0.08, 0.05: 0.020452; ESS<0.1N fraction 0.0000.
- 250, 0.08, 0.1: 0.021666; ESS<0.1N fraction 0.0000.
- 250, 0.08, 0.2: 0.021735; ESS<0.1N fraction 0.0000.
- 250, 0.15, 0.05: 0.029302; ESS<0.1N fraction 0.0000.
- 500, 0.02, 0.05: 0.007898; ESS<0.1N fraction 0.0000.
- 500, 0.08, 0.0: 0.039489; ESS<0.1N fraction 0.9897.
- 500, 0.08, 0.01: 0.014317; ESS<0.1N fraction 0.0069.
- 500, 0.08, 0.05: 0.021063; ESS<0.1N fraction 0.0000.
- 500, 0.08, 0.1: 0.022131; ESS<0.1N fraction 0.0000.
- 500, 0.08, 0.2: 0.021958; ESS<0.1N fraction 0.0000.
- 500, 0.15, 0.05: 0.029767; ESS<0.1N fraction 0.0000.

Nominal mixture ellipses contain true landmark positions in 481/840 saved final landmarks across differing conditions. This is not independent frequentist coverage evidence; overconfidence can remain even after correct initialization. Runtime table contains actual perf_counter_ns timings, not GIF durations. Per-step real-time condition (<0.1s compute) must exclude unsupported whole-pipeline claims.

Observed problems / possible causes: finite particle support, early resampling and wrong motion realizations can reduce diversity; small range noise can produce sharply peaked weights. Fixed EKF process tuning and Euler odometry affect the comparison. Research candidate: test uncertainty calibration and ancestry-aware adaptive particle budgets under matched noise levels. Possible validation: longer independent routes, multiple timing repeats and lineage diagnostics. No final thesis topic selected.

Limitations:
- Roadmap sequential Stage6 pp8-9 and parameter details pp25-26 followed; PDF has alternative condensed numbering on p45, not used to silently add sensor fusion.
- Roadmap provides noise levels but no explicit units; range noise interpreted in metres and recorded; bearing std held at 0.03 rad. LOW/MEDIUM/HIGH relative motion std explicitly set to 0.02/0.08/0.15.
- Actual wall-ray LiDAR range noise evaluated separately. FastSLAM/EKF consume synthetic ideal-ID landmark range/bearing observations, not extracted LiDAR features. The two sensors are not claimed equivalent.
- True sigma0 data have no range noise; estimators use minimum range std1e-6 m solely for nonsingular Gaussian inference. Fixed bearing noise remains 0.03 rad, so sigma0 is not a wholly noiseless sensor.
- Odometry uses historical Euler translation; GT/EKF/FastSLAM use arc motion. Stage5 proposal std0.02 retained against injected0.08 for historical isolation; Stage6 proposal relative std matches injected motion. Protected EKF Q remains fixed at0.004 rather than retuned across motion levels.
- Stage6 pose estimate before resampling avoids avoidable sampling noise; corrected Stage5 retains historical after-resampling convention. Map metrics use weighted mixture, not historical best-particle map.
- Diversity means distinct post-resampling poses, not genealogy or independent maps. Gaussian diffusion can restore distinct poses without restoring lost ancestry.
- Five seeds and approximate t intervals describe this short 11.6s route; no statistical significance or global robustness claim, no loop closure claim.
- Covariance PSD and correct initialization do not ensure calibration under approximate particle support or linearized EKFs. Nominal ellipse diagnostics remain descriptive.
- CPU wall timings include corrected implementation validation overhead, exclude simulation/diagnostics and GUI/IO, and have no repeated microbenchmark distribution beyond five seeded runs.

Artifacts:
- `results\data\stage_6_master_20261024_200300_526719.csv`
- `results\data\stage_6_master_20261024_200300_526719.json`
- `results\data\stage_6_statistics_20261024_200300_526719.csv`
- `results\data\stage_5_corrected_master_20261024_200300_526719.csv`
- `results\data\stage_5_corrected_report_20261024_200300_526719.json`
- `results\data\stage_6_raw_lidar_separate_evaluation_20261024_200300_526719.csv`
- `results\figures\stage6_01_particle_localization_20261024_200300_526719.png`
- `results\figures\stage6_02_particle_map_20261024_200300_526719.png`
- `results\figures\stage6_03_particle_runtime_20261024_200300_526719.png`
- `results\figures\stage6_04_particle_ess_20261024_200300_526719.png`
- `results\figures\stage6_05_particle_diversity_20261024_200300_526719.png`
- `results\figures\stage6_06_motion_noise_20261024_200300_526719.png`
- `results\figures\stage6_07_observation_noise_20261024_200300_526719.png`
- `results\figures\stage6_08_particle_motion_heatmap_20261024_200300_526719.png`
- `results\figures\stage6_09_particle_observation_heatmap_20261024_200300_526719.png`
- `results\data\stage_6_pareto_20261024_200300_526719.csv`
- `results\figures\stage6_10_pareto_20261024_200300_526719.png`
- `results\figures\stage6_11_multiseed_intervals_20261024_200300_526719.png`
- `results\figures\stage6_12_trajectories_20261024_200300_526719.png`
- `results\figures\stage6_13_error_time_20261024_200300_526719.png`
- `results\figures\stage6_14_landmark_map_20261024_200300_526719.png`
- `results\figures\stage6_15_resampling_20261024_200300_526719.png`
- `results\figures\stage6_16_raw_lidar_noise_20261024_200300_526719.png`
- `results\figures\stage6_17_runtime_components_20261024_200300_526719.png`
- `results\figures\stage6_18_heading_rmse_20261024_200300_526719.png`
- `results\figures\stage5_corrected_C_particles_20261024_200300_526719.png`
- `results\figures\stage5_corrected_D_weights_20261024_200300_526719.png`
- `results\figures\stage5_corrected_E_resampling_20261024_200300_526719.png`
- `results\figures\stage5_corrected_F_map_20261024_200300_526719.png`
- `results\figures\stage5_corrected_H_multiseed_20261024_200300_526719.png`
- `results\figures\stage6_robot_lidar_n10_20261024_200300_526719.gif`
- `results\figures\stage6_robot_lidar_n50_20261024_200300_526719.gif`
- `results\figures\stage6_robot_lidar_n100_20261024_200300_526719.gif`
- `results\figures\stage6_robot_lidar_n500_20261024_200300_526719.gif`
- `results\figures\stage6_robot_lidar_high_motion_20261024_200300_526719.gif`
- `results\figures\stage6_robot_lidar_high_observation_20261024_200300_526719.gif`
- `results\data\stage_6_report_20261024_200300_526719.json`


### Stage 6 final measured interpretation - 20261024_200300_526719

Post-correction acceptance applies to the declared parameter-study scope, not calibrated uncertainty or raw-LiDAR SLAM. Visual inspection and all-frame GIF decoding passed. All saved audit artifact hashes matched. Reproducible source snapshot and final-review JSON are stored with this suite ID.

Actual count/noise finding: relative motion std 0.02: lowest observed mean at N=100, RMSE=0.007603m; relative motion std 0.08: lowest observed mean at N=25, RMSE=0.015583m; relative motion std 0.15: lowest observed mean at N=100, RMSE=0.028478m. These are descriptive five-seed minima, not statistically established particle requirements. Medium-noise improvement from10 to25 does not continue monotonically at50-500.

At N50 with zero injected RANGE noise, mean RMSE=0.055477m and ESS<0.1N on 99.14% of steps. The explicitly documented1e-6m estimator range floor produces a narrow likelihood, exposing finite-particle degeneracy. Bearing noise remains0.03rad. Increasing particle count does not uniformly repair map accuracy here. This remains an empirical limitation, not a missing Gaussian determinant or covariance-initialization defect.

Actual mean compute time per step ranges 0.603-14.376ms across aggregate conditions. This is below the100ms simulated step on average, but no worst-case timing or full-stack real-time guarantee is claimed. Covariance overconfidence remains:481/840 pooled final landmarks lie in nominal95% mixture ellipses; shared seeds/conditions prevent treating these as independent coverage trials. Longer independent routes and calibration/ancestry experiments are research candidates, not a selected thesis topic.


# Stage7 sensor degradation scientific report — 20261024_202600_653517

Roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf`,46 pages,sha256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`. Sequential Stage7 pp9–10 and detailed pp26–28 mapped to user6.1–6.8. Recovery and selected combined conditions are explicit user extensions. Documentation standard p46 followed.

Purpose: isolate sensor corruption effects while retaining matched controls, GT, odometry and nominal observations. Expected: corruption may change error/weights/availability; neither monotonic errors nor FastSLAM superiority assumed. World: fixed boundary/obstacles outside route;232 steps at0.1s with opposing arc turns; five seeds101–105.

TrackA:26 profiles×5 seeds=130 raw-LiDAR evaluations. TrackB:30 profiles×5=150 corrected FastSLAM/EKF evaluations; extra four B profiles compare matched/mismatched Gaussian assumptions using identical corrupted observations. Total280 scientific runs. Dropout0 is the clean baseline alias, not an extra independent repetition.

Master `results\data\stage_7_master_20261024_202600_653517.csv`; multiseed statistics `results\data\stage_7_multiseed_statistics_20261024_202600_653517.csv`; resumable manifest `results\data\stage_7_manifest_20261024_202600_653517.json`. Means, sample SD, medians and approximate t intervals are recorded; valid denominators and numerical failures explicit.

|Track|Experiment|Configuration|Runs|Primary mean RMSE (A:range; B:position),m|Sample SD|
|---|---|---|---:|---:|---:|
|A|6.5|bearing_bias_-0.05|5|0.000000|0.000000|
|A|6.5|bearing_bias_0.05|5|0.000000|0.000000|
|A|6.1|clean|5|0.000000|0.000000|
|A|6.8|combined_bias_gaussian|5|0.224328|0.000888|
|A|6.8|combined_failure_gaussian|5|0.050253|0.000618|
|A|6.8|combined_gaussian_dropout|5|0.099363|0.000651|
|A|6.8|combined_outlier_dropout|5|1.145623|0.021896|
|A|6.4|dropout_0.05|5|0.000000|0.000000|
|A|6.4|dropout_0.1|5|0.000000|0.000000|
|A|6.4|dropout_0.2|5|0.000000|0.000000|
|A|6.4|dropout_0.4|5|0.000000|0.000000|
|A|6.6|failure_full_run|5|null|null|
|A|6.6|failure_permanent|5|0.000000|0.000000|
|A|6.7|failure_recovery|5|0.000000|0.000000|
|A|6.2|gaussian_0.01_not_applicable|5|0.010001|0.000051|
|A|6.2|gaussian_0.05_not_applicable|5|0.050095|0.000282|
|A|6.2|gaussian_0.1_not_applicable|5|0.100174|0.000516|
|A|6.2|gaussian_0.2_not_applicable|5|0.199529|0.001103|
|A|6.3|outlier_0.01|5|0.355238|0.021257|
|A|6.3|outlier_0.05|5|0.803822|0.009671|
|A|6.3|outlier_0.1|5|1.135579|0.016972|
|A|6.3|outlier_0.2|5|1.619680|0.017810|
|A|6.5|range_bias_-0.1|5|0.100000|0.000000|
|A|6.5|range_bias_-0.2|5|0.200000|0.000000|
|A|6.5|range_bias_0.1|5|0.100000|0.000000|
|A|6.5|range_bias_0.2|5|0.200000|0.000000|
|B|6.5|bearing_bias_-0.05|5|0.088770|0.017998|
|B|6.5|bearing_bias_0.05|5|0.058758|0.031002|
|B|6.1|clean|5|0.027421|0.013863|
|B|6.8|combined_bias_gaussian|5|0.069580|0.022320|
|B|6.8|combined_failure_gaussian|5|0.041018|0.009167|
|B|6.8|combined_gaussian_dropout|5|0.057318|0.028025|
|B|6.8|combined_outlier_dropout|5|0.304672|0.140323|
|B|6.4|dropout_0.05|5|0.028847|0.007229|
|B|6.4|dropout_0.1|5|0.028356|0.010526|
|B|6.4|dropout_0.2|5|0.033565|0.008753|
|B|6.4|dropout_0.4|5|0.040197|0.015205|
|B|6.6|failure_full_run|5|0.067685|0.038725|
|B|6.6|failure_permanent|5|0.058096|0.024888|
|B|6.7|failure_recovery|5|0.033344|0.005397|
|B|6.2|gaussian_0.01_matched|5|0.034175|0.006002|
|B|6.2|gaussian_0.01_mismatched|5|0.029210|0.008868|
|B|6.2|gaussian_0.05_matched|5|0.036038|0.022922|
|B|6.2|gaussian_0.05_mismatched|5|0.035118|0.010585|
|B|6.2|gaussian_0.1_matched|5|0.040251|0.017553|
|B|6.2|gaussian_0.1_mismatched|5|0.037256|0.010782|
|B|6.2|gaussian_0.2_matched|5|0.044113|0.016887|
|B|6.2|gaussian_0.2_mismatched|5|0.064350|0.032807|
|B|6.3|outlier_0.01|5|0.054454|0.024229|
|B|6.3|outlier_0.05|5|0.253054|0.199998|
|B|6.3|outlier_0.1|5|0.313849|0.164677|
|B|6.3|outlier_0.2|5|0.272301|0.122826|
|B|6.5|range_bias_-0.1|5|0.046631|0.013005|
|B|6.5|range_bias_-0.2|5|0.083349|0.011600|
|B|6.5|range_bias_0.1|5|0.053194|0.007890|
|B|6.5|range_bias_0.2|5|0.074669|0.006821|

Worst measured B mean position RMSE: outlier_0.1=0.313849m. This is a finding for the chosen levels, not a universal ranking of degradation types. Numerical failures: FastSLAM=0, EKF=0.

FastSLAM had lower mean position RMSE than EKF in 26/30 profiles. No significance claim; matched Gaussian assumptions are distinguished from fixed nominal noise.

- B clean: positionRMSE=0.027421m, meanESS=34.123, ESS<0.1N fraction=0.0000, resamples=35.80, runtime=0.247618s; observed dropout mask fraction=0.0000.
- B outlier_0.2: positionRMSE=0.272301m, meanESS=12.220, ESS<0.1N fraction=0.4457, resamples=190.80, runtime=0.283599s; observed dropout mask fraction=0.0000.
- B dropout_0.4: positionRMSE=0.040197m, meanESS=35.906, ESS<0.1N fraction=0.0000, resamples=27.80, runtime=0.170097s; observed dropout mask fraction=0.4026.
- B range_bias_-0.2: positionRMSE=0.083349m, meanESS=34.295, ESS<0.1N fraction=0.0000, resamples=38.80, runtime=0.285070s; observed dropout mask fraction=0.0000.
- B range_bias_0.2: positionRMSE=0.074669m, meanESS=34.290, ESS<0.1N fraction=0.0009, resamples=39.20, runtime=0.266709s; observed dropout mask fraction=0.0000.
- B failure_permanent: positionRMSE=0.058096m, meanESS=39.209, ESS<0.1N fraction=0.0000, resamples=11.00, runtime=0.109677s; observed dropout mask fraction=0.0000.
- B failure_full_run: positionRMSE=0.067685m, meanESS=50.000, ESS<0.1N fraction=0.0000, resamples=0.00, runtime=0.018088s; observed dropout mask fraction=0.0000.
- B failure_recovery: positionRMSE=0.033344m, meanESS=36.481, ESS<0.1N fraction=0.0017, resamples=22.80, runtime=0.174894s; observed dropout mask fraction=0.0000.

Failure/recovery seed results (0.05m for10 consecutive samples; confirmation latency separately saved):

- seed101, run`stage7_B_255_20261024_202835_130142`: RECOVERED; onset=0.01803959778866404, maxduring=0.061651567054920836, return=0.03550921561852491, recovery_latency=0.0, final=0.043780104323414684.
- seed102, run`stage7_B_256_20261024_202835_747170`: NO_THRESHOLD_VIOLATION_DURING_FAILURE; onset=0.008312720747825221, maxduring=0.041095237184790086, return=0.060818231699944804, recovery_latency=4.199999999999999, final=0.046850097578058046.
- seed103, run`stage7_B_257_20261024_202836_359693`: NO_THRESHOLD_VIOLATION_DURING_FAILURE; onset=0.017453388215726836, maxduring=0.04475712109337635, return=0.030980366640953383, recovery_latency=0.0, final=0.009116601893527846.
- seed104, run`stage7_B_258_20261024_202836_971426`: NOT_RECOVERED; onset=0.017662976937999078, maxduring=0.04722969721628237, return=0.01084830992185613, recovery_latency=None, final=0.06043285226350354.
- seed105, run`stage7_B_259_20261024_202837_574073`: RECOVERED; onset=0.01832550535684444, maxduring=0.1195271525295231, return=0.010839504600044661, recovery_latency=0.0, final=0.02761574757869178.

Covariance diagnostics (inside nominal95% mixture ellipse / initialized final landmarks, not independent coverage trials):

- bearing_bias_-0.05: 0/20.
- bearing_bias_0.05: 0/20.
- clean: 4/20.
- combined_bias_gaussian: 0/20.
- combined_failure_gaussian: 5/20.
- combined_gaussian_dropout: 0/20.
- combined_outlier_dropout: 0/20.
- dropout_0.05: 3/20.
- dropout_0.1: 4/20.
- dropout_0.2: 4/20.
- dropout_0.4: 5/20.
- failure_full_run: 0/0.
- failure_permanent: 20/20.
- failure_recovery: 8/20.
- gaussian_0.01_matched: 0/20.
- gaussian_0.01_mismatched: 3/20.
- gaussian_0.05_matched: 5/20.
- gaussian_0.05_mismatched: 2/20.
- gaussian_0.1_matched: 7/20.
- gaussian_0.1_mismatched: 0/20.
- gaussian_0.2_matched: 14/20.
- gaussian_0.2_mismatched: 1/20.
- outlier_0.01: 0/20.
- outlier_0.05: 0/20.
- outlier_0.1: 0/20.
- outlier_0.2: 0/20.
- range_bias_-0.1: 0/20.
- range_bias_-0.2: 0/20.
- range_bias_0.1: 0/20.
- range_bias_0.2: 0/20.

Observations versus hypotheses: fixed controls keep odometry unchanged across sensor corruptions. Complete sensor loss stops map updates while prediction/robot motion continue. High ESS during total loss does not prove accurate localization. Outlier-induced weight concentration and bias-dependent map offsets are evaluated directly in master signed-displacement/ESS fields. Recovery is reported only under the declared criterion; restoration alone is not proof of recovery. Combined runs are descriptive, not an interaction significance test.

Research implications: investigate calibrated uncertainty, outlier-aware likelihoods and failure-aware diagnostics using longer independent routes and explicit ancestry metrics. Advisor questions: which corruption levels are realistic for the target hardware; should robust gating or reliability modeling be evaluated next; what additional evidence distinguishes pose recovery from covariance overconfidence? No final thesis topic chosen.

Limitations:
- TrackA raw wall-ray measurements are not estimator inputs. TrackB uses synthetic known-ID landmarks, no raw-LiDAR feature extraction or unknown association.
- Clean A is geometric zero-noise; clean B retains nominal0.05m/0.03rad sensor noise. Added Gaussian noise and assumed total/noise mismatch are recorded independently.
- Reported dropout is relative to eligible clean returns; natural no-hit beams are separately counted. Outlier selection and delivered contamination differ when dropout/failure removes selected measurements.
- Gross outliers deliberately add2..5m and0.25..0.75rad with retained IDs; no gating or hardware saturation. Raw returns outside nominal12m range can occur as flagged corrupt readings.
- Trajectory/control/nominal streams shared by seed; degradation RNG streams independent by channel/track/profile. Matched/mismatched Gaussian modes share exactly the same contaminated data, not independent replicates.
- Five seeds, one23.2s route, N50 only. No statistical significance, global robustness or interaction-effect claim. Clean raw geometry is deterministic across seeds.
- Recovery means<=0.05m for10 consecutive samples; no threshold excursion during failure is distinguished from recovered. Window-start and confirmation latencies differ by0.9s.
- Estimation divergence (>1m for10 samples) differs from numerical failure; all outcomes retained. Missing raw/estimator metrics are null with explicit explanations.
- Gaussian assumptions remain nominal under outlier/bias/combined corruption; this intentionally measures model mismatch. EKF Q fixed0.004; historical Euler odometry versus arc integration retained.
- Map covariance is a finite particle mixture; PSD does not guarantee calibrated uncertainty. Final ellipse fractions are dependent descriptive diagnostics.
- TrackA runtime is adapter processing; clean ray acquisition is measured once per seed. TrackB runtime is SLAM computation only, with degradation and EKF times separately recorded; no end-to-end deadline guarantee.

Run provenance:
- A bearing_bias_-0.05: `stage7_A_085_20261024_202650_606888 stage7_A_086_20261024_202651_068577 stage7_A_087_20261024_202651_512580 stage7_A_088_20261024_202651_958760 stage7_A_089_20261024_202652_394114`
- A bearing_bias_0.05: `stage7_A_090_20261024_202652_836112 stage7_A_091_20261024_202653_290833 stage7_A_092_20261024_202653_741184 stage7_A_093_20261024_202654_182216 stage7_A_094_20261024_202654_620322`
- A clean: `stage7_A_000_20261024_202601_293699 stage7_A_001_20261024_202601_882075 stage7_A_002_20261024_202602_459611 stage7_A_003_20261024_202603_041950 stage7_A_004_20261024_202603_621048`
- A combined_bias_gaussian: `stage7_A_120_20261024_202705_464688 stage7_A_121_20261024_202705_949444 stage7_A_122_20261024_202706_429485 stage7_A_123_20261024_202706_932500 stage7_A_124_20261024_202707_407313`
- A combined_failure_gaussian: `stage7_A_125_20261024_202707_905054 stage7_A_126_20261024_202708_365373 stage7_A_127_20261024_202708_820097 stage7_A_128_20261024_202709_279379 stage7_A_129_20261024_202709_733740`
- A combined_gaussian_dropout: `stage7_A_110_20261024_202700_913687 stage7_A_111_20261024_202701_382861 stage7_A_112_20261024_202701_849564 stage7_A_113_20261024_202702_325691 stage7_A_114_20261024_202702_799377`
- A combined_outlier_dropout: `stage7_A_115_20261024_202703_282466 stage7_A_116_20261024_202703_720687 stage7_A_117_20261024_202704_156201 stage7_A_118_20261024_202704_592820 stage7_A_119_20261024_202705_031662`
- A dropout_0.05: `stage7_A_045_20261024_202627_853676 stage7_A_046_20261024_202629_416941 stage7_A_047_20261024_202631_023187 stage7_A_048_20261024_202632_602420 stage7_A_049_20261024_202634_287564`
- A dropout_0.1: `stage7_A_050_20261024_202635_517762 stage7_A_051_20261024_202635_974768 stage7_A_052_20261024_202636_408878 stage7_A_053_20261024_202636_858599 stage7_A_054_20261024_202637_296275`
- A dropout_0.2: `stage7_A_055_20261024_202637_730065 stage7_A_056_20261024_202638_156400 stage7_A_057_20261024_202638_580840 stage7_A_058_20261024_202639_008572 stage7_A_059_20261024_202639_433677`
- A dropout_0.4: `stage7_A_060_20261024_202639_861222 stage7_A_061_20261024_202640_291363 stage7_A_062_20261024_202640_709826 stage7_A_063_20261024_202641_138060 stage7_A_064_20261024_202641_563847`
- A failure_full_run: `stage7_A_100_20261024_202657_015822 stage7_A_101_20261024_202657_380249 stage7_A_102_20261024_202657_745303 stage7_A_103_20261024_202658_111878 stage7_A_104_20261024_202658_474291`
- A failure_permanent: `stage7_A_095_20261024_202655_059496 stage7_A_096_20261024_202655_449374 stage7_A_097_20261024_202655_837897 stage7_A_098_20261024_202656_223630 stage7_A_099_20261024_202656_611840`
- A failure_recovery: `stage7_A_105_20261024_202658_847252 stage7_A_106_20261024_202659_260235 stage7_A_107_20261024_202659_674094 stage7_A_108_20261024_202700_092430 stage7_A_109_20261024_202700_505545`
- A gaussian_0.01_not_applicable: `stage7_A_005_20261024_202604_049329 stage7_A_006_20261024_202604_520109 stage7_A_007_20261024_202605_008600 stage7_A_008_20261024_202605_475801 stage7_A_009_20261024_202605_948791`
- A gaussian_0.05_not_applicable: `stage7_A_010_20261024_202606_423544 stage7_A_011_20261024_202606_893735 stage7_A_012_20261024_202607_372030 stage7_A_013_20261024_202607_850587 stage7_A_014_20261024_202608_322567`
- A gaussian_0.1_not_applicable: `stage7_A_015_20261024_202608_799735 stage7_A_016_20261024_202609_276267 stage7_A_017_20261024_202609_751219 stage7_A_018_20261024_202610_224233 stage7_A_019_20261024_202610_696220`
- A gaussian_0.2_not_applicable: `stage7_A_020_20261024_202611_187576 stage7_A_021_20261024_202611_658940 stage7_A_022_20261024_202612_135879 stage7_A_023_20261024_202612_641819 stage7_A_024_20261024_202613_150900`
- A outlier_0.01: `stage7_A_025_20261024_202613_632706 stage7_A_026_20261024_202614_079146 stage7_A_027_20261024_202614_530335 stage7_A_028_20261024_202614_998286 stage7_A_029_20261024_202615_450081`
- A outlier_0.05: `stage7_A_030_20261024_202615_893403 stage7_A_031_20261024_202616_416533 stage7_A_032_20261024_202617_883536 stage7_A_033_20261024_202619_295693 stage7_A_034_20261024_202620_852587`
- A outlier_0.1: `stage7_A_035_20261024_202622_565273 stage7_A_036_20261024_202623_228053 stage7_A_037_20261024_202623_676916 stage7_A_038_20261024_202624_153788 stage7_A_039_20261024_202624_593608`
- A outlier_0.2: `stage7_A_040_20261024_202625_030688 stage7_A_041_20261024_202625_465815 stage7_A_042_20261024_202625_941087 stage7_A_043_20261024_202626_412748 stage7_A_044_20261024_202626_866849`
- A range_bias_-0.1: `stage7_A_070_20261024_202644_130806 stage7_A_071_20261024_202644_562414 stage7_A_072_20261024_202644_995093 stage7_A_073_20261024_202645_420659 stage7_A_074_20261024_202645_850099`
- A range_bias_-0.2: `stage7_A_065_20261024_202641_986012 stage7_A_066_20261024_202642_428384 stage7_A_067_20261024_202642_853726 stage7_A_068_20261024_202643_278927 stage7_A_069_20261024_202643_703179`
- A range_bias_0.1: `stage7_A_075_20261024_202646_273487 stage7_A_076_20261024_202646_703044 stage7_A_077_20261024_202647_131541 stage7_A_078_20261024_202647_554640 stage7_A_079_20261024_202647_996700`
- A range_bias_0.2: `stage7_A_080_20261024_202648_425732 stage7_A_081_20261024_202648_846761 stage7_A_082_20261024_202649_283165 stage7_A_083_20261024_202649_716077 stage7_A_084_20261024_202650_166023`
- B bearing_bias_-0.05: `stage7_B_235_20261024_202824_471330 stage7_B_236_20261024_202825_210402 stage7_B_237_20261024_202825_939948 stage7_B_238_20261024_202826_656605 stage7_B_239_20261024_202827_386335`
- B bearing_bias_0.05: `stage7_B_240_20261024_202828_101808 stage7_B_241_20261024_202828_841455 stage7_B_242_20261024_202829_574279 stage7_B_243_20261024_202830_325022 stage7_B_244_20261024_202831_043933`
- B clean: `stage7_B_130_20261024_202710_193897 stage7_B_131_20261024_202710_879369 stage7_B_132_20261024_202711_560206 stage7_B_133_20261024_202712_248558 stage7_B_134_20261024_202712_930679`
- B combined_bias_gaussian: `stage7_B_270_20261024_202844_969510 stage7_B_271_20261024_202845_689380 stage7_B_272_20261024_202846_508130 stage7_B_273_20261024_202847_260461 stage7_B_274_20261024_202847_990727`
- B combined_failure_gaussian: `stage7_B_275_20261024_202848_731456 stage7_B_276_20261024_202849_351145 stage7_B_277_20261024_202849_975782 stage7_B_278_20261024_202850_616562 stage7_B_279_20261024_202851_232599`
- B combined_gaussian_dropout: `stage7_B_260_20261024_202838_213538 stage7_B_261_20261024_202838_883606 stage7_B_262_20261024_202839_548925 stage7_B_263_20261024_202840_226353 stage7_B_264_20261024_202840_900415`
- B combined_outlier_dropout: `stage7_B_265_20261024_202841_566604 stage7_B_266_20261024_202842_241671 stage7_B_267_20261024_202842_912190 stage7_B_268_20261024_202843_587052 stage7_B_269_20261024_202844_260546`
- B dropout_0.05: `stage7_B_195_20261024_202756_224358 stage7_B_196_20261024_202756_926322 stage7_B_197_20261024_202757_648457 stage7_B_198_20261024_202758_344900 stage7_B_199_20261024_202759_076802`
- B dropout_0.1: `stage7_B_200_20261024_202759_770457 stage7_B_201_20261024_202800_461223 stage7_B_202_20261024_202801_147127 stage7_B_203_20261024_202801_840457 stage7_B_204_20261024_202802_548306`
- B dropout_0.2: `stage7_B_205_20261024_202803_241836 stage7_B_206_20261024_202803_917920 stage7_B_207_20261024_202804_587644 stage7_B_208_20261024_202805_268513 stage7_B_209_20261024_202805_938035`
- B dropout_0.4: `stage7_B_210_20261024_202806_604979 stage7_B_211_20261024_202807_218769 stage7_B_212_20261024_202807_831703 stage7_B_213_20261024_202808_446244 stage7_B_214_20261024_202809_050924`
- B failure_full_run: `stage7_B_250_20261024_202834_426318 stage7_B_251_20261024_202834_569102 stage7_B_252_20261024_202834_710465 stage7_B_253_20261024_202834_853331 stage7_B_254_20261024_202834_990467`
- B failure_permanent: `stage7_B_245_20261024_202831_752953 stage7_B_246_20261024_202832_285272 stage7_B_247_20261024_202832_815702 stage7_B_248_20261024_202833_346848 stage7_B_249_20261024_202833_891595`
- B failure_recovery: `stage7_B_255_20261024_202835_130142 stage7_B_256_20261024_202835_747170 stage7_B_257_20261024_202836_359693 stage7_B_258_20261024_202836_971426 stage7_B_259_20261024_202837_574073`
- B gaussian_0.01_matched: `stage7_B_135_20261024_202713_619545 stage7_B_136_20261024_202714_338538 stage7_B_137_20261024_202715_028113 stage7_B_138_20261024_202715_716532 stage7_B_139_20261024_202716_400042`
- B gaussian_0.01_mismatched: `stage7_B_140_20261024_202717_089222 stage7_B_141_20261024_202717_781349 stage7_B_142_20261024_202718_472332 stage7_B_143_20261024_202719_165485 stage7_B_144_20261024_202719_851149`
- B gaussian_0.05_matched: `stage7_B_145_20261024_202720_533887 stage7_B_146_20261024_202721_226557 stage7_B_147_20261024_202721_950724 stage7_B_148_20261024_202722_635636 stage7_B_149_20261024_202723_326472`
- B gaussian_0.05_mismatched: `stage7_B_150_20261024_202724_017436 stage7_B_151_20261024_202724_718118 stage7_B_152_20261024_202725_409969 stage7_B_153_20261024_202726_119277 stage7_B_154_20261024_202726_817588`
- B gaussian_0.1_matched: `stage7_B_155_20261024_202727_532067 stage7_B_156_20261024_202728_226812 stage7_B_157_20261024_202728_919982 stage7_B_158_20261024_202729_622700 stage7_B_159_20261024_202730_326041`
- B gaussian_0.1_mismatched: `stage7_B_160_20261024_202731_026327 stage7_B_161_20261024_202731_729307 stage7_B_162_20261024_202732_471914 stage7_B_163_20261024_202733_178017 stage7_B_164_20261024_202733_893491`
- B gaussian_0.2_matched: `stage7_B_165_20261024_202734_607369 stage7_B_166_20261024_202735_331689 stage7_B_167_20261024_202736_032064 stage7_B_168_20261024_202736_744945 stage7_B_169_20261024_202737_442928`
- B gaussian_0.2_mismatched: `stage7_B_170_20261024_202738_147646 stage7_B_171_20261024_202738_865702 stage7_B_172_20261024_202739_587743 stage7_B_173_20261024_202740_336051 stage7_B_174_20261024_202741_060718`
- B outlier_0.01: `stage7_B_175_20261024_202741_787347 stage7_B_176_20261024_202742_516296 stage7_B_177_20261024_202743_232167 stage7_B_178_20261024_202743_939340 stage7_B_179_20261024_202744_642852`
- B outlier_0.05: `stage7_B_180_20261024_202745_346874 stage7_B_181_20261024_202746_064567 stage7_B_182_20261024_202746_779395 stage7_B_183_20261024_202747_489673 stage7_B_184_20261024_202748_209237`
- B outlier_0.1: `stage7_B_185_20261024_202748_921564 stage7_B_186_20261024_202749_659805 stage7_B_187_20261024_202750_383534 stage7_B_188_20261024_202751_118278 stage7_B_189_20261024_202751_844282`
- B outlier_0.2: `stage7_B_190_20261024_202752_577014 stage7_B_191_20261024_202753_307932 stage7_B_192_20261024_202754_034213 stage7_B_193_20261024_202754_764520 stage7_B_194_20261024_202755_484561`
- B range_bias_-0.1: `stage7_B_220_20261024_202813_569929 stage7_B_221_20261024_202814_292230 stage7_B_222_20261024_202815_013359 stage7_B_223_20261024_202815_729821 stage7_B_224_20261024_202816_434961`
- B range_bias_-0.2: `stage7_B_215_20261024_202809_650158 stage7_B_216_20261024_202810_393878 stage7_B_217_20261024_202811_119673 stage7_B_218_20261024_202812_002628 stage7_B_219_20261024_202812_802110`
- B range_bias_0.1: `stage7_B_225_20261024_202817_175934 stage7_B_226_20261024_202817_906707 stage7_B_227_20261024_202818_638330 stage7_B_228_20261024_202819_367584 stage7_B_229_20261024_202820_100034`
- B range_bias_0.2: `stage7_B_230_20261024_202820_818200 stage7_B_231_20261024_202821_537420 stage7_B_232_20261024_202822_272371 stage7_B_233_20261024_202822_993276 stage7_B_234_20261024_202823_718653`

Figures and paired-track GIFs:
- `results\figures\stage7_01_clean_gaussian_scans_20261024_202600_653517.png`
- `results\figures\stage7_02_outlier_scans_20261024_202600_653517.png`
- `results\figures\stage7_03_dropout_scans_20261024_202600_653517.png`
- `results\figures\stage7_04_signed_bias_scans_20261024_202600_653517.png`
- `results\figures\stage7_05_complete_failure_20261024_202600_653517.png`
- `results\figures\stage7_06_recovery_timeline_20261024_202600_653517.png`
- `results\figures\stage7_07_gaussian_localization_20261024_202600_653517.png`
- `results\figures\stage7_08_outlier_localization_20261024_202600_653517.png`
- `results\figures\stage7_09_dropout_localization_20261024_202600_653517.png`
- `results\figures\stage7_10_bias_localization_20261024_202600_653517.png`
- `results\figures\stage7_11_matched_trajectories_20261024_202600_653517.png`
- `results\figures\stage7_12_error_histories_20261024_202600_653517.png`
- `results\figures\stage7_13_map_accuracy_20261024_202600_653517.png`
- `results\figures\stage7_14_ess_resampling_20261024_202600_653517.png`
- `results\figures\stage7_15_divergence_numerical_failures_20261024_202600_653517.png`
- `results\figures\stage7_16_accuracy_runtime_20261024_202600_653517.png`
- `results\figures\stage7_17_multiseed_comparison_20261024_202600_653517.png`
- `results\figures\stage7_18_combined_degradation_20261024_202600_653517.png`
- `results\figures\stage7_robot_lidar_clean_20261024_202600_653517.gif`
- `results\figures\stage7_robot_lidar_strong_gaussian_20261024_202600_653517.gif`
- `results\figures\stage7_robot_lidar_dropout20_20261024_202600_653517.gif`
- `results\figures\stage7_robot_lidar_dropout40_20261024_202600_653517.gif`
- `results\figures\stage7_robot_lidar_complete_failure_20261024_202600_653517.gif`
- `results\figures\stage7_robot_lidar_failure_recovery_20261024_202600_653517.gif`

Final acceptance is recorded separately in `results\data\stage_7_final_acceptance_audit_20261024_202600_653517.json` after saved-data, geometry, image, regression and historical-integrity checks.


### Stage7 final reviewed findings - 20261024_202600_653517

Final review: `results\data\stage_7_final_scientific_review_20261024_202600_653517.json`. All18 PNGs and six paired-track GIFs visually inspected; actual raw scans are separate from the synthetic landmark estimator input. Numerical failures:0 FastSLAM and0 EKF; infrastructure failed/pending:0.

At the selected levels, outliers produce substantially more particle degeneracy than independent dropout:20% requested outliers gave ESS<0.1N on 44.57% of steps, versus 0.00% at40% dropout. Outlier20 and dropout40 mean position RMSE were 0.272301m and 0.040197m. These are descriptive five-seed comparisons, not significance tests.

Raw range error at addedGaussian0.20m was0.199529m RMSE; signed range bias-0.20/+0.20m produced the corresponding signed mean raw range error. Clean raw valid-return fraction0.621820 includes natural no-hit beams; dropout20/40 valid-return fractions0.498813/0.373657 must not be mislabeled as the mask probabilities. Actual masks and contamination counts are retained per measurement and in the master.

Nominal95% final mixture ellipses contained4/20 clean-reference landmarks but0/20 under20% outliers or+0.20m bias. This is evidence of descriptive overconfidence under model mismatch, not an independent coverage estimate or new Gaussian-mathematics defect. Permanent loss gave20/20 with maps frozen after8s; that alone does not make sensor failure a better estimator.

Temporary failure8<=t<16s: seeds101/105 RECOVERED, with first qualifying windows at restoration and confirmation0.9s later; seeds102/103 did not cross0.05m during the outage and later met the bound; seed104 had no ten-sample qualifying post-restoration window. Seed102 can exceed the bound after restoration despite its outage-only NO_THRESHOLD_VIOLATION label. Seed104 is NOT_RECOVERED even though the first returned-sample error is small. No claim of universal recovery is made.

New research questions: can reliability-aware weights distinguish high ESS during blindness from real localization confidence; can a robust observation model mitigate gross outliers without masking bias; what longer-route and hardware-calibration evidence is required? These remain candidates for advisor review, not a chosen graduation thesis.


# Stage8 multi-LiDAR scientific report — 20261024_210026_321136

Authoritative roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf` (46pages,sha256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`). Sequential Stage8 p10 and detailed6.1–6.5 pp28–29 mapped to user7.1–7.10; documentation standard p46 followed.

Purpose: quantify sensor-count/placement/FOV/redundancy/fault/cost effects under matched inputs. Expected: more views may improve geometric coverage and cost computation; neither monotonic localization improvement nor FastSLAM superiority assumed. Actual:31configurations×5seeds×2tracks=310 scientific runs. Four smoke tests separate.

Architecture: independent physical SE(2) sensor poses, separately cast rays, per-sensor ID/timestamp/source keys, preserved sensor/robot/world endpoints, native uncertainty, validity and fault flags. Native landmark observation adapters include nonzero mounts/yaw analytically. EKF uses correlated inverse-model initialization; both adapters share the same delivered native measurements and covariance. Historical cores/simulator modules unchanged.

Master `results\data\stage_8_master_20261024_210026_321136.csv`; statistics `results\data\stage_8_multiseed_statistics_20261024_210026_321136.csv`; full sensor mounting configuration `results\data\stage_8_sensor_configuration_manifest_20261024_210026_321136.json`; resumable manifest `results\data\stage_8_manifest_20261024_210026_321136.json`. Stage7 GT/controls/world reused; its center scans/observations are not relabeled as mounted sensors.

|Configuration|Sensors|Raw beams|A angular union deg|A mean wall-bin coverage|B position RMSE mean±sampleSD,m|B mapRMSE,m|B native obs count|A cast s|B SLAM s|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|single_front|1|61|180.0|0.0769|0.044215±0.033218|0.053471|530.0|0.066951|0.206166|
|dual_front_rear|2|122|360.0|0.2104|0.035956±0.014063|0.045968|870.0|0.132422|0.322531|
|triple_distributed|3|183|360.0|0.3036|0.034054±0.017344|0.044478|862.0|0.209346|0.829078|
|budget_single360|1|120|360.0|0.2031|0.028849±0.007184|0.032821|928.0|0.132702|0.333265|
|budget_dual|2|120|360.0|0.2075|0.035956±0.014063|0.045968|870.0|0.134604|0.312602|
|budget_triple|3|120|360.0|0.2086|0.034054±0.017344|0.044478|862.0|0.135469|0.313984|

Full configuration findings (all values are five-seed means; per-seed data, SD/median/approximate t intervals and observed counts are saved):

- budget_dual: A coverage=0.2075, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.035956±0.014063m, EKF=0.037837m, mapRMSE=0.045968m, observations=870.0, ESS=33.84, SLAMtime=0.312602s.
- budget_single360: A coverage=0.2031, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.028849±0.007184m, EKF=0.045700m, mapRMSE=0.032821m, observations=928.0, ESS=33.78, SLAMtime=0.333265s.
- budget_triple: A coverage=0.2086, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.034054±0.017344m, EKF=0.043305m, mapRMSE=0.044478m, observations=862.0, ESS=33.78, SLAMtime=0.313984s.
- dual_fov270: A coverage=0.1931, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.2254; B positionRMSE=0.020345±0.006763m, EKF=0.029006m, mapRMSE=0.023154m, observations=1468.0, ESS=32.88, SLAMtime=0.604449s.
- dual_fov360: A coverage=0.1668, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.3938; B positionRMSE=0.029677±0.017202m, EKF=0.033010m, mapRMSE=0.035526m, observations=1856.0, ESS=31.78, SLAMtime=0.626984s.
- dual_front_rear: A coverage=0.2104, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.035956±0.014063m, EKF=0.037837m, mapRMSE=0.045968m, observations=870.0, ESS=33.84, SLAMtime=0.322531s.
- dual_front_side: A coverage=0.1696, activeFOV=270.0deg, cross-sensor redundant-return fraction=0.0916; B positionRMSE=0.030721±0.017480m, EKF=0.037476m, mapRMSE=0.033011m, observations=992.0, ESS=33.90, SLAMtime=0.366887s.
- dual_nonoverlap: A coverage=0.1619, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.049441±0.014325m, EKF=0.063315m, mapRMSE=0.064898m, observations=357.0, ESS=35.23, SLAMtime=0.549775s.
- dual_overlap: A coverage=0.1161, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.1969; B positionRMSE=0.021828±0.006957m, EKF=0.031502m, mapRMSE=0.019987m, observations=720.0, ESS=34.40, SLAMtime=0.677160s.
- fault_bias: A coverage=0.2608, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1926; B positionRMSE=0.041426±0.010325m, EKF=0.066819m, mapRMSE=0.107418m, observations=1390.0, ESS=32.63, SLAMtime=0.490652s.
- fault_distributed_disabled: A coverage=0.2432, activeFOV=240.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.053122±0.029818m, EKF=0.044121m, mapRMSE=0.067884m, observations=512.0, ESS=36.29, SLAMtime=0.196595s.
- fault_dropout: A coverage=0.2412, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1316; B positionRMSE=0.026756±0.011152m, EKF=0.039049m, mapRMSE=0.031467m, observations=1180.4, ESS=33.57, SLAMtime=0.415307s.
- fault_front_disabled: A coverage=0.2114, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.031946±0.012097m, EKF=0.033732m, mapRMSE=0.036470m, observations=860.0, ESS=34.00, SLAMtime=0.311737s.
- fault_gaussian_matched: A coverage=0.2608, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1926; B positionRMSE=0.027074±0.012279m, EKF=0.033345m, mapRMSE=0.030833m, observations=1390.0, ESS=33.46, SLAMtime=0.492551s.
- fault_gaussian_nominal: A coverage=0.2608, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1926; B positionRMSE=0.042864±0.015428m, EKF=0.048345m, mapRMSE=0.047465m, observations=1390.0, ESS=29.37, SLAMtime=0.492522s.
- fault_outliers: A coverage=0.2608, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1926; B positionRMSE=0.242669±0.068077m, EKF=1.226088m, mapRMSE=0.492389m, observations=1390.0, ESS=13.97, SLAMtime=0.514648s.
- fault_outliers_excluded: A coverage=0.2114, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.031946±0.012097m, EKF=0.033732m, mapRMSE=0.036470m, observations=860.0, ESS=34.00, SLAMtime=0.312029s.
- fault_temporary: A coverage=0.2435, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1354; B positionRMSE=0.030748±0.011461m, EKF=0.031231m, mapRMSE=0.031792m, observations=1215.0, ESS=33.14, SLAMtime=0.429801s.
- overlap_adjacent: A coverage=0.1669, activeFOV=240.0deg, cross-sensor redundant-return fraction=0.0140; B positionRMSE=0.027899±0.010403m, EKF=0.027137m, mapRMSE=0.031930m, observations=763.0, ESS=34.18, SLAMtime=0.277727s.
- overlap_colocated: A coverage=0.0573, activeFOV=120.0deg, cross-sensor redundant-return fraction=1.0000; B positionRMSE=0.020355±0.003326m, EKF=0.030452m, mapRMSE=0.019728m, observations=742.0, ESS=34.46, SLAMtime=0.274814s.
- placement_center: A coverage=0.0751, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.034814±0.019064m, EKF=0.046294m, mapRMSE=0.040430m, observations=562.0, ESS=34.73, SLAMtime=0.210035s.
- placement_dual_wide: A coverage=0.2169, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.034608±0.022968m, EKF=0.039441m, mapRMSE=0.043240m, observations=766.0, ESS=33.82, SLAMtime=0.284621s.
- placement_forward075: A coverage=0.0805, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.035046±0.021540m, EKF=0.043969m, mapRMSE=0.039484m, observations=476.0, ESS=35.55, SLAMtime=0.185074s.
- placement_yaw45: A coverage=0.0802, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.023113±0.011446m, EKF=0.047785m, mapRMSE=0.030108m, observations=542.0, ESS=35.05, SLAMtime=0.208578s.
- single_fov270: A coverage=0.0953, activeFOV=270.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.029826±0.009439m, EKF=0.045912m, mapRMSE=0.035551m, observations=782.0, ESS=34.31, SLAMtime=0.309635s.
- single_fov360: A coverage=0.1037, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.028849±0.007184m, EKF=0.045700m, mapRMSE=0.032821m, observations=928.0, ESS=33.78, SLAMtime=1.252001s.
- single_fov90: A coverage=0.0504, activeFOV=90.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.052576±0.018211m, EKF=0.067138m, mapRMSE=0.059052m, observations=222.0, ESS=36.96, SLAMtime=0.285645s.
- single_front: A coverage=0.0769, activeFOV=180.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.044215±0.033218m, EKF=0.044023m, mapRMSE=0.053471m, observations=530.0, ESS=35.12, SLAMtime=0.206166s.
- triple_distributed: A coverage=0.3036, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.0000; B positionRMSE=0.034054±0.017344m, EKF=0.043305m, mapRMSE=0.044478m, observations=862.0, ESS=33.78, SLAMtime=0.829078s.
- triple_front_left_right: A coverage=0.2608, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.1926; B positionRMSE=0.030987±0.009124m, EKF=0.030731m, mapRMSE=0.034819m, observations=1390.0, ESS=32.94, SLAMtime=1.862521s.
- triple_front_rear_side: A coverage=0.2758, activeFOV=360.0deg, cross-sensor redundant-return fraction=0.2310; B positionRMSE=0.026993±0.012691m, EKF=0.033553m, mapRMSE=0.036717m, observations=1332.0, ESS=32.77, SLAMtime=1.758601s.

Lowest observed healthy B mean position error: dual_fov270=0.020345m. Native FastSLAM had lower mean error than native EKF in 27/31 conditions. No universal optimum or significance claim. Empirical120beam/360deg B Pareto candidates: ['budget_single360', 'budget_dual', 'budget_triple']; B observation budgets remain different.

Recovery results (remaining left/right sensors stay active;0.05m for10 samples, window/confirmation times separate):

- seed101, run`stage8_B_300_20261024_210507_062554`: RECOVERED; onset=0.01825545793344376, outage_max=0.05788148008258534, restoration=0.039971549459481656, latency=0.0, final=0.037645744177082704.
- seed102, run`stage8_B_301_20261024_210507_972030`: NO_THRESHOLD_VIOLATION_DURING_FAILURE; onset=0.01390217093754988, outage_max=0.035575896692597836, restoration=0.014732346608981893, latency=0.0, final=0.0025232400652755323.
- seed103, run`stage8_B_302_20261024_210508_863643`: RECOVERED; onset=0.029748455604294018, outage_max=0.05481691546939799, restoration=0.04624606380165838, latency=0.0, final=0.05638892599314518.
- seed104, run`stage8_B_303_20261024_210509_779527`: NOT_RECOVERED; onset=0.03915806626315605, outage_max=0.05992059207924749, restoration=0.047396075177052355, latency=None, final=0.0749307770439949.
- seed105, run`stage8_B_304_20261024_210510_669815`: NO_THRESHOLD_VIOLATION_DURING_FAILURE; onset=0.009596487631714437, outage_max=0.04488108151745279, restoration=0.01315064809748989, latency=0.0, final=0.02392828715907353.

Covariance overconfidence diagnostics, inside nominal95% mixture ellipses / initialized final landmarks (dependent descriptive observations):

- single_front: 6/20.
- dual_front_rear: 2/20.
- dual_front_side: 6/20.
- dual_overlap: 11/20.
- dual_nonoverlap: 2/20.
- triple_front_left_right: 3/20.
- triple_front_rear_side: 0/20.
- triple_distributed: 4/20.
- single_fov90: 9/15.
- single_fov270: 3/20.
- single_fov360: 2/20.
- dual_fov270: 2/20.
- dual_fov360: 0/20.
- placement_center: 8/20.
- placement_forward075: 9/20.
- placement_yaw45: 15/20.
- placement_dual_wide: 6/20.
- overlap_colocated: 16/20.
- overlap_adjacent: 3/20.
- budget_single360: 2/20.
- budget_dual: 2/20.
- budget_triple: 4/20.
- fault_front_disabled: 4/20.
- fault_distributed_disabled: 2/20.
- fault_gaussian_nominal: 0/20.
- fault_gaussian_matched: 4/20.
- fault_bias: 0/20.
- fault_outliers: 0/20.
- fault_dropout: 4/20.
- fault_temporary: 4/20.
- fault_outliers_excluded: 4/20.

Observations and hypotheses: additional independently mounted views can illuminate different geometry; overlap adds correlated geometric coverage but, under the stated noise model, separate physical measurement noise can provide additional information. The separate equal-beam cases test raw density versus sensor count without claiming equal landmark counts. Fault exclusion uses a supplied bad ID; reliability inference is not solved. Remaining coverage and observed count, not sensor number alone, explain candidate robustness. Single-route minima do not determine a final hardware design.

Research candidates/advisor questions: evaluate correlated sensor errors and extrinsic calibration uncertainty before claiming information gains from redundant views; compare reliability-weighted fusion against oracle exclusion; measure beam-resolution-dependent detection using an actual feature pipeline; test calibration/ancestry on longer independent routes. No final graduation thesis selected.

Limitations:
- Raw ray-casting TrackA and native known-ID landmark TrackB are distinct. No raw feature extraction, ICP or unknown data association is implemented; raw scan quality does not directly generate these SLAM estimates.
- 31 configurations, five seeds, N50 and one23.2s route/world. Measured minima/Pareto are conditional; no universal sensor placement, significance or robustness claim.
- Native landmark visibility is continuous FOV/range/line-of-sight, not simulated beam-resolution-dependent feature detection. The120beam controls match A acquisition budget, not B observation counts.
- Native range/bearing covariance and mounting Jacobians are used directly. Protected FastSLAM prediction/resampling/finite and EKF prediction remain unchanged; new EKF measurement adapter uses correlated initialization. Its results are not numerically interchangeable with previous baseline initialization.
- Sensor noise is independent conditional on scene by ID/time/channel/seed. Repeated landmark IDs across different physical sensors are assimilated sequentially with shared map covariance, not treated as independent maps. Common-mode correlated sensor noise is not modeled.
- Exact repeated source keys are deduplicated; overlapping geometric returns are separately counted in shared wall bins. Range averaging is never used.
- Nominal FOV sum, continuous active directional union, sampled beam-direction bins and0.25m wall coverage are different metrics. Wall coverage uses truth-hit bins for evaluation; accuracy-qualified bins require reported endpoint error<=0.15m and are not a SLAM map.
- Full360deg scans use periodic beam angles, excluding the duplicated wrap endpoint in the protected ray-caster. Mount positions are points; robot-body self-occlusion, extrinsic calibration error and synchronization jitter are not modeled.
- One faulty front unit does not alter sibling data streams. Gaussian matched versus nominal assumptions are explicit. Outlier/bias/dropout retain nominal Gaussian likelihood; supplied exclusion of a known bad ID is oracle exclusion, not fault detection.
- Per-unit historical metadata field assimilated_observations means fusion-selected returns for A only; sensor_statistics CSV labels this explicitly, with no raw estimator update implied.
- Recovery bound0.05m for10 samples is inherited and distinguishes no outage threshold excursion from actual recovery; remaining sensors may prevent any loss. Covariance PSD does not imply calibrated uncertainty under finite particle support.
- Raw full scans/particles retained every8steps plus event boundaries; native packets at every step. Full-step metrics and deterministic seeds allow reconstruction. Timings exclude IO/plots; A generation and casting, B SLAM and sensor-generation/fusion costs reported separately, not a fictitious raw-LiDAR SLAM pipeline.

Run IDs:
- A budget_dual: `stage8_A_100_20261024_210129_164635 stage8_A_101_20261024_210129_871086 stage8_A_102_20261024_210130_613695 stage8_A_103_20261024_210131_315633 stage8_A_104_20261024_210132_026559`
- A budget_single360: `stage8_A_095_20261024_210125_772109 stage8_A_096_20261024_210126_450619 stage8_A_097_20261024_210127_126999 stage8_A_098_20261024_210127_797359 stage8_A_099_20261024_210128_484905`
- A budget_triple: `stage8_A_105_20261024_210132_737280 stage8_A_106_20261024_210133_470530 stage8_A_107_20261024_210134_216314 stage8_A_108_20261024_210134_958763 stage8_A_109_20261024_210135_692730`
- A dual_fov270: `stage8_A_055_20261024_210104_047467 stage8_A_056_20261024_210104_766103 stage8_A_057_20261024_210105_489327 stage8_A_058_20261024_210106_215753 stage8_A_059_20261024_210106_959856`
- A dual_fov360: `stage8_A_060_20261024_210107_682558 stage8_A_061_20261024_210108_381245 stage8_A_062_20261024_210109_078688 stage8_A_063_20261024_210109_773943 stage8_A_064_20261024_210110_479243`
- A dual_front_rear: `stage8_A_005_20261024_210030_517608 stage8_A_006_20261024_210031_217495 stage8_A_007_20261024_210031_919181 stage8_A_008_20261024_210032_617248 stage8_A_009_20261024_210033_324519`
- A dual_front_side: `stage8_A_010_20261024_210034_032782 stage8_A_011_20261024_210034_683111 stage8_A_012_20261024_210035_325101 stage8_A_013_20261024_210035_969782 stage8_A_014_20261024_210036_613771`
- A dual_nonoverlap: `stage8_A_020_20261024_210040_130253 stage8_A_021_20261024_210040_781563 stage8_A_022_20261024_210041_436042 stage8_A_023_20261024_210042_089240 stage8_A_024_20261024_210042_744936`
- A dual_overlap: `stage8_A_015_20261024_210037_269505 stage8_A_016_20261024_210037_842083 stage8_A_017_20261024_210038_414486 stage8_A_018_20261024_210038_980167 stage8_A_019_20261024_210039_548112`
- A fault_bias: `stage8_A_130_20261024_210154_961960 stage8_A_131_20261024_210155_998156 stage8_A_132_20261024_210157_047658 stage8_A_133_20261024_210158_073463 stage8_A_134_20261024_210159_119443`
- A fault_distributed_disabled: `stage8_A_115_20261024_210140_384619 stage8_A_116_20261024_210141_272021 stage8_A_117_20261024_210142_148428 stage8_A_118_20261024_210143_024868 stage8_A_119_20261024_210143_902270`
- A fault_dropout: `stage8_A_140_20261024_210205_217850 stage8_A_141_20261024_210206_232945 stage8_A_142_20261024_210207_207183 stage8_A_143_20261024_210208_183645 stage8_A_144_20261024_210209_178280`
- A fault_front_disabled: `stage8_A_110_20261024_210136_428409 stage8_A_111_20261024_210137_213419 stage8_A_112_20261024_210137_995128 stage8_A_113_20261024_210138_807769 stage8_A_114_20261024_210139_594832`
- A fault_gaussian_matched: `stage8_A_125_20261024_210149_846599 stage8_A_126_20261024_210150_867018 stage8_A_127_20261024_210151_878812 stage8_A_128_20261024_210152_896203 stage8_A_129_20261024_210153_907561`
- A fault_gaussian_nominal: `stage8_A_120_20261024_210144_775163 stage8_A_121_20261024_210145_773667 stage8_A_122_20261024_210146_787202 stage8_A_123_20261024_210147_804364 stage8_A_124_20261024_210148_808457`
- A fault_outliers: `stage8_A_135_20261024_210200_135592 stage8_A_136_20261024_210201_144000 stage8_A_137_20261024_210202_160205 stage8_A_138_20261024_210203_181616 stage8_A_139_20261024_210204_207460`
- A fault_outliers_excluded: `stage8_A_150_20261024_210215_109474 stage8_A_151_20261024_210216_031287 stage8_A_152_20261024_210216_975956 stage8_A_153_20261024_210217_907749 stage8_A_154_20261024_210218_850038`
- A fault_temporary: `stage8_A_145_20261024_210210_183238 stage8_A_146_20261024_210211_285091 stage8_A_147_20261024_210212_251525 stage8_A_148_20261024_210213_197970 stage8_A_149_20261024_210214_153039`
- A overlap_adjacent: `stage8_A_090_20261024_210122_513251 stage8_A_091_20261024_210123_183313 stage8_A_092_20261024_210123_828563 stage8_A_093_20261024_210124_478817 stage8_A_094_20261024_210125_129934`
- A overlap_colocated: `stage8_A_085_20261024_210119_838890 stage8_A_086_20261024_210120_375123 stage8_A_087_20261024_210120_907851 stage8_A_088_20261024_210121_438849 stage8_A_089_20261024_210121_976844`
- A placement_center: `stage8_A_065_20261024_210111_177733 stage8_A_066_20261024_210111_501470 stage8_A_067_20261024_210111_826626 stage8_A_068_20261024_210112_151755 stage8_A_069_20261024_210112_478064`
- A placement_dual_wide: `stage8_A_080_20261024_210116_178704 stage8_A_081_20261024_210116_895944 stage8_A_082_20261024_210117_620008 stage8_A_083_20261024_210118_349841 stage8_A_084_20261024_210119_115053`
- A placement_forward075: `stage8_A_070_20261024_210112_800185 stage8_A_071_20261024_210113_138473 stage8_A_072_20261024_210113_470759 stage8_A_073_20261024_210113_806301 stage8_A_074_20261024_210114_144413`
- A placement_yaw45: `stage8_A_075_20261024_210114_481132 stage8_A_076_20261024_210114_813292 stage8_A_077_20261024_210115_156821 stage8_A_078_20261024_210115_495958 stage8_A_079_20261024_210115_845837`
- A single_fov270: `stage8_A_045_20261024_210100_337557 stage8_A_046_20261024_210100_697683 stage8_A_047_20261024_210101_057896 stage8_A_048_20261024_210101_419790 stage8_A_049_20261024_210101_786807`
- A single_fov360: `stage8_A_050_20261024_210102_150155 stage8_A_051_20261024_210102_552060 stage8_A_052_20261024_210102_925779 stage8_A_053_20261024_210103_299777 stage8_A_054_20261024_210103_671948`
- A single_fov90: `stage8_A_040_20261024_210058_931139 stage8_A_041_20261024_210059_215269 stage8_A_042_20261024_210059_497996 stage8_A_043_20261024_210059_776904 stage8_A_044_20261024_210100_057926`
- A single_front: `stage8_A_000_20261024_210028_883775 stage8_A_001_20261024_210029_208773 stage8_A_002_20261024_210029_537978 stage8_A_003_20261024_210029_863817 stage8_A_004_20261024_210030_192144`
- A triple_distributed: `stage8_A_035_20261024_210053_403774 stage8_A_036_20261024_210054_473663 stage8_A_037_20261024_210055_700399 stage8_A_038_20261024_210056_756586 stage8_A_039_20261024_210057_863298`
- A triple_front_left_right: `stage8_A_025_20261024_210043_408499 stage8_A_026_20261024_210044_392827 stage8_A_027_20261024_210045_366673 stage8_A_028_20261024_210046_350654 stage8_A_029_20261024_210047_331509`
- A triple_front_rear_side: `stage8_A_030_20261024_210048_308914 stage8_A_031_20261024_210049_332263 stage8_A_032_20261024_210050_347898 stage8_A_033_20261024_210051_368128 stage8_A_034_20261024_210052_386829`
- B budget_dual: `stage8_B_255_20261024_210429_129869 stage8_B_256_20261024_210429_830171 stage8_B_257_20261024_210430_538669 stage8_B_258_20261024_210431_240823 stage8_B_259_20261024_210431_950439`
- B budget_single360: `stage8_B_250_20261024_210425_567340 stage8_B_251_20261024_210426_269294 stage8_B_252_20261024_210426_979454 stage8_B_253_20261024_210427_709092 stage8_B_254_20261024_210428_424993`
- B budget_triple: `stage8_B_260_20261024_210432_659597 stage8_B_261_20261024_210433_387181 stage8_B_262_20261024_210434_116711 stage8_B_263_20261024_210434_864851 stage8_B_264_20261024_210435_589740`
- B dual_fov270: `stage8_B_210_20261024_210356_344667 stage8_B_211_20261024_210358_250093 stage8_B_212_20261024_210359_276903 stage8_B_213_20261024_210400_271353 stage8_B_214_20261024_210401_240785`
- B dual_fov360: `stage8_B_215_20261024_210402_209768 stage8_B_216_20261024_210403_383259 stage8_B_217_20261024_210404_557806 stage8_B_218_20261024_210405_689945 stage8_B_219_20261024_210406_828293`
- B dual_front_rear: `stage8_B_160_20261024_210222_431759 stage8_B_161_20261024_210223_154158 stage8_B_162_20261024_210223_886762 stage8_B_163_20261024_210224_619988 stage8_B_164_20261024_210225_338351`
- B dual_front_side: `stage8_B_165_20261024_210226_063170 stage8_B_166_20261024_210226_845393 stage8_B_167_20261024_210227_627244 stage8_B_168_20261024_210228_430706 stage8_B_169_20261024_210229_222648`
- B dual_nonoverlap: `stage8_B_175_20261024_210238_517499 stage8_B_176_20261024_210240_228863 stage8_B_177_20261024_210241_904621 stage8_B_178_20261024_210243_635505 stage8_B_179_20261024_210245_317658`
- B dual_overlap: `stage8_B_170_20261024_210230_036758 stage8_B_171_20261024_210230_741019 stage8_B_172_20261024_210231_401651 stage8_B_173_20261024_210233_352687 stage8_B_174_20261024_210235_940350`
- B fault_bias: `stage8_B_285_20261024_210452_558199 stage8_B_286_20261024_210453_589456 stage8_B_287_20261024_210454_571313 stage8_B_288_20261024_210455_553231 stage8_B_289_20261024_210456_536809`
- B fault_distributed_disabled: `stage8_B_270_20261024_210439_944487 stage8_B_271_20261024_210440_480721 stage8_B_272_20261024_210441_015682 stage8_B_273_20261024_210441_544286 stage8_B_274_20261024_210442_078165`
- B fault_dropout: `stage8_B_295_20261024_210502_615411 stage8_B_296_20261024_210503_507813 stage8_B_297_20261024_210504_396247 stage8_B_298_20261024_210505_290204 stage8_B_299_20261024_210506_174136`
- B fault_front_disabled: `stage8_B_265_20261024_210436_315281 stage8_B_266_20261024_210437_047742 stage8_B_267_20261024_210437_764974 stage8_B_268_20261024_210438_492183 stage8_B_269_20261024_210439_212910`
- B fault_gaussian_matched: `stage8_B_280_20261024_210447_578227 stage8_B_281_20261024_210448_584463 stage8_B_282_20261024_210449_562086 stage8_B_283_20261024_210450_573048 stage8_B_284_20261024_210451_555952`
- B fault_gaussian_nominal: `stage8_B_275_20261024_210442_613243 stage8_B_276_20261024_210443_630234 stage8_B_277_20261024_210444_614365 stage8_B_278_20261024_210445_601376 stage8_B_279_20261024_210446_581814`
- B fault_outliers: `stage8_B_290_20261024_210457_525739 stage8_B_291_20261024_210458_534386 stage8_B_292_20261024_210459_545938 stage8_B_293_20261024_210500_557593 stage8_B_294_20261024_210501_586792`
- B fault_outliers_excluded: `stage8_B_305_20261024_210511_564949 stage8_B_306_20261024_210512_312562 stage8_B_307_20261024_210513_057006 stage8_B_308_20261024_210513_806655 stage8_B_309_20261024_210514_556327`
- B fault_temporary: `stage8_B_300_20261024_210507_062554 stage8_B_301_20261024_210507_972030 stage8_B_302_20261024_210508_863643 stage8_B_303_20261024_210509_779527 stage8_B_304_20261024_210510_669815`
- B overlap_adjacent: `stage8_B_245_20261024_210422_286363 stage8_B_246_20261024_210422_941008 stage8_B_247_20261024_210423_590057 stage8_B_248_20261024_210424_244610 stage8_B_249_20261024_210424_905602`
- B overlap_colocated: `stage8_B_240_20261024_210419_072513 stage8_B_241_20261024_210419_737681 stage8_B_242_20261024_210420_382740 stage8_B_243_20261024_210421_010044 stage8_B_244_20261024_210421_656994`
- B placement_center: `stage8_B_220_20261024_210407_972236 stage8_B_221_20261024_210408_498774 stage8_B_222_20261024_210409_029327 stage8_B_223_20261024_210409_556537 stage8_B_224_20261024_210410_080988`
- B placement_dual_wide: `stage8_B_235_20261024_210415_735922 stage8_B_236_20261024_210416_408747 stage8_B_237_20261024_210417_094103 stage8_B_238_20261024_210417_760923 stage8_B_239_20261024_210418_422916`
- B placement_forward075: `stage8_B_225_20261024_210410_617030 stage8_B_226_20261024_210411_125781 stage8_B_227_20261024_210411_621472 stage8_B_228_20261024_210412_103938 stage8_B_229_20261024_210412_596896`
- B placement_yaw45: `stage8_B_230_20261024_210413_079562 stage8_B_231_20261024_210413_603695 stage8_B_232_20261024_210414_161146 stage8_B_233_20261024_210414_680340 stage8_B_234_20261024_210415_205896`
- B single_fov270: `stage8_B_200_20261024_210338_999981 stage8_B_201_20261024_210339_794928 stage8_B_202_20261024_210340_479807 stage8_B_203_20261024_210341_127669 stage8_B_204_20261024_210341_784154`
- B single_fov360: `stage8_B_205_20261024_210342_452814 stage8_B_206_20261024_210345_174776 stage8_B_207_20261024_210347_959539 stage8_B_208_20261024_210350_759279 stage8_B_209_20261024_210353_403960`
- B single_fov90: `stage8_B_195_20261024_210333_979346 stage8_B_196_20261024_210335_123438 stage8_B_197_20261024_210336_246694 stage8_B_198_20261024_210337_327935 stage8_B_199_20261024_210338_450381`
- B single_front: `stage8_B_155_20261024_210219_782646 stage8_B_156_20261024_210220_312256 stage8_B_157_20261024_210220_839915 stage8_B_158_20261024_210221_367482 stage8_B_159_20261024_210221_897791`
- B triple_distributed: `stage8_B_190_20261024_210324_286498 stage8_B_191_20261024_210327_561726 stage8_B_192_20261024_210328_766827 stage8_B_193_20261024_210329_508964 stage8_B_194_20261024_210331_524917`
- B triple_front_left_right: `stage8_B_180_20261024_210247_109097 stage8_B_181_20261024_210251_016588 stage8_B_182_20261024_210254_433947 stage8_B_183_20261024_210258_207536 stage8_B_184_20261024_210302_225026`
- B triple_front_rear_side: `stage8_B_185_20261024_210306_069832 stage8_B_186_20261024_210309_039457 stage8_B_187_20261024_210312_874806 stage8_B_188_20261024_210316_683270 stage8_B_189_20261024_210320_584429`

Figures/GIFs:
- `results\figures\stage8_01_single_front_geometry_20261024_210026_321136.png`
- `results\figures\stage8_02_dual_front_rear_geometry_20261024_210026_321136.png`
- `results\figures\stage8_03_triple_distributed_geometry_20261024_210026_321136.png`
- `results\figures\stage8_04_mounting_offsets_20261024_210026_321136.png`
- `results\figures\stage8_05_combined_fov_20261024_210026_321136.png`
- `results\figures\stage8_06_overlap_regions_20261024_210026_321136.png`
- `results\figures\stage8_07_raw_scan_aggregation_20261024_210026_321136.png`
- `results\figures\stage8_08_valid_return_fraction_20261024_210026_321136.png`
- `results\figures\stage8_09_sensor_count_coverage_20261024_210026_321136.png`
- `results\figures\stage8_10_sensor_count_localization_20261024_210026_321136.png`
- `results\figures\stage8_11_sensor_count_map_20261024_210026_321136.png`
- `results\figures\stage8_12_sensor_count_runtime_20261024_210026_321136.png`
- `results\figures\stage8_13_fov_sensitivity_20261024_210026_321136.png`
- `results\figures\stage8_14_placement_sensitivity_20261024_210026_321136.png`
- `results\figures\stage8_15_one_sensor_failure_20261024_210026_321136.png`
- `results\figures\stage8_16_faulty_sensor_comparison_20261024_210026_321136.png`
- `results\figures\stage8_17_temporary_failure_recovery_20261024_210026_321136.png`
- `results\figures\stage8_18_ess_resampling_20261024_210026_321136.png`
- `results\figures\stage8_19_multiseed_uncertainty_20261024_210026_321136.png`
- `results\figures\stage8_20_accuracy_cost_tradeoff_20261024_210026_321136.png`
- `results\figures\stage8_robot_lidar_single_front_20261024_210026_321136.gif`
- `results\figures\stage8_robot_lidar_dual_front_rear_20261024_210026_321136.gif`
- `results\figures\stage8_robot_lidar_triple_distributed_20261024_210026_321136.gif`
- `results\figures\stage8_robot_lidar_dual_overlap_20261024_210026_321136.gif`
- `results\figures\stage8_robot_lidar_fault_front_disabled_20261024_210026_321136.gif`
- `results\figures\stage8_robot_lidar_fault_temporary_20261024_210026_321136.gif`

Final acceptance is stored separately in `results\data\stage_8_final_acceptance_audit_20261024_210026_321136.json` after geometric, saved-data, matched-input, rendering, regression and preservation checks.


### Stage8 final reviewed findings - 20261024_210026_321136

Final review: `results\data\stage_8_final_scientific_review_20261024_210026_321136.json`. All20 PNGs and six paired-track GIFs visually inspected; robot movement and rotation verified from actual input histories. Protected cores and all historical scientific artifacts preserved.

Fifteen paired native-data invariance checks passed: single_fov360/budget_single360, dual_front_rear/budget_dual and triple_distributed/budget_triple across seeds101-105 have exactly identical B measurement packets, poses, errors, ESS and resampling despite different beam counts. Thus the known-ID landmark model does not model beam-resolution-dependent extraction. A matched120beam experiment is informative about raw geometry, not evidence of a pure sensor-count gain in a raw-LiDAR SLAM pipeline.

Measured raw wall-bin fractions for baseline one/two/three units were0.0769/0.2104/0.3036 with61/122/183 beams, versus0.2031/0.2075/0.2086 with120 total beams and360deg directional unions. More raw samples explain much of the unbalanced coverage improvement in this scene. B mean position RMSE for120beam layouts was0.028849/0.035956/0.034054m; no monotonic multi-sensor superiority is established.

Timing warning grounded in measured data: B single_fov360 and budget_single360 have identical calculations but mean recorded times1.2520s and0.3333s. Their difference is not a beam-processing effect in B. Single-pass seed timings remain sensitive to unmeasured load/warmup effects, so small Pareto ordering differences are exploratory and do not establish a stable CPU ranking. Native method timings are preserved without replacing or remeasuring them. The360deg wrapper also includes one extra duplicate endpoint calculation internally, removed before measurement fusion.

Covariance overconfidence persists: native FastSLAM nominal95% mixture ellipses include6/20 single_front,4/20 triple_distributed,2/20 dual_fov270 and0/20 faulty-outlier landmarks. Correct Jacobians/PSD do not by themselves establish calibration. Current tests validate the new native model; protected baseline sources remain unchanged, but the EKF adapter uses correlated initialization and is not numerically interchangeable with prior initialization.

Recovery during one front-sensor outage: seeds101/103 RECOVERED,102/105 had no outage threshold violation and met the bound,104 NOT_RECOVERED under the ten-sample0.05m criterion. Left/right data streams were unchanged. Supplied faulty-sensor exclusion is an oracle reference, not an implemented failure detector. These findings motivate calibration/reliability/real-feature-pipeline studies rather than a prematurely selected thesis.


Stage8 model parameter card: `results\data\stage_8_model_parameters_20261024_210026_321136.json`. FastSLAM uses N50, relative motion std0.08 and ESS fraction0.5; native R is sensor-specific. EKF retains fixed per-step Q=diag(0.004^2,0.004^2,0.004^2) in m2,m2,rad2 and the new validated correlated native initializer. The methods share external controls/observations but not identical motion covariance tuning, so mean-error comparisons are descriptive, not claims of optimally tuned superiority.


# Stage9 physical wheel encoder scientific report — 20261024_213908_410193

Authoritative roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf` (46pages,sha256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`), sequential Stage9 pp10–11 and detailed encoder7.1–7.5 pp29–30. User8.1–8.15 mapped to these and explicitly supplementary quantization/calibration/trajectory/runtime studies. Documentation standard p46 followed.

Purpose: determine how physical wheel/encoder/contact errors propagate into odometry and unchanged nominal EKF/FastSLAM. Expected: quantization is bounded in shaft phase; calibration/slip may accumulate drift. No target RMSE injected, monotonic SLAM gain assumed or method forced to win.

Execution coverage:24physical profiles×7trajectories=168 design cells; deterministic cells n1, four stochastic profiles n5=>280 A evaluations. All24 profiles×six required trajectories×five observation/particle seeds, plus three resolution profiles×slow×five=>735 B evaluations. Total1015 scientific runs. Straight10s,arc16s,spin8s,square28s,curved23.2s,long112s,slow20s.

Physical parameter manifest `results\data\stage_9_encoder_configuration_manifest_20261024_213908_410193.json`; master `results\data\stage_9_master_20261024_213908_410193.csv`; statistics `results\data\stage_9_multiseed_statistics_20261024_213908_410193.csv`; resumable manifest `results\data\stage_9_manifest_20261024_213908_410193.json`.

Wheel physics: command radii/track generate wheel angular increments; actual shaft rotation includes only configured motor noise. Ground displacement uses actual radii/track and separate traction multipliers. Encoder counts derive from actual shaft phase; odometry decodes integer counts with calibrated radii/track. Actual ground pose and odometry integrate independently using stable exact midpoint-sinc arc integration.

|Profile,curved route|Encoder RMSE,m|Physical n|FastSLAM mean±sampleSD,m|EKF mean,m|FastSLAM position divergence /5|
|---|---:|---:|---:|---:|---:|
|clean_high|0.000028|1|0.034434±0.009263|0.030122|0|
|resolution_low|0.002669|1|0.019837±0.007465|0.030107|0|
|resolution_medium|0.000243|1|0.025829±0.011486|0.030124|0|
|radius_left_under|4.179896|1|2.756934±0.039282|0.309752|5|
|radius_left_over|4.318081|1|2.936090±0.034282|0.348418|5|
|radius_right_under|4.374371|1|3.071183±0.028125|0.321863|5|
|radius_right_over|4.340167|1|2.799701±0.038590|0.336681|5|
|wheelbase_under|0.175974|1|0.034765±0.011234|0.030094|0|
|wheelbase_over|0.159682|1|0.022129±0.004171|0.030177|0|
|pulse_noise_0.5|0.010305|5|0.025590±0.010444|0.030042|0|
|pulse_noise_1.0|0.013790|5|0.025008±0.011443|0.030319|0|
|motor_noise|0.000055|5|0.021917±0.010151|0.030253|0|
|symmetric_0.05|0.282478|1|0.081353±0.019220|0.059851|0|
|symmetric_0.1|0.569932|1|0.236690±0.006226|0.108579|0|
|symmetric_0.2|1.158163|1|0.655971±0.019884|0.212965|4|
|symmetric_0.4|2.375750|1|1.731664±0.018437|0.411819|5|
|left_slip|6.686865|1|6.408515±0.036805|0.445269|5|
|right_slip|6.020094|1|5.776756±0.015220|0.755291|5|
|unequal_slip|6.081563|1|5.853872±0.013279|0.830715|5|
|varying_slip|0.875281|1|0.559849±0.020904|0.396212|0|
|intermittent_severe|5.090097|1|3.811258±0.037281|0.160701|5|
|severe_symmetric|4.872230|1|4.190755±0.021856|1.056371|5|
|random_slip|6.045530|5|5.753272±2.774304|1.510170|5|
|combined|7.837379|1|7.561290±0.022761|0.800503|5|

Encoder resolution, deterministic physical curved/slow/long route RMSE:

- 48counts/rev: curved=0.002668802m, zero-count fraction=0.0000; slow=0.001613345m, zero-count fraction=0.5500; long=0.002192243m, zero-count fraction=0.0000.
- 360counts/rev: curved=0.000242742m, zero-count fraction=0.0000; slow=0.000220099m, zero-count fraction=0.0000; long=0.000367726m, zero-count fraction=0.0000.
- 4096counts/rev: curved=0.000028345m, zero-count fraction=0.0000; slow=0.000019131m, zero-count fraction=0.0000; long=0.000038381m, zero-count fraction=0.0000.

Calibration and signed straight-motion heading findings:

- radius_left_under: straight positionRMSE=0.596179m, signed final heading error=0.666668rad; spin unwrapped drift=-0.157080rad.
- radius_left_over: straight positionRMSE=0.606071m, signed final heading error=-0.666668rad; spin unwrapped drift=0.157080rad.
- radius_right_under: straight positionRMSE=0.596179m, signed final heading error=-0.666668rad; spin unwrapped drift=-0.157080rad.
- radius_right_over: straight positionRMSE=0.606071m, signed final heading error=0.666668rad; spin unwrapped drift=0.157080rad.
- wheelbase_under: straight positionRMSE=0.000022m, signed final heading error=0.000000rad; spin unwrapped drift=0.330694rad.
- wheelbase_over: straight positionRMSE=0.000022m, signed final heading error=0.000000rad; spin unwrapped drift=-0.299199rad.
- left_slip: straight positionRMSE=2.036482m, signed final heading error=-2.666667rad; spin unwrapped drift=0.628319rad.
- right_slip: straight positionRMSE=2.036482m, signed final heading error=2.666667rad; spin unwrapped drift=0.628319rad.

Long112s results:

- clean_high: encoderRMSE=0.000038m, final drift=0.000055m, distance drift=0.007046m; FastSLAM=0.020371m, EKF=0.021334m.
- resolution_low: encoderRMSE=0.002192m, final drift=0.002879m, distance drift=0.338769m; FastSLAM=0.017450m, EKF=0.021394m.
- pulse_noise_1.0: encoderRMSE=0.011868m, final drift=0.016912m, distance drift=0.015322m; FastSLAM=0.020384m, EKF=0.021523m.
- radius_left_over: encoderRMSE=2.181032m, final drift=2.425246m, distance drift=0.894237m; FastSLAM=0.756692m, EKF=0.072930m.
- symmetric_0.2: encoderRMSE=1.907094m, final drift=1.600031m, distance drift=6.407046m; FastSLAM=0.605051m, EKF=0.157865m.
- left_slip: encoderRMSE=1.529441m, final drift=0.025182m, distance drift=2.830055m; FastSLAM=1.645526m, EKF=0.201244m.
- severe_symmetric: encoderRMSE=1.863733m, final drift=1.502967m, distance drift=25.607046m; FastSLAM=2.144065m, EKF=1.607210m.
- random_slip: encoderRMSE=4.451221m, final drift=5.329333m, distance drift=3.103589m; FastSLAM=4.409551m, EKF=0.881778m.
- combined: encoderRMSE=1.939795m, final drift=1.869176m, distance drift=5.505742m; FastSLAM=2.129124m, EKF=0.238587m.

FastSLAM had lower mean curved-route RMSE than EKF in 6/24 profiles; this is descriptive, not significance. Worst measured FastSLAM curved-profile mean: combined=7.561290m. Fixed nominal particle support may fail to represent large systematic encoder bias; no automatic slip recovery/detection is claimed. Near-perfect high-resolution odometry can outperform SLAM corrupted by noisy observations and mismatched proposal uncertainty.


Covariance diagnostics: inside nominal95% final mixture ellipses / initialized landmarks, dependent descriptive outcomes:
- clean_high: 3/20.
- resolution_low: 8/20.
- resolution_medium: 6/20.
- radius_left_under: 0/20.
- radius_left_over: 0/20.
- radius_right_under: 0/20.
- radius_right_over: 0/20.
- wheelbase_under: 1/20.
- wheelbase_over: 5/20.
- pulse_noise_0.5: 8/20.
- pulse_noise_1.0: 5/20.
- motor_noise: 9/20.
- symmetric_0.05: 1/20.
- symmetric_0.1: 0/20.
- symmetric_0.2: 0/20.
- symmetric_0.4: 0/20.
- left_slip: 0/20.
- right_slip: 0/20.
- unequal_slip: 0/20.
- varying_slip: 0/20.
- intermittent_severe: 0/20.
- severe_symmetric: 0/20.
- random_slip: 0/19.
- combined: 0/20.

Performance: profiler identifies actual FastSLAM update cost (top functions saved). Four116-step probe jobs took 0.640560s sequentially and 0.331599s with two warmed processes; speed ratio=1.932, selected_workers=2. Scheduling-independent outputs matched exactly. BLAS/OMP/MKL threads bounded1 per process.

Measured phase wall times at report creation:
- physical_preparation: 11.529440s
- observation_preparation: 8.225257s
- SLAM_numerical_matrix: 178.413043s
- PNG_GIF_generation: 39.826309s

Full elapsed/active times are finalized in the completed manifest after the final audit; no claim that summed method timings equal whole execution time. Cache reuse, bounded process payloads, buffered outputs, ~32 diagnostic frames/run, no plotting in numerical workers and no core-map-copy changes were applied.

Research questions/advisor discussion: can counts and external residuals distinguish left/right radius miscalibration from traction loss; can a physically derived process covariance represent systematic slip without particle impoverishment; what extra IMU/traction evidence is needed to identify faults; how should quantization and low-speed observability be calibrated? These are candidates, not a selected graduation thesis.

Limitations:
- Longitudinal kinematic slip: ground wheel travel=r*shaft_rotation*(1-rho),rho0..1. No lateral tire forces, inertia, torque limits, terrain friction estimator or automatic slip detector.
- 50mm radii/300mm track/PPR12,90,1024×quadrature4,±5% calibration and selected slip levels are explicit simulation choices; roadmap gives no numerical hardware specifications.
- Commands, shaft rotation, ground motion, integer counts and decoded odometry are distinct. Quantizer rounds cumulative shaft phase, not individual steps. Count noise is rounded Gaussian increment error accumulating as false/missed edges; no counter overflow/timestamp jitter model.
- A deterministic physical cell runs once, stochastic pulse/motor/random-slip cells five times. B has genuine stochastic observation/particle seeds; physical statistics are not falsely replicated five times.
- Slip and motor noise change ground truth physically. Exactly matched GT is claimed only when contact/shaft motion is unchanged; otherwise commands and standardized observation noise draws are matched, not the resulting scene.
- Protected robot-center known-ID landmark model remains0.05m/0.03rad,FOV270deg,max10m. Invalid nonpositive ranges are excluded for both estimators, recorded explicitly. Actual wall LiDAR is a visualization layer only, not feature extraction.
- FastSLAM N50,relative proposal std0.08,ESS0.5 and EKF fixedQ std0.004 are retained nominal models, not encoder-resolution-specific or slip-aware uncertainty. No extra encoder noise or slip is added to decoded ds/dtheta. Poor systematic-slip recovery is an experimental outcome, not silently corrected.
- Abstract reference uses existing IncrementalMotionSensor on COMMAND increments (B noise0.08/0.08; A ideal command integration), not a wheel sensor or historical GT-input Stage3 reproduction. Neither detects slip.
- Position and heading are separate: pure rotation can have zero XY error while heading diverges. Position divergence criterion>1m for10 samples; supplemental heading criterion>0.5rad for10 samples is applied uniformly to saved data, not used to select configurations.
- Map coverage varies with actual geometry; mapRMSE is over initialized known-ID landmarks, mixture covariance not guaranteed calibrated. Drift/meter is null for zero robot-center travel.
- The worker benchmark covers four116-step jobs, not a sequential rerun of the entire matrix. Algorithm method wall time excludes IO/plots/physical generation; total suite elapsed includes resume/report-generation gaps, active phase times are separate.
- One chosen world, seven routes, fixed sensor/particle settings; no universal robustness, hardware accuracy, statistical significance or final thesis selection.

Traceable run IDs:
- A clean_high arc: `stage9_A_0001_20261024_213959_606348`
- A clean_high curved: `stage9_A_0004_20261024_213959_671513`
- A clean_high long: `stage9_A_0005_20261024_213959_699536`
- A clean_high slow: `stage9_A_0006_20261024_213959_830041`
- A clean_high spin: `stage9_A_0002_20261024_213959_627641`
- A clean_high square: `stage9_A_0003_20261024_213959_637569`
- A clean_high straight: `stage9_A_0000_20261024_213959_590955`
- A combined arc: `stage9_A_0274_20261024_214010_849899`
- A combined curved: `stage9_A_0277_20261024_214010_918982`
- A combined long: `stage9_A_0278_20261024_214010_949340`
- A combined slow: `stage9_A_0279_20261024_214011_088366`
- A combined spin: `stage9_A_0275_20261024_214010_871242`
- A combined square: `stage9_A_0276_20261024_214010_883081`
- A combined straight: `stage9_A_0273_20261024_214010_835176`
- A intermittent_severe arc: `stage9_A_0225_20261024_214008_681877`
- A intermittent_severe curved: `stage9_A_0228_20261024_214008_751329`
- A intermittent_severe long: `stage9_A_0229_20261024_214008_780677`
- A intermittent_severe slow: `stage9_A_0230_20261024_214008_915935`
- A intermittent_severe spin: `stage9_A_0226_20261024_214008_704847`
- A intermittent_severe square: `stage9_A_0227_20261024_214008_715608`
- A intermittent_severe straight: `stage9_A_0224_20261024_214008_666168`
- A left_slip arc: `stage9_A_0197_20261024_214007_530762`
- A left_slip curved: `stage9_A_0200_20261024_214007_600523`
- A left_slip long: `stage9_A_0201_20261024_214007_629815`
- A left_slip slow: `stage9_A_0202_20261024_214007_766200`
- A left_slip spin: `stage9_A_0198_20261024_214007_553636`
- A left_slip square: `stage9_A_0199_20261024_214007_565361`
- A left_slip straight: `stage9_A_0196_20261024_214007_515277`
- A motor_noise arc: `stage9_A_0138_20261024_214004_937439 stage9_A_0139_20261024_214004_961052 stage9_A_0140_20261024_214004_985473 stage9_A_0141_20261024_214005_008911 stage9_A_0142_20261024_214005_034495`
- A motor_noise curved: `stage9_A_0153_20261024_214005_337886 stage9_A_0154_20261024_214005_372445 stage9_A_0155_20261024_214005_405251 stage9_A_0156_20261024_214005_440067 stage9_A_0157_20261024_214005_472808`
- A motor_noise long: `stage9_A_0158_20261024_214005_506007 stage9_A_0159_20261024_214005_657408 stage9_A_0160_20261024_214005_813969 stage9_A_0161_20261024_214005_969315 stage9_A_0162_20261024_214006_122045`
- A motor_noise slow: `stage9_A_0163_20261024_214006_275201 stage9_A_0164_20261024_214006_306137 stage9_A_0165_20261024_214006_333972 stage9_A_0166_20261024_214006_362184 stage9_A_0167_20261024_214006_389253`
- A motor_noise spin: `stage9_A_0143_20261024_214005_058904 stage9_A_0144_20261024_214005_071802 stage9_A_0145_20261024_214005_084212 stage9_A_0146_20261024_214005_096555 stage9_A_0147_20261024_214005_108384`
- A motor_noise square: `stage9_A_0148_20261024_214005_121282 stage9_A_0149_20261024_214005_161803 stage9_A_0150_20261024_214005_201748 stage9_A_0151_20261024_214005_240727 stage9_A_0152_20261024_214005_296331`
- A motor_noise straight: `stage9_A_0133_20261024_214004_859680 stage9_A_0134_20261024_214004_875335 stage9_A_0135_20261024_214004_890607 stage9_A_0136_20261024_214004_905974 stage9_A_0137_20261024_214004_921558`
- A pulse_noise_0.5 arc: `stage9_A_0068_20261024_214002_140223 stage9_A_0069_20261024_214002_161371 stage9_A_0070_20261024_214002_182364 stage9_A_0071_20261024_214002_203181 stage9_A_0072_20261024_214002_224004`
- A pulse_noise_0.5 curved: `stage9_A_0083_20261024_214002_474609 stage9_A_0084_20261024_214002_503454 stage9_A_0085_20261024_214002_532703 stage9_A_0086_20261024_214002_562225 stage9_A_0087_20261024_214002_593611`
- A pulse_noise_0.5 long: `stage9_A_0088_20261024_214002_624357 stage9_A_0089_20261024_214002_765176 stage9_A_0090_20261024_214002_901452 stage9_A_0091_20261024_214003_046311 stage9_A_0092_20261024_214003_181893`
- A pulse_noise_0.5 slow: `stage9_A_0093_20261024_214003_327506 stage9_A_0094_20261024_214003_355657 stage9_A_0095_20261024_214003_382595 stage9_A_0096_20261024_214003_408684 stage9_A_0097_20261024_214003_434965`
- A pulse_noise_0.5 spin: `stage9_A_0073_20261024_214002_245302 stage9_A_0074_20261024_214002_255339 stage9_A_0075_20261024_214002_265731 stage9_A_0076_20261024_214002_275749 stage9_A_0077_20261024_214002_286339`
- A pulse_noise_0.5 square: `stage9_A_0078_20261024_214002_297021 stage9_A_0079_20261024_214002_332618 stage9_A_0080_20261024_214002_367910 stage9_A_0081_20261024_214002_403281 stage9_A_0082_20261024_214002_439410`
- A pulse_noise_0.5 straight: `stage9_A_0063_20261024_214002_065336 stage9_A_0064_20261024_214002_080641 stage9_A_0065_20261024_214002_095936 stage9_A_0066_20261024_214002_110927 stage9_A_0067_20261024_214002_125916`
- A pulse_noise_1.0 arc: `stage9_A_0103_20261024_214003_532161 stage9_A_0104_20261024_214003_553568 stage9_A_0105_20261024_214003_574396 stage9_A_0106_20261024_214003_596139 stage9_A_0107_20261024_214003_617358`
- A pulse_noise_1.0 curved: `stage9_A_0118_20261024_214003_874965 stage9_A_0119_20261024_214003_905791 stage9_A_0120_20261024_214003_937485 stage9_A_0121_20261024_214003_968207 stage9_A_0122_20261024_214003_997209`
- A pulse_noise_1.0 long: `stage9_A_0123_20261024_214004_025643 stage9_A_0124_20261024_214004_160935 stage9_A_0125_20261024_214004_303144 stage9_A_0126_20261024_214004_440856 stage9_A_0127_20261024_214004_582109`
- A pulse_noise_1.0 slow: `stage9_A_0128_20261024_214004_720798 stage9_A_0129_20261024_214004_751154 stage9_A_0130_20261024_214004_778798 stage9_A_0131_20261024_214004_805389 stage9_A_0132_20261024_214004_832724`
- A pulse_noise_1.0 spin: `stage9_A_0108_20261024_214003_638886 stage9_A_0109_20261024_214003_649472 stage9_A_0110_20261024_214003_659710 stage9_A_0111_20261024_214003_670489 stage9_A_0112_20261024_214003_681032`
- A pulse_noise_1.0 square: `stage9_A_0113_20261024_214003_691653 stage9_A_0114_20261024_214003_727515 stage9_A_0115_20261024_214003_763128 stage9_A_0116_20261024_214003_798991 stage9_A_0117_20261024_214003_834368`
- A pulse_noise_1.0 straight: `stage9_A_0098_20261024_214003_460972 stage9_A_0099_20261024_214003_475043 stage9_A_0100_20261024_214003_489472 stage9_A_0101_20261024_214003_503823 stage9_A_0102_20261024_214003_517856`
- A radius_left_over arc: `stage9_A_0029_20261024_214000_681676`
- A radius_left_over curved: `stage9_A_0032_20261024_214000_749961`
- A radius_left_over long: `stage9_A_0033_20261024_214000_791907`
- A radius_left_over slow: `stage9_A_0034_20261024_214000_928044`
- A radius_left_over spin: `stage9_A_0030_20261024_214000_704014`
- A radius_left_over square: `stage9_A_0031_20261024_214000_714905`
- A radius_left_over straight: `stage9_A_0028_20261024_214000_665571`
- A radius_left_under arc: `stage9_A_0022_20261024_214000_398855`
- A radius_left_under curved: `stage9_A_0025_20261024_214000_470650`
- A radius_left_under long: `stage9_A_0026_20261024_214000_499346`
- A radius_left_under slow: `stage9_A_0027_20261024_214000_634575`
- A radius_left_under spin: `stage9_A_0023_20261024_214000_421174`
- A radius_left_under square: `stage9_A_0024_20261024_214000_433544`
- A radius_left_under straight: `stage9_A_0021_20261024_214000_381877`
- A radius_right_over arc: `stage9_A_0043_20261024_214001_252574`
- A radius_right_over curved: `stage9_A_0046_20261024_214001_321651`
- A radius_right_over long: `stage9_A_0047_20261024_214001_349898`
- A radius_right_over slow: `stage9_A_0048_20261024_214001_498435`
- A radius_right_over spin: `stage9_A_0044_20261024_214001_274937`
- A radius_right_over square: `stage9_A_0045_20261024_214001_286788`
- A radius_right_over straight: `stage9_A_0042_20261024_214001_236118`
- A radius_right_under arc: `stage9_A_0036_20261024_214000_972568`
- A radius_right_under curved: `stage9_A_0039_20261024_214001_042171`
- A radius_right_under long: `stage9_A_0040_20261024_214001_071504`
- A radius_right_under slow: `stage9_A_0041_20261024_214001_207558`
- A radius_right_under spin: `stage9_A_0037_20261024_214000_995596`
- A radius_right_under square: `stage9_A_0038_20261024_214001_006807`
- A radius_right_under straight: `stage9_A_0035_20261024_214000_956475`
- A random_slip arc: `stage9_A_0243_20261024_214009_294791 stage9_A_0244_20261024_214009_318509 stage9_A_0245_20261024_214009_342445 stage9_A_0246_20261024_214009_366514 stage9_A_0247_20261024_214009_389900`
- A random_slip curved: `stage9_A_0258_20261024_214009_707360 stage9_A_0259_20261024_214009_740037 stage9_A_0260_20261024_214009_795888 stage9_A_0261_20261024_214009_831050 stage9_A_0262_20261024_214009_865715`
- A random_slip long: `stage9_A_0263_20261024_214009_903129 stage9_A_0264_20261024_214010_059169 stage9_A_0265_20261024_214010_216315 stage9_A_0266_20261024_214010_373134 stage9_A_0267_20261024_214010_530793`
- A random_slip slow: `stage9_A_0268_20261024_214010_684694 stage9_A_0269_20261024_214010_716982 stage9_A_0270_20261024_214010_746780 stage9_A_0271_20261024_214010_776443 stage9_A_0272_20261024_214010_805282`
- A random_slip spin: `stage9_A_0248_20261024_214009_414895 stage9_A_0249_20261024_214009_426802 stage9_A_0250_20261024_214009_439675 stage9_A_0251_20261024_214009_451535 stage9_A_0252_20261024_214009_463487`
- A random_slip square: `stage9_A_0253_20261024_214009_475224 stage9_A_0254_20261024_214009_515068 stage9_A_0255_20261024_214009_554850 stage9_A_0256_20261024_214009_627357 stage9_A_0257_20261024_214009_668107`
- A random_slip straight: `stage9_A_0238_20261024_214009_214907 stage9_A_0239_20261024_214009_231358 stage9_A_0240_20261024_214009_247616 stage9_A_0241_20261024_214009_263878 stage9_A_0242_20261024_214009_279196`
- A resolution_low arc: `stage9_A_0008_20261024_213959_872319`
- A resolution_low curved: `stage9_A_0011_20261024_213959_938006`
- A resolution_low long: `stage9_A_0012_20261024_213959_965257`
- A resolution_low slow: `stage9_A_0013_20261024_214000_092309`
- A resolution_low spin: `stage9_A_0009_20261024_213959_894904`
- A resolution_low square: `stage9_A_0010_20261024_213959_904908`
- A resolution_low straight: `stage9_A_0007_20261024_213959_857392`
- A resolution_medium arc: `stage9_A_0015_20261024_214000_134747`
- A resolution_medium curved: `stage9_A_0018_20261024_214000_201135`
- A resolution_medium long: `stage9_A_0019_20261024_214000_228336`
- A resolution_medium slow: `stage9_A_0020_20261024_214000_354815`
- A resolution_medium spin: `stage9_A_0016_20261024_214000_156925`
- A resolution_medium square: `stage9_A_0017_20261024_214000_167438`
- A resolution_medium straight: `stage9_A_0014_20261024_214000_119315`
- A right_slip arc: `stage9_A_0204_20261024_214007_817906`
- A right_slip curved: `stage9_A_0207_20261024_214007_892181`
- A right_slip long: `stage9_A_0208_20261024_214007_921186`
- A right_slip slow: `stage9_A_0209_20261024_214008_057457`
- A right_slip spin: `stage9_A_0205_20261024_214007_846196`
- A right_slip square: `stage9_A_0206_20261024_214007_857238`
- A right_slip straight: `stage9_A_0203_20261024_214007_795992`
- A severe_symmetric arc: `stage9_A_0232_20261024_214008_959208`
- A severe_symmetric curved: `stage9_A_0235_20261024_214009_027872`
- A severe_symmetric long: `stage9_A_0236_20261024_214009_056253`
- A severe_symmetric slow: `stage9_A_0237_20261024_214009_186107`
- A severe_symmetric spin: `stage9_A_0233_20261024_214008_983274`
- A severe_symmetric square: `stage9_A_0234_20261024_214008_993791`
- A severe_symmetric straight: `stage9_A_0231_20261024_214008_945766`
- A symmetric_0.05 arc: `stage9_A_0169_20261024_214006_431292`
- A symmetric_0.05 curved: `stage9_A_0172_20261024_214006_498663`
- A symmetric_0.05 long: `stage9_A_0173_20261024_214006_527846`
- A symmetric_0.05 slow: `stage9_A_0174_20261024_214006_663513`
- A symmetric_0.05 spin: `stage9_A_0170_20261024_214006_453799`
- A symmetric_0.05 square: `stage9_A_0171_20261024_214006_464014`
- A symmetric_0.05 straight: `stage9_A_0168_20261024_214006_416990`
- A symmetric_0.1 arc: `stage9_A_0176_20261024_214006_708486`
- A symmetric_0.1 curved: `stage9_A_0179_20261024_214006_778593`
- A symmetric_0.1 long: `stage9_A_0180_20261024_214006_807713`
- A symmetric_0.1 slow: `stage9_A_0181_20261024_214006_939235`
- A symmetric_0.1 spin: `stage9_A_0177_20261024_214006_731988`
- A symmetric_0.1 square: `stage9_A_0178_20261024_214006_742299`
- A symmetric_0.1 straight: `stage9_A_0175_20261024_214006_691493`
- A symmetric_0.2 arc: `stage9_A_0183_20261024_214006_982253`
- A symmetric_0.2 curved: `stage9_A_0186_20261024_214007_050651`
- A symmetric_0.2 long: `stage9_A_0187_20261024_214007_079355`
- A symmetric_0.2 slow: `stage9_A_0188_20261024_214007_213058`
- A symmetric_0.2 spin: `stage9_A_0184_20261024_214007_005521`
- A symmetric_0.2 square: `stage9_A_0185_20261024_214007_016059`
- A symmetric_0.2 straight: `stage9_A_0182_20261024_214006_968060`
- A symmetric_0.4 arc: `stage9_A_0190_20261024_214007_257943`
- A symmetric_0.4 curved: `stage9_A_0193_20261024_214007_327113`
- A symmetric_0.4 long: `stage9_A_0194_20261024_214007_355132`
- A symmetric_0.4 slow: `stage9_A_0195_20261024_214007_486955`
- A symmetric_0.4 spin: `stage9_A_0191_20261024_214007_282597`
- A symmetric_0.4 square: `stage9_A_0192_20261024_214007_292817`
- A symmetric_0.4 straight: `stage9_A_0189_20261024_214007_240889`
- A unequal_slip arc: `stage9_A_0211_20261024_214008_103883`
- A unequal_slip curved: `stage9_A_0214_20261024_214008_173466`
- A unequal_slip long: `stage9_A_0215_20261024_214008_202522`
- A unequal_slip slow: `stage9_A_0216_20261024_214008_337071`
- A unequal_slip spin: `stage9_A_0212_20261024_214008_127437`
- A unequal_slip square: `stage9_A_0213_20261024_214008_138666`
- A unequal_slip straight: `stage9_A_0210_20261024_214008_087777`
- A varying_slip arc: `stage9_A_0218_20261024_214008_382749`
- A varying_slip curved: `stage9_A_0221_20261024_214008_455990`
- A varying_slip long: `stage9_A_0222_20261024_214008_487599`
- A varying_slip slow: `stage9_A_0223_20261024_214008_635489`
- A varying_slip spin: `stage9_A_0219_20261024_214008_406544`
- A varying_slip square: `stage9_A_0220_20261024_214008_418144`
- A varying_slip straight: `stage9_A_0217_20261024_214008_367519`
- A wheelbase_over arc: `stage9_A_0057_20261024_214001_810046`
- A wheelbase_over curved: `stage9_A_0060_20261024_214001_878473`
- A wheelbase_over long: `stage9_A_0061_20261024_214001_906441`
- A wheelbase_over slow: `stage9_A_0062_20261024_214002_036249`
- A wheelbase_over spin: `stage9_A_0058_20261024_214001_834237`
- A wheelbase_over square: `stage9_A_0059_20261024_214001_844473`
- A wheelbase_over straight: `stage9_A_0056_20261024_214001_793264`
- A wheelbase_under arc: `stage9_A_0050_20261024_214001_541032`
- A wheelbase_under curved: `stage9_A_0053_20261024_214001_606750`
- A wheelbase_under long: `stage9_A_0054_20261024_214001_635101`
- A wheelbase_under slow: `stage9_A_0055_20261024_214001_766197`
- A wheelbase_under spin: `stage9_A_0051_20261024_214001_563072`
- A wheelbase_under square: `stage9_A_0052_20261024_214001_572953`
- A wheelbase_under straight: `stage9_A_0049_20261024_214001_526539`
- B clean_high arc: `stage9_B_0285_20261024_214023_508637 stage9_B_0286_20261024_214023_670997 stage9_B_0287_20261024_214023_712645 stage9_B_0288_20261024_214023_880509 stage9_B_0289_20261024_214023_917829`
- B clean_high curved: `stage9_B_0300_20261024_214025_122367 stage9_B_0301_20261024_214025_369337 stage9_B_0302_20261024_214025_502588 stage9_B_0303_20261024_214025_748498 stage9_B_0304_20261024_214025_871746`
- B clean_high long: `stage9_B_0305_20261024_214026_112517 stage9_B_0306_20261024_214026_236463 stage9_B_0307_20261024_214026_472294 stage9_B_0308_20261024_214026_601341 stage9_B_0309_20261024_214027_729711`
- B clean_high slow: `stage9_B_0310_20261024_214027_864257 stage9_B_0311_20261024_214028_977879 stage9_B_0312_20261024_214029_126512 stage9_B_0313_20261024_214029_419293 stage9_B_0314_20261024_214029_712571`
- B clean_high spin: `stage9_B_0290_20261024_214024_114966 stage9_B_0291_20261024_214024_151253 stage9_B_0292_20261024_214024_325605 stage9_B_0293_20261024_214024_363116 stage9_B_0294_20261024_214024_456735`
- B clean_high square: `stage9_B_0295_20261024_214024_494419 stage9_B_0296_20261024_214024_595072 stage9_B_0297_20261024_214024_632059 stage9_B_0298_20261024_214024_722756 stage9_B_0299_20261024_214025_009231`
- B clean_high straight: `stage9_B_0280_20261024_214023_282409 stage9_B_0281_20261024_214023_282485 stage9_B_0282_20261024_214023_282510 stage9_B_0283_20261024_214023_282533 stage9_B_0284_20261024_214023_471694`
- B combined arc: `stage9_B_0990_20261024_214313_196258 stage9_B_0991_20261024_214313_437635 stage9_B_0992_20261024_214313_682391 stage9_B_0993_20261024_214313_954178 stage9_B_0994_20261024_214314_135387`
- B combined curved: `stage9_B_1005_20261024_214315_504834 stage9_B_1006_20261024_214315_922255 stage9_B_1007_20261024_214315_966092 stage9_B_1008_20261024_214316_299274 stage9_B_1009_20261024_214316_385195`
- B combined long: `stage9_B_1010_20261024_214316_656022 stage9_B_1011_20261024_214316_739738 stage9_B_1012_20261024_214317_016603 stage9_B_1013_20261024_214317_092793 stage9_B_1014_20261024_214318_628978`
- B combined spin: `stage9_B_0995_20261024_214314_227665 stage9_B_0996_20261024_214314_401592 stage9_B_0997_20261024_214314_490100 stage9_B_0998_20261024_214314_643886 stage9_B_0999_20261024_214314_689025`
- B combined square: `stage9_B_1000_20261024_214314_804170 stage9_B_1001_20261024_214314_851459 stage9_B_1002_20261024_214314_964173 stage9_B_1003_20261024_214315_006388 stage9_B_1004_20261024_214315_460217`
- B combined straight: `stage9_B_0985_20261024_214310_972469 stage9_B_0986_20261024_214312_340172 stage9_B_0987_20261024_214312_488153 stage9_B_0988_20261024_214312_726389 stage9_B_0989_20261024_214312_967098`
- B intermittent_severe arc: `stage9_B_0900_20261024_214250_399350 stage9_B_0901_20261024_214250_648295 stage9_B_0902_20261024_214250_898940 stage9_B_0903_20261024_214251_162173 stage9_B_0904_20261024_214251_248303`
- B intermittent_severe curved: `stage9_B_0915_20261024_214252_617334 stage9_B_0916_20261024_214253_000467 stage9_B_0917_20261024_214253_060969 stage9_B_0918_20261024_214253_442418 stage9_B_0919_20261024_214253_485958`
- B intermittent_severe long: `stage9_B_0920_20261024_214253_800373 stage9_B_0921_20261024_214253_843921 stage9_B_0922_20261024_214254_160275 stage9_B_0923_20261024_214254_203986 stage9_B_0924_20261024_214255_549627`
- B intermittent_severe spin: `stage9_B_0905_20261024_214251_424551 stage9_B_0906_20261024_214251_520801 stage9_B_0907_20261024_214251_690748 stage9_B_0908_20261024_214251_779459 stage9_B_0909_20261024_214251_840114`
- B intermittent_severe square: `stage9_B_0910_20261024_214251_927022 stage9_B_0911_20261024_214251_986885 stage9_B_0912_20261024_214252_075580 stage9_B_0913_20261024_214252_133931 stage9_B_0914_20261024_214252_557363`
- B intermittent_severe straight: `stage9_B_0895_20261024_214248_115859 stage9_B_0896_20261024_214249_628824 stage9_B_0897_20261024_214249_700406 stage9_B_0898_20261024_214249_943242 stage9_B_0899_20261024_214250_171239`
- B left_slip arc: `stage9_B_0780_20261024_214222_620310 stage9_B_0781_20261024_214222_845079 stage9_B_0782_20261024_214223_071416 stage9_B_0783_20261024_214223_346195 stage9_B_0784_20261024_214223_597544`
- B left_slip curved: `stage9_B_0795_20261024_214224_933468 stage9_B_0796_20261024_214225_292448 stage9_B_0797_20261024_214225_431030 stage9_B_0798_20261024_214225_735950 stage9_B_0799_20261024_214225_781771`
- B left_slip long: `stage9_B_0800_20261024_214226_087325 stage9_B_0801_20261024_214226_130848 stage9_B_0802_20261024_214226_442410 stage9_B_0803_20261024_214226_486338 stage9_B_0804_20261024_214227_981560`
- B left_slip spin: `stage9_B_0785_20261024_214223_639925 stage9_B_0786_20261024_214223_867682 stage9_B_0787_20261024_214223_911257 stage9_B_0788_20261024_214224_039268 stage9_B_0789_20261024_214224_146098`
- B left_slip square: `stage9_B_0790_20261024_214224_189433 stage9_B_0791_20261024_214224_284990 stage9_B_0792_20261024_214224_334886 stage9_B_0793_20261024_214224_475275 stage9_B_0794_20261024_214224_825851`
- B left_slip straight: `stage9_B_0775_20261024_214220_321847 stage9_B_0776_20261024_214221_913587 stage9_B_0777_20261024_214221_968159 stage9_B_0778_20261024_214222_187585 stage9_B_0779_20261024_214222_410485`
- B motor_noise arc: `stage9_B_0630_20261024_214143_907886 stage9_B_0631_20261024_214144_139446 stage9_B_0632_20261024_214144_371911 stage9_B_0633_20261024_214144_620987 stage9_B_0634_20261024_214144_663818`
- B motor_noise curved: `stage9_B_0645_20261024_214146_028507 stage9_B_0646_20261024_214146_283727 stage9_B_0647_20261024_214146_461137 stage9_B_0648_20261024_214146_721429 stage9_B_0649_20261024_214146_879019`
- B motor_noise long: `stage9_B_0650_20261024_214147_140278 stage9_B_0651_20261024_214147_299993 stage9_B_0652_20261024_214147_577125 stage9_B_0653_20261024_214147_738160 stage9_B_0654_20261024_214149_020218`
- B motor_noise spin: `stage9_B_0635_20261024_214144_875636 stage9_B_0636_20261024_214144_917491 stage9_B_0637_20261024_214145_118904 stage9_B_0638_20261024_214145_118969 stage9_B_0639_20261024_214145_269298`
- B motor_noise square: `stage9_B_0640_20261024_214145_310953 stage9_B_0641_20261024_214145_429527 stage9_B_0642_20261024_214145_478954 stage9_B_0643_20261024_214145_601271 stage9_B_0644_20261024_214145_863820`
- B motor_noise straight: `stage9_B_0625_20261024_214141_721592 stage9_B_0626_20261024_214143_117513 stage9_B_0627_20261024_214143_199505 stage9_B_0628_20261024_214143_434803 stage9_B_0629_20261024_214143_658654`
- B pulse_noise_0.5 arc: `stage9_B_0570_20261024_214128_343422 stage9_B_0571_20261024_214128_567580 stage9_B_0572_20261024_214128_787957 stage9_B_0573_20261024_214129_044529 stage9_B_0574_20261024_214129_085609`
- B pulse_noise_0.5 curved: `stage9_B_0585_20261024_214130_446047 stage9_B_0586_20261024_214130_745155 stage9_B_0587_20261024_214130_857161 stage9_B_0588_20261024_214131_169192 stage9_B_0589_20261024_214131_334638`
- B pulse_noise_0.5 long: `stage9_B_0590_20261024_214131_662851 stage9_B_0591_20261024_214131_813740 stage9_B_0592_20261024_214132_125883 stage9_B_0593_20261024_214132_262204 stage9_B_0594_20261024_214133_560619`
- B pulse_noise_0.5 spin: `stage9_B_0575_20261024_214129_297358 stage9_B_0576_20261024_214129_338681 stage9_B_0577_20261024_214129_545280 stage9_B_0578_20261024_214129_592736 stage9_B_0579_20261024_214129_700868`
- B pulse_noise_0.5 square: `stage9_B_0580_20261024_214129_741185 stage9_B_0581_20261024_214129_852856 stage9_B_0582_20261024_214129_899338 stage9_B_0583_20261024_214130_001030 stage9_B_0584_20261024_214130_332466`
- B pulse_noise_0.5 straight: `stage9_B_0565_20261024_214126_285044 stage9_B_0566_20261024_214127_645024 stage9_B_0567_20261024_214127_688630 stage9_B_0568_20261024_214127_911457 stage9_B_0569_20261024_214128_126668`
- B pulse_noise_1.0 arc: `stage9_B_0600_20261024_214135_778078 stage9_B_0601_20261024_214136_025147 stage9_B_0602_20261024_214136_281932 stage9_B_0603_20261024_214136_568260 stage9_B_0604_20261024_214136_624907`
- B pulse_noise_1.0 curved: `stage9_B_0615_20261024_214138_242744 stage9_B_0616_20261024_214138_544768 stage9_B_0617_20261024_214138_721706 stage9_B_0618_20261024_214139_035835 stage9_B_0619_20261024_214139_210984`
- B pulse_noise_1.0 long: `stage9_B_0620_20261024_214139_556694 stage9_B_0621_20261024_214139_693630 stage9_B_0622_20261024_214139_992250 stage9_B_0623_20261024_214140_142025 stage9_B_0624_20261024_214141_573014`
- B pulse_noise_1.0 spin: `stage9_B_0605_20261024_214136_903855 stage9_B_0606_20261024_214136_965788 stage9_B_0607_20261024_214137_197957 stage9_B_0608_20261024_214137_253689 stage9_B_0609_20261024_214137_386063`
- B pulse_noise_1.0 square: `stage9_B_0610_20261024_214137_431595 stage9_B_0611_20261024_214137_567663 stage9_B_0612_20261024_214137_616663 stage9_B_0613_20261024_214137_747074 stage9_B_0614_20261024_214138_045487`
- B pulse_noise_1.0 straight: `stage9_B_0595_20261024_214133_694546 stage9_B_0596_20261024_214135_001139 stage9_B_0597_20261024_214135_127744 stage9_B_0598_20261024_214135_344974 stage9_B_0599_20261024_214135_563356`
- B radius_left_over arc: `stage9_B_0420_20261024_214051_809049 stage9_B_0421_20261024_214052_012864 stage9_B_0422_20261024_214052_215928 stage9_B_0423_20261024_214052_461293 stage9_B_0424_20261024_214052_640774`
- B radius_left_over curved: `stage9_B_0435_20261024_214053_889012 stage9_B_0436_20261024_214054_217409 stage9_B_0437_20261024_214054_258460 stage9_B_0438_20261024_214054_618922 stage9_B_0439_20261024_214054_676298`
- B radius_left_over long: `stage9_B_0440_20261024_214055_042474 stage9_B_0441_20261024_214055_098976 stage9_B_0442_20261024_214055_465363 stage9_B_0443_20261024_214055_516939 stage9_B_0444_20261024_214056_978100`
- B radius_left_over spin: `stage9_B_0425_20261024_214052_694977 stage9_B_0426_20261024_214052_885079 stage9_B_0427_20261024_214052_957983 stage9_B_0428_20261024_214053_101313 stage9_B_0429_20261024_214053_142750`
- B radius_left_over square: `stage9_B_0430_20261024_214053_240208 stage9_B_0431_20261024_214053_282757 stage9_B_0432_20261024_214053_377648 stage9_B_0433_20261024_214053_417339 stage9_B_0434_20261024_214053_849104`
- B radius_left_over straight: `stage9_B_0415_20261024_214049_736739 stage9_B_0416_20261024_214051_165308 stage9_B_0417_20261024_214051_205267 stage9_B_0418_20261024_214051_396259 stage9_B_0419_20261024_214051_599132`
- B radius_left_under arc: `stage9_B_0390_20261024_214045_037184 stage9_B_0391_20261024_214045_080953 stage9_B_0392_20261024_214045_245904 stage9_B_0393_20261024_214045_287238 stage9_B_0394_20261024_214045_485407`
- B radius_left_under curved: `stage9_B_0405_20261024_214046_635376 stage9_B_0406_20261024_214046_991224 stage9_B_0407_20261024_214047_031007 stage9_B_0408_20261024_214047_391950 stage9_B_0409_20261024_214047_451804`
- B radius_left_under long: `stage9_B_0410_20261024_214047_809438 stage9_B_0411_20261024_214047_857169 stage9_B_0412_20261024_214048_216558 stage9_B_0413_20261024_214048_262517 stage9_B_0414_20261024_214049_696321`
- B radius_left_under spin: `stage9_B_0395_20261024_214045_524555 stage9_B_0396_20261024_214045_711265 stage9_B_0397_20261024_214045_751422 stage9_B_0398_20261024_214045_874985 stage9_B_0399_20261024_214045_939323`
- B radius_left_under square: `stage9_B_0400_20261024_214046_006830 stage9_B_0401_20261024_214046_073169 stage9_B_0402_20261024_214046_138763 stage9_B_0403_20261024_214046_201882 stage9_B_0404_20261024_214046_588954`
- B radius_left_under straight: `stage9_B_0385_20261024_214044_235050 stage9_B_0386_20261024_214044_529836 stage9_B_0387_20261024_214044_635405 stage9_B_0388_20261024_214044_826695 stage9_B_0389_20261024_214044_865889`
- B radius_right_over arc: `stage9_B_0480_20261024_214106_520664 stage9_B_0481_20261024_214106_732728 stage9_B_0482_20261024_214106_943610 stage9_B_0483_20261024_214107_194480 stage9_B_0484_20261024_214107_394336`
- B radius_right_over curved: `stage9_B_0495_20261024_214108_589133 stage9_B_0496_20261024_214109_018090 stage9_B_0497_20261024_214109_062987 stage9_B_0498_20261024_214109_429661 stage9_B_0499_20261024_214109_472978`
- B radius_right_over long: `stage9_B_0500_20261024_214109_865461 stage9_B_0501_20261024_214109_908385 stage9_B_0502_20261024_214110_293621 stage9_B_0503_20261024_214110_334068 stage9_B_0504_20261024_214111_830969`
- B radius_right_over spin: `stage9_B_0485_20261024_214107_442997 stage9_B_0486_20261024_214107_637844 stage9_B_0487_20261024_214107_685442 stage9_B_0488_20261024_214107_830274 stage9_B_0489_20261024_214107_879837`
- B radius_right_over square: `stage9_B_0490_20261024_214107_970975 stage9_B_0491_20261024_214108_015410 stage9_B_0492_20261024_214108_107601 stage9_B_0493_20261024_214108_149680 stage9_B_0494_20261024_214108_547689`
- B radius_right_over straight: `stage9_B_0475_20261024_214104_375862 stage9_B_0476_20261024_214105_853124 stage9_B_0477_20261024_214105_894828 stage9_B_0478_20261024_214106_103610 stage9_B_0479_20261024_214106_312207`
- B radius_right_under arc: `stage9_B_0450_20261024_214059_132483 stage9_B_0451_20261024_214059_337682 stage9_B_0452_20261024_214059_553609 stage9_B_0453_20261024_214059_810201 stage9_B_0454_20261024_214059_944149`
- B radius_right_under curved: `stage9_B_0465_20261024_214101_173578 stage9_B_0466_20261024_214101_545946 stage9_B_0467_20261024_214101_587488 stage9_B_0468_20261024_214101_951910 stage9_B_0469_20261024_214101_992708`
- B radius_right_under long: `stage9_B_0470_20261024_214102_367728 stage9_B_0471_20261024_214102_409635 stage9_B_0472_20261024_214102_781868 stage9_B_0473_20261024_214102_821448 stage9_B_0474_20261024_214104_334078`
- B radius_right_under spin: `stage9_B_0455_20261024_214100_047266 stage9_B_0456_20261024_214100_183729 stage9_B_0457_20261024_214100_303001 stage9_B_0458_20261024_214100_421420 stage9_B_0459_20261024_214100_464344`
- B radius_right_under square: `stage9_B_0460_20261024_214100_556956 stage9_B_0461_20261024_214100_599339 stage9_B_0462_20261024_214100_700491 stage9_B_0463_20261024_214100_740316 stage9_B_0464_20261024_214101_131802`
- B radius_right_under straight: `stage9_B_0445_20261024_214057_021745 stage9_B_0446_20261024_214058_439230 stage9_B_0447_20261024_214058_488277 stage9_B_0448_20261024_214058_722233 stage9_B_0449_20261024_214058_928169`
- B random_slip arc: `stage9_B_0960_20261024_214305_482195 stage9_B_0961_20261024_214305_712314 stage9_B_0962_20261024_214305_905199 stage9_B_0963_20261024_214306_211114 stage9_B_0964_20261024_214306_510953`
- B random_slip curved: `stage9_B_0975_20261024_214307_882015 stage9_B_0976_20261024_214308_205530 stage9_B_0977_20261024_214308_360746 stage9_B_0978_20261024_214308_648583 stage9_B_0979_20261024_214308_735056`
- B random_slip long: `stage9_B_0980_20261024_214308_973519 stage9_B_0981_20261024_214309_082992 stage9_B_0982_20261024_214309_421502 stage9_B_0983_20261024_214309_468403 stage9_B_0984_20261024_214310_848888`
- B random_slip spin: `stage9_B_0965_20261024_214306_556590 stage9_B_0966_20261024_214306_816039 stage9_B_0967_20261024_214306_860167 stage9_B_0968_20261024_214306_987064 stage9_B_0969_20261024_214307_140808`
- B random_slip square: `stage9_B_0970_20261024_214307_185880 stage9_B_0971_20261024_214307_295867 stage9_B_0972_20261024_214307_341651 stage9_B_0973_20261024_214307_441894 stage9_B_0974_20261024_214307_807465`
- B random_slip straight: `stage9_B_0955_20261024_214303_452260 stage9_B_0956_20261024_214304_941188 stage9_B_0957_20261024_214304_983539 stage9_B_0958_20261024_214305_137190 stage9_B_0959_20261024_214305_332059`
- B resolution_low arc: `stage9_B_0320_20261024_214030_680091 stage9_B_0321_20261024_214030_723734 stage9_B_0322_20261024_214030_868146 stage9_B_0323_20261024_214030_910273 stage9_B_0324_20261024_214031_092908`
- B resolution_low curved: `stage9_B_0335_20261024_214032_127623 stage9_B_0336_20261024_214032_429939 stage9_B_0337_20261024_214032_485175 stage9_B_0338_20261024_214032_785297 stage9_B_0339_20261024_214032_857319`
- B resolution_low long: `stage9_B_0340_20261024_214033_150768 stage9_B_0341_20261024_214033_219018 stage9_B_0342_20261024_214033_507706 stage9_B_0343_20261024_214033_576447 stage9_B_0344_20261024_214034_798427`
- B resolution_low slow: `stage9_B_0345_20261024_214034_859621 stage9_B_0346_20261024_214036_070962 stage9_B_0347_20261024_214036_131941 stage9_B_0348_20261024_214036_432058 stage9_B_0349_20261024_214036_720049`
- B resolution_low spin: `stage9_B_0325_20261024_214031_144401 stage9_B_0326_20261024_214031_319033 stage9_B_0327_20261024_214031_356436 stage9_B_0328_20261024_214031_470063 stage9_B_0329_20261024_214031_527304`
- B resolution_low square: `stage9_B_0330_20261024_214031_585909 stage9_B_0331_20261024_214031_643778 stage9_B_0332_20261024_214031_701692 stage9_B_0333_20261024_214031_763452 stage9_B_0334_20261024_214032_073886`
- B resolution_low straight: `stage9_B_0315_20261024_214030_003979 stage9_B_0316_20261024_214030_241569 stage9_B_0317_20261024_214030_298177 stage9_B_0318_20261024_214030_495619 stage9_B_0319_20261024_214030_539474`
- B resolution_medium arc: `stage9_B_0355_20261024_214037_767957 stage9_B_0356_20261024_214037_807469 stage9_B_0357_20261024_214037_963688 stage9_B_0358_20261024_214038_002969 stage9_B_0359_20261024_214038_191043`
- B resolution_medium curved: `stage9_B_0370_20261024_214039_247244 stage9_B_0371_20261024_214039_552010 stage9_B_0372_20261024_214039_610928 stage9_B_0373_20261024_214039_920058 stage9_B_0374_20261024_214039_987265`
- B resolution_medium long: `stage9_B_0375_20261024_214040_287771 stage9_B_0376_20261024_214040_349285 stage9_B_0377_20261024_214040_650824 stage9_B_0378_20261024_214040_710940 stage9_B_0379_20261024_214042_007863`
- B resolution_medium slow: `stage9_B_0380_20261024_214042_048157 stage9_B_0381_20261024_214043_307807 stage9_B_0382_20261024_214043_346021 stage9_B_0383_20261024_214043_648189 stage9_B_0384_20261024_214043_938350`
- B resolution_medium spin: `stage9_B_0360_20261024_214038_230640 stage9_B_0361_20261024_214038_449406 stage9_B_0362_20261024_214038_485801 stage9_B_0363_20261024_214038_560333 stage9_B_0364_20261024_214038_628424`
- B resolution_medium square: `stage9_B_0365_20261024_214038_684603 stage9_B_0366_20261024_214038_750622 stage9_B_0367_20261024_214038_801878 stage9_B_0368_20261024_214038_872001 stage9_B_0369_20261024_214039_185797`
- B resolution_medium straight: `stage9_B_0350_20261024_214037_025148 stage9_B_0351_20261024_214037_315279 stage9_B_0352_20261024_214037_375093 stage9_B_0353_20261024_214037_575306 stage9_B_0354_20261024_214037_613878`
- B right_slip arc: `stage9_B_0810_20261024_214230_018897 stage9_B_0811_20261024_214230_173225 stage9_B_0812_20261024_214230_331913 stage9_B_0813_20261024_214230_708378 stage9_B_0814_20261024_214231_051452`
- B right_slip curved: `stage9_B_0825_20261024_214232_564782 stage9_B_0826_20261024_214232_961736 stage9_B_0827_20261024_214233_107999 stage9_B_0828_20261024_214233_482781 stage9_B_0829_20261024_214233_525005`
- B right_slip long: `stage9_B_0830_20261024_214233_859660 stage9_B_0831_20261024_214233_902060 stage9_B_0832_20261024_214234_244044 stage9_B_0833_20261024_214234_290009 stage9_B_0834_20261024_214235_281525`
- B right_slip spin: `stage9_B_0815_20261024_214231_095096 stage9_B_0816_20261024_214231_393845 stage9_B_0817_20261024_214231_436653 stage9_B_0818_20261024_214231_588182 stage9_B_0819_20261024_214231_744838`
- B right_slip square: `stage9_B_0820_20261024_214231_793904 stage9_B_0821_20261024_214231_900386 stage9_B_0822_20261024_214231_943294 stage9_B_0823_20261024_214232_056906 stage9_B_0824_20261024_214232_435478`
- B right_slip straight: `stage9_B_0805_20261024_214228_025646 stage9_B_0806_20261024_214229_520322 stage9_B_0807_20261024_214229_564084 stage9_B_0808_20261024_214229_702277 stage9_B_0809_20261024_214229_858881`
- B severe_symmetric arc: `stage9_B_0930_20261024_214257_556549 stage9_B_0931_20261024_214257_754318 stage9_B_0932_20261024_214257_951160 stage9_B_0933_20261024_214258_308262 stage9_B_0934_20261024_214258_353933`
- B severe_symmetric curved: `stage9_B_0945_20261024_214300_035343 stage9_B_0946_20261024_214300_401442 stage9_B_0947_20261024_214300_539095 stage9_B_0948_20261024_214300_917834 stage9_B_0949_20261024_214301_000679`
- B severe_symmetric long: `stage9_B_0950_20261024_214301_378897 stage9_B_0951_20261024_214301_452236 stage9_B_0952_20261024_214301_829586 stage9_B_0953_20261024_214301_904106 stage9_B_0954_20261024_214303_398115`
- B severe_symmetric spin: `stage9_B_0935_20261024_214258_653396 stage9_B_0936_20261024_214258_696380 stage9_B_0937_20261024_214258_986402 stage9_B_0938_20261024_214259_030815 stage9_B_0939_20261024_214259_167780`
- B severe_symmetric square: `stage9_B_0940_20261024_214259_216754 stage9_B_0941_20261024_214259_338900 stage9_B_0942_20261024_214259_382009 stage9_B_0943_20261024_214259_511169 stage9_B_0944_20261024_214259_893819`
- B severe_symmetric straight: `stage9_B_0925_20261024_214255_592503 stage9_B_0926_20261024_214256_969356 stage9_B_0927_20261024_214257_016181 stage9_B_0928_20261024_214257_151380 stage9_B_0929_20261024_214257_361924`
- B symmetric_0.05 arc: `stage9_B_0660_20261024_214151_258663 stage9_B_0661_20261024_214151_478390 stage9_B_0662_20261024_214151_693158 stage9_B_0663_20261024_214151_895080 stage9_B_0664_20261024_214151_937845`
- B symmetric_0.05 curved: `stage9_B_0675_20261024_214153_261471 stage9_B_0676_20261024_214153_585840 stage9_B_0677_20261024_214153_666351 stage9_B_0678_20261024_214153_986608 stage9_B_0679_20261024_214154_073977`
- B symmetric_0.05 long: `stage9_B_0680_20261024_214154_403681 stage9_B_0681_20261024_214154_484766 stage9_B_0682_20261024_214154_866823 stage9_B_0683_20261024_214154_910139 stage9_B_0684_20261024_214156_290441`
- B symmetric_0.05 spin: `stage9_B_0665_20261024_214152_136575 stage9_B_0666_20261024_214152_188315 stage9_B_0667_20261024_214152_377771 stage9_B_0668_20261024_214152_429928 stage9_B_0669_20261024_214152_529320`
- B symmetric_0.05 square: `stage9_B_0670_20261024_214152_581385 stage9_B_0671_20261024_214152_671330 stage9_B_0672_20261024_214152_725913 stage9_B_0673_20261024_214152_819399 stage9_B_0674_20261024_214153_174645`
- B symmetric_0.05 straight: `stage9_B_0655_20261024_214149_187392 stage9_B_0656_20261024_214150_447675 stage9_B_0657_20261024_214150_608483 stage9_B_0658_20261024_214150_826184 stage9_B_0659_20261024_214151_048820`
- B symmetric_0.1 arc: `stage9_B_0690_20261024_214158_484144 stage9_B_0691_20261024_214158_712473 stage9_B_0692_20261024_214158_939845 stage9_B_0693_20261024_214159_234936 stage9_B_0694_20261024_214159_284138`
- B symmetric_0.1 curved: `stage9_B_0705_20261024_214200_667493 stage9_B_0706_20261024_214201_023203 stage9_B_0707_20261024_214201_080887 stage9_B_0708_20261024_214201_443293 stage9_B_0709_20261024_214201_519353`
- B symmetric_0.1 long: `stage9_B_0710_20261024_214201_904273 stage9_B_0711_20261024_214201_986235 stage9_B_0712_20261024_214202_340193 stage9_B_0713_20261024_214202_405077 stage9_B_0714_20261024_214203_898998`
- B symmetric_0.1 spin: `stage9_B_0695_20261024_214159_481284 stage9_B_0696_20261024_214159_549659 stage9_B_0697_20261024_214159_744698 stage9_B_0698_20261024_214159_843169 stage9_B_0699_20261024_214159_923912`
- B symmetric_0.1 square: `stage9_B_0700_20261024_214159_996217 stage9_B_0701_20261024_214200_082888 stage9_B_0702_20261024_214200_161444 stage9_B_0703_20261024_214200_231257 stage9_B_0704_20261024_214200_610861`
- B symmetric_0.1 straight: `stage9_B_0685_20261024_214156_357950 stage9_B_0686_20261024_214157_726995 stage9_B_0687_20261024_214157_797613 stage9_B_0688_20261024_214158_014053 stage9_B_0689_20261024_214158_259413`
- B symmetric_0.2 arc: `stage9_B_0720_20261024_214206_267945 stage9_B_0721_20261024_214206_514784 stage9_B_0722_20261024_214206_746131 stage9_B_0723_20261024_214206_998737 stage9_B_0724_20261024_214207_120622`
- B symmetric_0.2 curved: `stage9_B_0735_20261024_214208_485642 stage9_B_0736_20261024_214208_896399 stage9_B_0737_20261024_214208_937772 stage9_B_0738_20261024_214209_347312 stage9_B_0739_20261024_214209_391251`
- B symmetric_0.2 long: `stage9_B_0740_20261024_214209_810765 stage9_B_0741_20261024_214209_860426 stage9_B_0742_20261024_214210_331939 stage9_B_0743_20261024_214210_381945 stage9_B_0744_20261024_214211_867823`
- B symmetric_0.2 spin: `stage9_B_0725_20261024_214207_261090 stage9_B_0726_20261024_214207_392336 stage9_B_0727_20261024_214207_521408 stage9_B_0728_20261024_214207_657556 stage9_B_0729_20261024_214207_702419`
- B symmetric_0.2 square: `stage9_B_0730_20261024_214207_821351 stage9_B_0731_20261024_214207_868699 stage9_B_0732_20261024_214207_981510 stage9_B_0733_20261024_214208_026823 stage9_B_0734_20261024_214208_439490`
- B symmetric_0.2 straight: `stage9_B_0715_20261024_214203_968052 stage9_B_0716_20261024_214205_548413 stage9_B_0717_20261024_214205_594968 stage9_B_0718_20261024_214205_820142 stage9_B_0719_20261024_214206_045908`
- B symmetric_0.4 arc: `stage9_B_0750_20261024_214214_227081 stage9_B_0751_20261024_214214_461047 stage9_B_0752_20261024_214214_681085 stage9_B_0753_20261024_214214_982510 stage9_B_0754_20261024_214215_109791`
- B symmetric_0.4 curved: `stage9_B_0765_20261024_214216_598307 stage9_B_0766_20261024_214217_100928 stage9_B_0767_20261024_214217_144802 stage9_B_0768_20261024_214217_595714 stage9_B_0769_20261024_214217_643436`
- B symmetric_0.4 long: `stage9_B_0770_20261024_214218_105954 stage9_B_0771_20261024_214218_158038 stage9_B_0772_20261024_214218_597270 stage9_B_0773_20261024_214218_641736 stage9_B_0774_20261024_214220_278978`
- B symmetric_0.4 spin: `stage9_B_0755_20261024_214215_273351 stage9_B_0756_20261024_214215_395602 stage9_B_0757_20261024_214215_558279 stage9_B_0758_20261024_214215_688963 stage9_B_0759_20261024_214215_734811`
- B symmetric_0.4 square: `stage9_B_0760_20261024_214215_865161 stage9_B_0761_20261024_214215_908492 stage9_B_0762_20261024_214216_043186 stage9_B_0763_20261024_214216_084561 stage9_B_0764_20261024_214216_554625`
- B symmetric_0.4 straight: `stage9_B_0745_20261024_214211_909144 stage9_B_0746_20261024_214213_467129 stage9_B_0747_20261024_214213_511051 stage9_B_0748_20261024_214213_736439 stage9_B_0749_20261024_214213_994270`
- B unequal_slip arc: `stage9_B_0840_20261024_214236_816594 stage9_B_0841_20261024_214236_979067 stage9_B_0842_20261024_214237_140692 stage9_B_0843_20261024_214237_363848 stage9_B_0844_20261024_214237_521861`
- B unequal_slip curved: `stage9_B_0855_20261024_214239_090495 stage9_B_0856_20261024_214239_528580 stage9_B_0857_20261024_214239_573697 stage9_B_0858_20261024_214239_898970 stage9_B_0859_20261024_214239_978673`
- B unequal_slip long: `stage9_B_0860_20261024_214240_283860 stage9_B_0861_20261024_214240_375293 stage9_B_0862_20261024_214240_685100 stage9_B_0863_20261024_214240_732922 stage9_B_0864_20261024_214241_377351`
- B unequal_slip spin: `stage9_B_0845_20261024_214237_740682 stage9_B_0846_20261024_214237_885874 stage9_B_0847_20261024_214238_104655 stage9_B_0848_20261024_214238_251578 stage9_B_0849_20261024_214238_295960`
- B unequal_slip square: `stage9_B_0850_20261024_214238_403877 stage9_B_0851_20261024_214238_445953 stage9_B_0852_20261024_214238_561329 stage9_B_0853_20261024_214238_608738 stage9_B_0854_20261024_214239_037725`
- B unequal_slip straight: `stage9_B_0835_20261024_214235_324646 stage9_B_0836_20261024_214236_315855 stage9_B_0837_20261024_214236_359925 stage9_B_0838_20261024_214236_501886 stage9_B_0839_20261024_214236_661845`
- B varying_slip arc: `stage9_B_0870_20261024_214242_812547 stage9_B_0871_20261024_214242_856526 stage9_B_0872_20261024_214243_040349 stage9_B_0873_20261024_214243_089301 stage9_B_0874_20261024_214243_309759`
- B varying_slip curved: `stage9_B_0885_20261024_214244_603613 stage9_B_0886_20261024_214245_025579 stage9_B_0887_20261024_214245_079532 stage9_B_0888_20261024_214245_493591 stage9_B_0889_20261024_214245_560824`
- B varying_slip long: `stage9_B_0890_20261024_214245_976574 stage9_B_0891_20261024_214246_022615 stage9_B_0892_20261024_214246_430372 stage9_B_0893_20261024_214246_481498 stage9_B_0894_20261024_214248_059076`
- B varying_slip spin: `stage9_B_0875_20261024_214243_352834 stage9_B_0876_20261024_214243_562558 stage9_B_0877_20261024_214243_611807 stage9_B_0878_20261024_214243_758543 stage9_B_0879_20261024_214243_827737`
- B varying_slip square: `stage9_B_0880_20261024_214243_912815 stage9_B_0881_20261024_214243_982479 stage9_B_0882_20261024_214244_070676 stage9_B_0883_20261024_214244_142641 stage9_B_0884_20261024_214244_534444`
- B varying_slip straight: `stage9_B_0865_20261024_214241_462354 stage9_B_0866_20261024_214242_092169 stage9_B_0867_20261024_214242_174825 stage9_B_0868_20261024_214242_403230 stage9_B_0869_20261024_214242_622896`
- B wheelbase_over arc: `stage9_B_0540_20261024_214121_098388 stage9_B_0541_20261024_214121_312006 stage9_B_0542_20261024_214121_518076 stage9_B_0543_20261024_214121_767698 stage9_B_0544_20261024_214121_918355`
- B wheelbase_over curved: `stage9_B_0555_20261024_214123_119606 stage9_B_0556_20261024_214123_481636 stage9_B_0557_20261024_214123_524998 stage9_B_0558_20261024_214123_884085 stage9_B_0559_20261024_214123_937831`
- B wheelbase_over long: `stage9_B_0560_20261024_214124_327388 stage9_B_0561_20261024_214124_370645 stage9_B_0562_20261024_214124_697488 stage9_B_0563_20261024_214124_743282 stage9_B_0564_20261024_214126_240837`
- B wheelbase_over spin: `stage9_B_0545_20261024_214122_050545 stage9_B_0546_20261024_214122_155828 stage9_B_0547_20261024_214122_286488 stage9_B_0548_20261024_214122_388804 stage9_B_0549_20261024_214122_440409`
- B wheelbase_over square: `stage9_B_0550_20261024_214122_529259 stage9_B_0551_20261024_214122_577566 stage9_B_0552_20261024_214122_660776 stage9_B_0553_20261024_214122_709176 stage9_B_0554_20261024_214123_077559`
- B wheelbase_over straight: `stage9_B_0535_20261024_214119_051427 stage9_B_0536_20261024_214120_397307 stage9_B_0537_20261024_214120_442236 stage9_B_0538_20261024_214120_658675 stage9_B_0539_20261024_214120_872211`
- B wheelbase_under arc: `stage9_B_0510_20261024_214114_000784 stage9_B_0511_20261024_214114_204835 stage9_B_0512_20261024_214114_404753 stage9_B_0513_20261024_214114_648817 stage9_B_0514_20261024_214114_875179`
- B wheelbase_under curved: `stage9_B_0525_20261024_214116_050974 stage9_B_0526_20261024_214116_405576 stage9_B_0527_20261024_214116_448486 stage9_B_0528_20261024_214116_808096 stage9_B_0529_20261024_214116_855438`
- B wheelbase_under long: `stage9_B_0530_20261024_214117_211010 stage9_B_0531_20261024_214117_253148 stage9_B_0532_20261024_214117_603915 stage9_B_0533_20261024_214117_645421 stage9_B_0534_20261024_214119_007297`
- B wheelbase_under spin: `stage9_B_0515_20261024_214114_932833 stage9_B_0516_20261024_214115_107060 stage9_B_0517_20261024_214115_197242 stage9_B_0518_20261024_214115_336947 stage9_B_0519_20261024_214115_379792`
- B wheelbase_under square: `stage9_B_0520_20261024_214115_473848 stage9_B_0521_20261024_214115_516207 stage9_B_0522_20261024_214115_603291 stage9_B_0523_20261024_214115_646188 stage9_B_0524_20261024_214116_009580`
- B wheelbase_under straight: `stage9_B_0505_20261024_214111_877910 stage9_B_0506_20261024_214113_356571 stage9_B_0507_20261024_214113_404824 stage9_B_0508_20261024_214113_588494 stage9_B_0509_20261024_214113_792935`

Figures/GIFs:
- `results\figures\stage9_01_differential_drive_geometry_20261024_213908_410193.png`
- `results\figures\stage9_02_pulse_generation_20261024_213908_410193.png`
- `results\figures\stage9_03_quantization_resolution_20261024_213908_410193.png`
- `results\figures\stage9_04_straight_ground_truth_odometry_20261024_213908_410193.png`
- `results\figures\stage9_05_turning_and_rotation_20261024_213908_410193.png`
- `results\figures\stage9_06_square_drift_20261024_213908_410193.png`
- `results\figures\stage9_07_curved_drift_20261024_213908_410193.png`
- `results\figures\stage9_08_long_duration_drift_20261024_213908_410193.png`
- `results\figures\stage9_09_symmetric_slip_20261024_213908_410193.png`
- `results\figures\stage9_10_left_slip_20261024_213908_410193.png`
- `results\figures\stage9_11_right_slip_20261024_213908_410193.png`
- `results\figures\stage9_12_unequal_slip_20261024_213908_410193.png`
- `results\figures\stage9_13_intermittent_slip_timeline_20261024_213908_410193.png`
- `results\figures\stage9_14_radius_calibration_20261024_213908_410193.png`
- `results\figures\stage9_15_wheelbase_calibration_20261024_213908_410193.png`
- `results\figures\stage9_16_slip_vs_localization_20261024_213908_410193.png`
- `results\figures\stage9_17_resolution_vs_localization_20261024_213908_410193.png`
- `results\figures\stage9_18_EKF_FastSLAM_slip_20261024_213908_410193.png`
- `results\figures\stage9_19_ESS_resampling_20261024_213908_410193.png`
- `results\figures\stage9_20_accuracy_runtime_20261024_213908_410193.png`
- `results\figures\stage9_21_execution_performance_20261024_213908_410193.png`
- `results\figures\stage9_robot_encoder_clean_high_20261024_213908_410193.gif`
- `results\figures\stage9_robot_encoder_resolution_low_20261024_213908_410193.gif`
- `results\figures\stage9_robot_encoder_symmetric_0.2_20261024_213908_410193.gif`
- `results\figures\stage9_robot_encoder_left_slip_20261024_213908_410193.gif`
- `results\figures\stage9_robot_encoder_right_slip_20261024_213908_410193.gif`
- `results\figures\stage9_robot_encoder_intermittent_severe_20261024_213908_410193.gif`

Final gate: `results\data\stage_9_final_acceptance_audit_20261024_213908_410193.json` after count/contact/odometry, matched observations, covariance, image, regression and preservation checks.


### Stage9 final reviewed findings — 20261024_213908_410193

Final audit PASS:1015 runs (280 physical+735 SLAM),326520 saved steps,617807 observations,21 PNGs and six30-frame GIFs. Visual contact-sheet inspection completed; figure04 retains large white margins because straight trajectories use equal aspect, without missing data.

Finalized execution timing: active invocations344.125679s; elapsed974.843959s including implementation/resume gap; SLAM numerical matrix178.413043s; PNG/GIF39.826309s; final audit31.934972s. Probe-only speedup1.931731x (not a full sequential-suite claim).

Scope clarification: quadrature is cumulative nearest-phase count quantization, not A/B electrical edge simulation. Calibration varies decoder geometry only, holding open-loop command geometry fixed. Slip is prescribed longitudinal kinematics; no slip detector exists. Raw LiDAR is visual only; estimators use known-ID landmarks. Deterministic physical outcomes retain n1 despite five observation/particle seeds.

Curved-route measured findings: left-slip odometry6.686865m,EKF0.445269m,FastSLAM6.408515m; combined odometry7.837379m,EKF0.800503m,FastSLAM7.561290m. Fixed nominal particle proposals often fail under systematic bias. Clean-high final nominal95% landmark ellipses covered only3/20 dependent landmark outcomes, and left-slip0/20; calibrated uncertainty is not established. Candidate question: can slip-aware proposal/process uncertainty improve recovery and consistency? This is a research candidate, not a selected thesis.

Final review: `results/data/stage_9_final_scientific_review_20261024_213908_410193.json`; finalized timing: `results/data/stage_9_execution_timing_20261024_213908_410193.json`. Stage9 accepted within documented scope; next sequential roadmap stage10 is IMU and remains unstarted.


## Stage10 verified results — 20261024_190758_124569

# Stage10 physical IMU scientific report — 20261024_190758_124569

Authoritative46-page roadmap: `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf`, SHA256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`. Sequential Stage10 normal/noise/bias/drift/dropout and detailed8.1–8.5 page31 covered. User9.1–9.16 numbering is separate; rate,mounting,failure,quantization and slip tests supplementary. Stage11 fusion not started.

Physical model: z gyro and horizontal sensor x/y specific force. R(theta) maps body to world; sensor yaw is calibrated. World gravity=(0,0,-9.80665)m/s2; level horizontal projection0. Sensor acceleration a_s=R(-(theta+mount)) [a_world+R(theta)(alpha J r-omega²r)]. For saved piecewise-twist trajectories the exact finite-exposure sensor-point world velocity difference is used, then expressed in midpoint sensor axes. Timestamps denote exposure ends. No force is derived from encoder-predicted motion.

23configurations×8trajectories=184cells;13deterministic profiles n1 and10stochastic profiles n5 =>504runs. Stochastic seeds101–105; independent hashed channels for gyro white, accel x/y white, gyro RW, accel x/y RW,dropout. Stage9 intermittent slip is deterministic, reused from immutable actual ground-contact trace. Stationary10s,straight10s,arc16s,spin8s,square28s,curved23.2s,long112s,slip23.2s.

IMU-only integration uses known initial velocity/pose, measured gyro, known sensor yaw/offset, causal alpha differences, trapezoidal velocity-to-position integration. No GT correction, bias estimation, encoder input or SLAM update. Missing inputs are explicitly null and handled by labeled causal ZOH.

|Long112s profile|n|Heading RMSE rad|Final heading error rad|Position RMSE m|Final position error m|Availability|
|---|---:|---:|---:|---:|---:|---:|
|ideal|1|0.000000|0.000000|0.005238|0.004000|1.000000|
|gyro_noise_0.005|5|0.006459|-0.003455|0.064898|0.137737|1.000000|
|gyro_noise_0.02|5|0.025834|-0.013822|0.254534|0.546684|1.000000|
|gyro_noise_0.08|5|0.103336|-0.055287|1.021843|2.194256|1.000000|
|accel_noise_0.02|5|0.000000|0.000000|1.150253|2.539260|1.000000|
|accel_noise_0.1|5|0.000000|0.000000|5.747217|12.693520|1.000000|
|accel_noise_0.4|5|0.000000|0.000000|22.985863|50.771999|1.000000|
|gyro_bias_positive|1|0.646719|1.120000|1.234189|2.820179|1.000000|
|gyro_bias_negative|1|0.646719|-1.120000|1.270481|3.133769|1.000000|
|accel_bias|1|0.000000|0.000000|6.617057|11.332193|1.000000|
|gyro_rw|5|0.599970|-0.299828|1.242968|1.591162|1.000000|
|accel_rw|5|0.000000|0.000000|8.170140|14.713767|1.000000|
|combined|5|0.640225|0.806350|9.920154|18.739194|1.000000|
|rate_5|1|0.000000|0.000000|0.052400|0.040000|1.000000|
|rate_20|1|0.000000|0.000000|0.013095|0.010000|1.000000|
|rate_100|1|0.000000|0.000000|0.002619|0.002000|1.000000|
|dropout|5|0.020787|-0.000000|37.145863|83.710099|0.801357|
|temporary_failure|1|1.525810|-1.570796|3.261139|3.437676|0.955357|
|full_failure|1|14.028623|-25.132741|25.129989|44.800000|0.000000|
|time_varying_bias|1|0.561235|1.254624|1.143503|1.491573|1.000000|
|mount_yaw|1|0.000000|0.000000|0.005238|0.004000|1.000000|
|mount_offset|1|0.000000|0.000000|0.063222|0.110809|1.000000|
|quantized|1|0.010750|0.019259|0.017221|0.024411|1.000000|

Selected five-seed sample SDs (full means,SD,medians,t4 mean95%CIs and exact IDs in statistics CSV):
- gyro_noise_0.005,long: headingRMSE 0.006459±0.003387rad; positionRMSE 0.064898±0.035056m.
- gyro_noise_0.02,long: headingRMSE 0.025834±0.013548rad; positionRMSE 0.254534±0.144339m.
- gyro_noise_0.08,long: headingRMSE 0.103336±0.054193rad; positionRMSE 1.021843±0.586677m.
- accel_noise_0.02,long: headingRMSE 0.000000±0.000000rad; positionRMSE 1.150253±0.412158m.
- accel_noise_0.1,long: headingRMSE 0.000000±0.000000rad; positionRMSE 5.747217±2.057542m.
- accel_noise_0.4,long: headingRMSE 0.000000±0.000000rad; positionRMSE 22.985863±8.227734m.
- gyro_rw,long: headingRMSE 0.599970±0.399699rad; positionRMSE 1.242968±0.276128m.
- accel_rw,long: headingRMSE 0.000000±0.000000rad; positionRMSE 8.170140±3.365358m.
- combined,long: headingRMSE 0.640225±0.584482rad; positionRMSE 9.920154±4.508716m.
- dropout,long: headingRMSE 0.020787±0.012919rad; positionRMSE 37.145863±18.871281m.

Sampling and mounting (curved route deterministic n1):
- rate_5: positionRMSE=0.009454m,velocityRMSE=0.000000m/s,runtime=0.013939s.
- rate_20: positionRMSE=0.002227m,velocityRMSE=0.000000m/s,runtime=0.040780s.
- ideal: positionRMSE=0.000881m,velocityRMSE=0.000000m/s,runtime=0.032620s.
- rate_100: positionRMSE=0.000439m,velocityRMSE=0.000000m/s,runtime=0.226146s.
- mount_yaw: positionRMSE=0.000881m,velocityRMSE=0.000000m/s,runtime=0.076840s.
- mount_offset: positionRMSE=0.009740m,velocityRMSE=0.006884m/s,runtime=0.108669s.

Slip track and recovery (curved failure uses same23.2s duration):
- ideal: headingRMSE=0.000000rad,positionRMSE=0.004388m,encoder/IMU omega disagreementRMSE=0.2223897744705964,availability=1.000000,restoration transitions=0.0.
- combined: headingRMSE=0.114038rad,positionRMSE=1.796839m,encoder/IMU omega disagreementRMSE=0.2266792239853312,availability=1.000000,restoration transitions=0.0.
- temporary_failure: headingRMSE=2.005989rad,positionRMSE=6.003686m,encoder/IMU omega disagreementRMSE=0.19323251549549395,availability=0.784483,restoration transitions=1.0.
- full_failure: headingRMSE=1.911861rad,positionRMSE=7.955510m,encoder/IMU omega disagreementRMSE=None,availability=0.000000,restoration transitions=0.0.

Interpretation: constant gyro bias produces signed linear heading drift,±1.12rad at112s for±0.01rad/s. Stationary constant accelerometer bias follows quadratic position drift (rotating-body cases differ). RW and white noise are separate and results are not forced monotonic across five draws. Exposure rate reduces deterministic integration discretization but higher rates imply more runtime. Restoration returns valid measurements without correcting accumulated state errors. Slip omega mismatch may support future consistency checks; no slip detection or fusion claim. Candidate research question: how should rate-aware bias uncertainty and encoder/IMU inconsistency inform robust fusion under intermittent traction loss? Advisor questions: realistic noise-density calibration, offset identification, asynchronous fusion policy, uncertainty consistency. No thesis topic selected.

Limitations:
- Horizontal level planar IMU: world gravity is vertical, horizontal specific force equals horizontal acceleration. No pitch/roll, vibration, temperature, saturation or full3D dynamics.
- Stage9 piecewise constant wheel velocities have idealized jumps. Accelerometer values are exact exposure-mean WORLD velocity differences rotated into midpoint sensor axes, not instantaneous acceleration at discontinuities. This is a declared finite-exposure approximation, not an electrical anti-alias filter.
- Initial position, heading and velocity are known; no later truth correction, zero-velocity update, bias estimator or sensor fusion exists.
- Known mounting geometry is compensated; offset angular acceleration is estimated causally from gyro differences. Finite-exposure/discontinuity errors remain. This is not self-calibration.
- White noise is per-sample standard deviation rad/s or m/s2, fixed across rates, not fixed spectral density. RW coefficients have units(rad/s)/sqrt(s) and(m/s2)/sqrt(s), increments q*sqrt(dt). Changing rate therefore changes integrated noise bandwidth assumptions.
- Missing samples are explicit nulls. Estimator holds last valid reading; zero before first valid. Restoration resumes sensing but does not undo accumulated error. Full failure with known initial velocity can coast coincidentally on a straight path.
- Wheel-slip test uses the actual saved Stage9 intermittent ground-contact trajectory. Encoder/gyro disagreement can indicate model inconsistency, but IMU alone cannot universally detect symmetric steady slip or correct encoder drift.
- Raw LiDAR raycasts are generated only for animation from saved truth; no LiDAR input reaches IMU-only estimation.
- Five-seed statistics are descriptive. Deterministic cells have n1 and no SD/CI. No universal method ranking, significance claim, reliable long-term inertial localization or selected thesis topic.
- No delayed-measurement experiment: roadmap requires no delay model. Timestamped exposures, unequal rates and explicit missing-data hold are tested; interpolation of poses within Stage9 constant-twist intervals is analytical reconstruction, not an invented sensor sample.

Measured performance (numerical jobs excluded plotting):
```json
{
  "phases": {
    "truth_cache": 0.9346722000045702,
    "numerical_matrix": 45.355617599969264,
    "visualization": 117.92461380001623
  },
  "benchmark": {
    "sequential_probe_s": 0.1331217000260949,
    "parallel_warm_probe_s": 0.022588899999391288,
    "probe_speedup": 5.893235174341477,
    "workers": 2,
    "scope": "Four probe jobs only; not full sequential-suite speedup. Numerical equality checked excluding runtime."
  }
}
```

Profiler output:
```text
         112435 function calls (112399 primitive calls) in 0.100 seconds

   Ordered by: cumulative time
   List reduced from 63 to 12 due to restriction <12>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.015    0.015    0.100    0.100 C:\Projects\2d-slam-research\experiments\stage_10_engine.py:102(worker)
     2002    0.009    0.000    0.038    0.000 {built-in method builtins.all}
      500    0.012    0.000    0.027    0.000 C:\Projects\2d-slam-research\simulator\physical_imu.py:53(measure)
    19000    0.015    0.000    0.023    0.000 C:\Projects\2d-slam-research\experiments\stage_10_engine.py:132(<genexpr>)
     1001    0.006    0.000    0.016    0.000 C:\Projects\2d-slam-research\simulator\physical_encoder.py:19(integrate)
      501    0.003    0.000    0.014    0.000 C:\Projects\2d-slam-research\experiments\stage_10_engine.py:72(state_at)
     3000    0.005    0.000    0.008    0.000 C:\Users\Hilal Nur TURAN\AppData\Local\Programs\Python\Python313\Lib\random.py:555(gauss)
     2001    0.004    0.000    0.006    0.000 C:\Projects\2d-slam-research\simulator\physical_imu.py:15(rotate)
    27523    0.006    0.000    0.006    0.000 {built-in method math.isfinite}
    19021    0.004    0.000    0.004    0.000 {built-in method builtins.isinstance}
     6006    0.003    0.000    0.004    0.000 C:\Projects\2d-slam-research\simulator\physical_encoder.py:20(<genexpr>)
     4502    0.003    0.000    0.003    0.000 {built-in method math.cos}



```

Artifacts:
- `results\data\stage_10_master_20261024_190758_124569.json`
- `results\data\stage_10_imu_configuration_manifest_20261024_190758_124569.json`
- `results\data\stage_10_master_20261024_190758_124569.csv`
- `results\data\stage_10_multiseed_statistics_20261024_190758_124569.csv`
- `results\figures\stage10_01_20261024_190758_124569.png`
- `results\figures\stage10_02_20261024_190758_124569.png`
- `results\figures\stage10_03_20261024_190758_124569.png`
- `results\figures\stage10_04_20261024_190758_124569.png`
- `results\figures\stage10_05_20261024_190758_124569.png`
- `results\figures\stage10_06_20261024_190758_124569.png`
- `results\figures\stage10_07_20261024_190758_124569.png`
- `results\figures\stage10_08_20261024_190758_124569.png`
- `results\figures\stage10_09_20261024_190758_124569.png`
- `results\figures\stage10_10_20261024_190758_124569.png`
- `results\figures\stage10_11_20261024_190758_124569.png`
- `results\figures\stage10_12_20261024_190758_124569.png`
- `results\figures\stage10_13_20261024_190758_124569.png`
- `results\figures\stage10_14_20261024_190758_124569.png`
- `results\figures\stage10_15_20261024_190758_124569.png`
- `results\figures\stage10_16_20261024_190758_124569.png`
- `results\figures\stage10_17_20261024_190758_124569.png`
- `results\figures\stage10_18_20261024_190758_124569.png`
- `results\figures\stage10_19_20261024_190758_124569.png`
- `results\figures\stage10_20_20261024_190758_124569.png`
- `results\data\stage10_visual_lidar_ideal_curved_20261024_190758_124569.json`
- `results\figures\stage10_robot_ideal_curved_20261024_190758_124569.gif`
- `results\data\stage10_visual_lidar_gyro_bias_positive_curved_20261024_190758_124569.json`
- `results\figures\stage10_robot_gyro_bias_positive_curved_20261024_190758_124569.gif`
- `results\data\stage10_visual_lidar_accel_bias_curved_20261024_190758_124569.json`
- `results\figures\stage10_robot_accel_bias_curved_20261024_190758_124569.gif`
- `results\data\stage10_visual_lidar_gyro_rw_curved_20261024_190758_124569.json`
- `results\figures\stage10_robot_gyro_rw_curved_20261024_190758_124569.gif`
- `results\data\stage10_visual_lidar_temporary_failure_curved_20261024_190758_124569.json`
- `results\figures\stage10_robot_temporary_failure_curved_20261024_190758_124569.gif`
- `results\data\stage10_visual_lidar_ideal_slip_20261024_190758_124569.json`
- `results\figures\stage10_robot_ideal_slip_20261024_190758_124569.gif`

All run IDs:
- stage10_0000_20261024_190758_124569: ideal/stationary,seed=None; `results\data\stage10_0000_20261024_190758_124569.csv`
- stage10_0001_20261024_190758_124569: ideal/straight,seed=None; `results\data\stage10_0001_20261024_190758_124569.csv`
- stage10_0002_20261024_190758_124569: ideal/arc,seed=None; `results\data\stage10_0002_20261024_190758_124569.csv`
- stage10_0003_20261024_190758_124569: ideal/spin,seed=None; `results\data\stage10_0003_20261024_190758_124569.csv`
- stage10_0004_20261024_190758_124569: ideal/square,seed=None; `results\data\stage10_0004_20261024_190758_124569.csv`
- stage10_0005_20261024_190758_124569: ideal/curved,seed=None; `results\data\stage10_0005_20261024_190758_124569.csv`
- stage10_0006_20261024_190758_124569: ideal/long,seed=None; `results\data\stage10_0006_20261024_190758_124569.csv`
- stage10_0007_20261024_190758_124569: ideal/slip,seed=None; `results\data\stage10_0007_20261024_190758_124569.csv`
- stage10_0008_20261024_190758_124569: gyro_noise_0.005/stationary,seed=101; `results\data\stage10_0008_20261024_190758_124569.csv`
- stage10_0009_20261024_190758_124569: gyro_noise_0.005/stationary,seed=102; `results\data\stage10_0009_20261024_190758_124569.csv`
- stage10_0010_20261024_190758_124569: gyro_noise_0.005/stationary,seed=103; `results\data\stage10_0010_20261024_190758_124569.csv`
- stage10_0011_20261024_190758_124569: gyro_noise_0.005/stationary,seed=104; `results\data\stage10_0011_20261024_190758_124569.csv`
- stage10_0012_20261024_190758_124569: gyro_noise_0.005/stationary,seed=105; `results\data\stage10_0012_20261024_190758_124569.csv`
- stage10_0013_20261024_190758_124569: gyro_noise_0.005/straight,seed=101; `results\data\stage10_0013_20261024_190758_124569.csv`
- stage10_0014_20261024_190758_124569: gyro_noise_0.005/straight,seed=102; `results\data\stage10_0014_20261024_190758_124569.csv`
- stage10_0015_20261024_190758_124569: gyro_noise_0.005/straight,seed=103; `results\data\stage10_0015_20261024_190758_124569.csv`
- stage10_0016_20261024_190758_124569: gyro_noise_0.005/straight,seed=104; `results\data\stage10_0016_20261024_190758_124569.csv`
- stage10_0017_20261024_190758_124569: gyro_noise_0.005/straight,seed=105; `results\data\stage10_0017_20261024_190758_124569.csv`
- stage10_0018_20261024_190758_124569: gyro_noise_0.005/arc,seed=101; `results\data\stage10_0018_20261024_190758_124569.csv`
- stage10_0019_20261024_190758_124569: gyro_noise_0.005/arc,seed=102; `results\data\stage10_0019_20261024_190758_124569.csv`
- stage10_0020_20261024_190758_124569: gyro_noise_0.005/arc,seed=103; `results\data\stage10_0020_20261024_190758_124569.csv`
- stage10_0021_20261024_190758_124569: gyro_noise_0.005/arc,seed=104; `results\data\stage10_0021_20261024_190758_124569.csv`
- stage10_0022_20261024_190758_124569: gyro_noise_0.005/arc,seed=105; `results\data\stage10_0022_20261024_190758_124569.csv`
- stage10_0023_20261024_190758_124569: gyro_noise_0.005/spin,seed=101; `results\data\stage10_0023_20261024_190758_124569.csv`
- stage10_0024_20261024_190758_124569: gyro_noise_0.005/spin,seed=102; `results\data\stage10_0024_20261024_190758_124569.csv`
- stage10_0025_20261024_190758_124569: gyro_noise_0.005/spin,seed=103; `results\data\stage10_0025_20261024_190758_124569.csv`
- stage10_0026_20261024_190758_124569: gyro_noise_0.005/spin,seed=104; `results\data\stage10_0026_20261024_190758_124569.csv`
- stage10_0027_20261024_190758_124569: gyro_noise_0.005/spin,seed=105; `results\data\stage10_0027_20261024_190758_124569.csv`
- stage10_0028_20261024_190758_124569: gyro_noise_0.005/square,seed=101; `results\data\stage10_0028_20261024_190758_124569.csv`
- stage10_0029_20261024_190758_124569: gyro_noise_0.005/square,seed=102; `results\data\stage10_0029_20261024_190758_124569.csv`
- stage10_0030_20261024_190758_124569: gyro_noise_0.005/square,seed=103; `results\data\stage10_0030_20261024_190758_124569.csv`
- stage10_0031_20261024_190758_124569: gyro_noise_0.005/square,seed=104; `results\data\stage10_0031_20261024_190758_124569.csv`
- stage10_0032_20261024_190758_124569: gyro_noise_0.005/square,seed=105; `results\data\stage10_0032_20261024_190758_124569.csv`
- stage10_0033_20261024_190758_124569: gyro_noise_0.005/curved,seed=101; `results\data\stage10_0033_20261024_190758_124569.csv`
- stage10_0034_20261024_190758_124569: gyro_noise_0.005/curved,seed=102; `results\data\stage10_0034_20261024_190758_124569.csv`
- stage10_0035_20261024_190758_124569: gyro_noise_0.005/curved,seed=103; `results\data\stage10_0035_20261024_190758_124569.csv`
- stage10_0036_20261024_190758_124569: gyro_noise_0.005/curved,seed=104; `results\data\stage10_0036_20261024_190758_124569.csv`
- stage10_0037_20261024_190758_124569: gyro_noise_0.005/curved,seed=105; `results\data\stage10_0037_20261024_190758_124569.csv`
- stage10_0038_20261024_190758_124569: gyro_noise_0.005/long,seed=101; `results\data\stage10_0038_20261024_190758_124569.csv`
- stage10_0039_20261024_190758_124569: gyro_noise_0.005/long,seed=102; `results\data\stage10_0039_20261024_190758_124569.csv`
- stage10_0040_20261024_190758_124569: gyro_noise_0.005/long,seed=103; `results\data\stage10_0040_20261024_190758_124569.csv`
- stage10_0041_20261024_190758_124569: gyro_noise_0.005/long,seed=104; `results\data\stage10_0041_20261024_190758_124569.csv`
- stage10_0042_20261024_190758_124569: gyro_noise_0.005/long,seed=105; `results\data\stage10_0042_20261024_190758_124569.csv`
- stage10_0043_20261024_190758_124569: gyro_noise_0.005/slip,seed=101; `results\data\stage10_0043_20261024_190758_124569.csv`
- stage10_0044_20261024_190758_124569: gyro_noise_0.005/slip,seed=102; `results\data\stage10_0044_20261024_190758_124569.csv`
- stage10_0045_20261024_190758_124569: gyro_noise_0.005/slip,seed=103; `results\data\stage10_0045_20261024_190758_124569.csv`
- stage10_0046_20261024_190758_124569: gyro_noise_0.005/slip,seed=104; `results\data\stage10_0046_20261024_190758_124569.csv`
- stage10_0047_20261024_190758_124569: gyro_noise_0.005/slip,seed=105; `results\data\stage10_0047_20261024_190758_124569.csv`
- stage10_0048_20261024_190758_124569: gyro_noise_0.02/stationary,seed=101; `results\data\stage10_0048_20261024_190758_124569.csv`
- stage10_0049_20261024_190758_124569: gyro_noise_0.02/stationary,seed=102; `results\data\stage10_0049_20261024_190758_124569.csv`
- stage10_0050_20261024_190758_124569: gyro_noise_0.02/stationary,seed=103; `results\data\stage10_0050_20261024_190758_124569.csv`
- stage10_0051_20261024_190758_124569: gyro_noise_0.02/stationary,seed=104; `results\data\stage10_0051_20261024_190758_124569.csv`
- stage10_0052_20261024_190758_124569: gyro_noise_0.02/stationary,seed=105; `results\data\stage10_0052_20261024_190758_124569.csv`
- stage10_0053_20261024_190758_124569: gyro_noise_0.02/straight,seed=101; `results\data\stage10_0053_20261024_190758_124569.csv`
- stage10_0054_20261024_190758_124569: gyro_noise_0.02/straight,seed=102; `results\data\stage10_0054_20261024_190758_124569.csv`
- stage10_0055_20261024_190758_124569: gyro_noise_0.02/straight,seed=103; `results\data\stage10_0055_20261024_190758_124569.csv`
- stage10_0056_20261024_190758_124569: gyro_noise_0.02/straight,seed=104; `results\data\stage10_0056_20261024_190758_124569.csv`
- stage10_0057_20261024_190758_124569: gyro_noise_0.02/straight,seed=105; `results\data\stage10_0057_20261024_190758_124569.csv`
- stage10_0058_20261024_190758_124569: gyro_noise_0.02/arc,seed=101; `results\data\stage10_0058_20261024_190758_124569.csv`
- stage10_0059_20261024_190758_124569: gyro_noise_0.02/arc,seed=102; `results\data\stage10_0059_20261024_190758_124569.csv`
- stage10_0060_20261024_190758_124569: gyro_noise_0.02/arc,seed=103; `results\data\stage10_0060_20261024_190758_124569.csv`
- stage10_0061_20261024_190758_124569: gyro_noise_0.02/arc,seed=104; `results\data\stage10_0061_20261024_190758_124569.csv`
- stage10_0062_20261024_190758_124569: gyro_noise_0.02/arc,seed=105; `results\data\stage10_0062_20261024_190758_124569.csv`
- stage10_0063_20261024_190758_124569: gyro_noise_0.02/spin,seed=101; `results\data\stage10_0063_20261024_190758_124569.csv`
- stage10_0064_20261024_190758_124569: gyro_noise_0.02/spin,seed=102; `results\data\stage10_0064_20261024_190758_124569.csv`
- stage10_0065_20261024_190758_124569: gyro_noise_0.02/spin,seed=103; `results\data\stage10_0065_20261024_190758_124569.csv`
- stage10_0066_20261024_190758_124569: gyro_noise_0.02/spin,seed=104; `results\data\stage10_0066_20261024_190758_124569.csv`
- stage10_0067_20261024_190758_124569: gyro_noise_0.02/spin,seed=105; `results\data\stage10_0067_20261024_190758_124569.csv`
- stage10_0068_20261024_190758_124569: gyro_noise_0.02/square,seed=101; `results\data\stage10_0068_20261024_190758_124569.csv`
- stage10_0069_20261024_190758_124569: gyro_noise_0.02/square,seed=102; `results\data\stage10_0069_20261024_190758_124569.csv`
- stage10_0070_20261024_190758_124569: gyro_noise_0.02/square,seed=103; `results\data\stage10_0070_20261024_190758_124569.csv`
- stage10_0071_20261024_190758_124569: gyro_noise_0.02/square,seed=104; `results\data\stage10_0071_20261024_190758_124569.csv`
- stage10_0072_20261024_190758_124569: gyro_noise_0.02/square,seed=105; `results\data\stage10_0072_20261024_190758_124569.csv`
- stage10_0073_20261024_190758_124569: gyro_noise_0.02/curved,seed=101; `results\data\stage10_0073_20261024_190758_124569.csv`
- stage10_0074_20261024_190758_124569: gyro_noise_0.02/curved,seed=102; `results\data\stage10_0074_20261024_190758_124569.csv`
- stage10_0075_20261024_190758_124569: gyro_noise_0.02/curved,seed=103; `results\data\stage10_0075_20261024_190758_124569.csv`
- stage10_0076_20261024_190758_124569: gyro_noise_0.02/curved,seed=104; `results\data\stage10_0076_20261024_190758_124569.csv`
- stage10_0077_20261024_190758_124569: gyro_noise_0.02/curved,seed=105; `results\data\stage10_0077_20261024_190758_124569.csv`
- stage10_0078_20261024_190758_124569: gyro_noise_0.02/long,seed=101; `results\data\stage10_0078_20261024_190758_124569.csv`
- stage10_0079_20261024_190758_124569: gyro_noise_0.02/long,seed=102; `results\data\stage10_0079_20261024_190758_124569.csv`
- stage10_0080_20261024_190758_124569: gyro_noise_0.02/long,seed=103; `results\data\stage10_0080_20261024_190758_124569.csv`
- stage10_0081_20261024_190758_124569: gyro_noise_0.02/long,seed=104; `results\data\stage10_0081_20261024_190758_124569.csv`
- stage10_0082_20261024_190758_124569: gyro_noise_0.02/long,seed=105; `results\data\stage10_0082_20261024_190758_124569.csv`
- stage10_0083_20261024_190758_124569: gyro_noise_0.02/slip,seed=101; `results\data\stage10_0083_20261024_190758_124569.csv`
- stage10_0084_20261024_190758_124569: gyro_noise_0.02/slip,seed=102; `results\data\stage10_0084_20261024_190758_124569.csv`
- stage10_0085_20261024_190758_124569: gyro_noise_0.02/slip,seed=103; `results\data\stage10_0085_20261024_190758_124569.csv`
- stage10_0086_20261024_190758_124569: gyro_noise_0.02/slip,seed=104; `results\data\stage10_0086_20261024_190758_124569.csv`
- stage10_0087_20261024_190758_124569: gyro_noise_0.02/slip,seed=105; `results\data\stage10_0087_20261024_190758_124569.csv`
- stage10_0088_20261024_190758_124569: gyro_noise_0.08/stationary,seed=101; `results\data\stage10_0088_20261024_190758_124569.csv`
- stage10_0089_20261024_190758_124569: gyro_noise_0.08/stationary,seed=102; `results\data\stage10_0089_20261024_190758_124569.csv`
- stage10_0090_20261024_190758_124569: gyro_noise_0.08/stationary,seed=103; `results\data\stage10_0090_20261024_190758_124569.csv`
- stage10_0091_20261024_190758_124569: gyro_noise_0.08/stationary,seed=104; `results\data\stage10_0091_20261024_190758_124569.csv`
- stage10_0092_20261024_190758_124569: gyro_noise_0.08/stationary,seed=105; `results\data\stage10_0092_20261024_190758_124569.csv`
- stage10_0093_20261024_190758_124569: gyro_noise_0.08/straight,seed=101; `results\data\stage10_0093_20261024_190758_124569.csv`
- stage10_0094_20261024_190758_124569: gyro_noise_0.08/straight,seed=102; `results\data\stage10_0094_20261024_190758_124569.csv`
- stage10_0095_20261024_190758_124569: gyro_noise_0.08/straight,seed=103; `results\data\stage10_0095_20261024_190758_124569.csv`
- stage10_0096_20261024_190758_124569: gyro_noise_0.08/straight,seed=104; `results\data\stage10_0096_20261024_190758_124569.csv`
- stage10_0097_20261024_190758_124569: gyro_noise_0.08/straight,seed=105; `results\data\stage10_0097_20261024_190758_124569.csv`
- stage10_0098_20261024_190758_124569: gyro_noise_0.08/arc,seed=101; `results\data\stage10_0098_20261024_190758_124569.csv`
- stage10_0099_20261024_190758_124569: gyro_noise_0.08/arc,seed=102; `results\data\stage10_0099_20261024_190758_124569.csv`
- stage10_0100_20261024_190758_124569: gyro_noise_0.08/arc,seed=103; `results\data\stage10_0100_20261024_190758_124569.csv`
- stage10_0101_20261024_190758_124569: gyro_noise_0.08/arc,seed=104; `results\data\stage10_0101_20261024_190758_124569.csv`
- stage10_0102_20261024_190758_124569: gyro_noise_0.08/arc,seed=105; `results\data\stage10_0102_20261024_190758_124569.csv`
- stage10_0103_20261024_190758_124569: gyro_noise_0.08/spin,seed=101; `results\data\stage10_0103_20261024_190758_124569.csv`
- stage10_0104_20261024_190758_124569: gyro_noise_0.08/spin,seed=102; `results\data\stage10_0104_20261024_190758_124569.csv`
- stage10_0105_20261024_190758_124569: gyro_noise_0.08/spin,seed=103; `results\data\stage10_0105_20261024_190758_124569.csv`
- stage10_0106_20261024_190758_124569: gyro_noise_0.08/spin,seed=104; `results\data\stage10_0106_20261024_190758_124569.csv`
- stage10_0107_20261024_190758_124569: gyro_noise_0.08/spin,seed=105; `results\data\stage10_0107_20261024_190758_124569.csv`
- stage10_0108_20261024_190758_124569: gyro_noise_0.08/square,seed=101; `results\data\stage10_0108_20261024_190758_124569.csv`
- stage10_0109_20261024_190758_124569: gyro_noise_0.08/square,seed=102; `results\data\stage10_0109_20261024_190758_124569.csv`
- stage10_0110_20261024_190758_124569: gyro_noise_0.08/square,seed=103; `results\data\stage10_0110_20261024_190758_124569.csv`
- stage10_0111_20261024_190758_124569: gyro_noise_0.08/square,seed=104; `results\data\stage10_0111_20261024_190758_124569.csv`
- stage10_0112_20261024_190758_124569: gyro_noise_0.08/square,seed=105; `results\data\stage10_0112_20261024_190758_124569.csv`
- stage10_0113_20261024_190758_124569: gyro_noise_0.08/curved,seed=101; `results\data\stage10_0113_20261024_190758_124569.csv`
- stage10_0114_20261024_190758_124569: gyro_noise_0.08/curved,seed=102; `results\data\stage10_0114_20261024_190758_124569.csv`
- stage10_0115_20261024_190758_124569: gyro_noise_0.08/curved,seed=103; `results\data\stage10_0115_20261024_190758_124569.csv`
- stage10_0116_20261024_190758_124569: gyro_noise_0.08/curved,seed=104; `results\data\stage10_0116_20261024_190758_124569.csv`
- stage10_0117_20261024_190758_124569: gyro_noise_0.08/curved,seed=105; `results\data\stage10_0117_20261024_190758_124569.csv`
- stage10_0118_20261024_190758_124569: gyro_noise_0.08/long,seed=101; `results\data\stage10_0118_20261024_190758_124569.csv`
- stage10_0119_20261024_190758_124569: gyro_noise_0.08/long,seed=102; `results\data\stage10_0119_20261024_190758_124569.csv`
- stage10_0120_20261024_190758_124569: gyro_noise_0.08/long,seed=103; `results\data\stage10_0120_20261024_190758_124569.csv`
- stage10_0121_20261024_190758_124569: gyro_noise_0.08/long,seed=104; `results\data\stage10_0121_20261024_190758_124569.csv`
- stage10_0122_20261024_190758_124569: gyro_noise_0.08/long,seed=105; `results\data\stage10_0122_20261024_190758_124569.csv`
- stage10_0123_20261024_190758_124569: gyro_noise_0.08/slip,seed=101; `results\data\stage10_0123_20261024_190758_124569.csv`
- stage10_0124_20261024_190758_124569: gyro_noise_0.08/slip,seed=102; `results\data\stage10_0124_20261024_190758_124569.csv`
- stage10_0125_20261024_190758_124569: gyro_noise_0.08/slip,seed=103; `results\data\stage10_0125_20261024_190758_124569.csv`
- stage10_0126_20261024_190758_124569: gyro_noise_0.08/slip,seed=104; `results\data\stage10_0126_20261024_190758_124569.csv`
- stage10_0127_20261024_190758_124569: gyro_noise_0.08/slip,seed=105; `results\data\stage10_0127_20261024_190758_124569.csv`
- stage10_0128_20261024_190758_124569: accel_noise_0.02/stationary,seed=101; `results\data\stage10_0128_20261024_190758_124569.csv`
- stage10_0129_20261024_190758_124569: accel_noise_0.02/stationary,seed=102; `results\data\stage10_0129_20261024_190758_124569.csv`
- stage10_0130_20261024_190758_124569: accel_noise_0.02/stationary,seed=103; `results\data\stage10_0130_20261024_190758_124569.csv`
- stage10_0131_20261024_190758_124569: accel_noise_0.02/stationary,seed=104; `results\data\stage10_0131_20261024_190758_124569.csv`
- stage10_0132_20261024_190758_124569: accel_noise_0.02/stationary,seed=105; `results\data\stage10_0132_20261024_190758_124569.csv`
- stage10_0133_20261024_190758_124569: accel_noise_0.02/straight,seed=101; `results\data\stage10_0133_20261024_190758_124569.csv`
- stage10_0134_20261024_190758_124569: accel_noise_0.02/straight,seed=102; `results\data\stage10_0134_20261024_190758_124569.csv`
- stage10_0135_20261024_190758_124569: accel_noise_0.02/straight,seed=103; `results\data\stage10_0135_20261024_190758_124569.csv`
- stage10_0136_20261024_190758_124569: accel_noise_0.02/straight,seed=104; `results\data\stage10_0136_20261024_190758_124569.csv`
- stage10_0137_20261024_190758_124569: accel_noise_0.02/straight,seed=105; `results\data\stage10_0137_20261024_190758_124569.csv`
- stage10_0138_20261024_190758_124569: accel_noise_0.02/arc,seed=101; `results\data\stage10_0138_20261024_190758_124569.csv`
- stage10_0139_20261024_190758_124569: accel_noise_0.02/arc,seed=102; `results\data\stage10_0139_20261024_190758_124569.csv`
- stage10_0140_20261024_190758_124569: accel_noise_0.02/arc,seed=103; `results\data\stage10_0140_20261024_190758_124569.csv`
- stage10_0141_20261024_190758_124569: accel_noise_0.02/arc,seed=104; `results\data\stage10_0141_20261024_190758_124569.csv`
- stage10_0142_20261024_190758_124569: accel_noise_0.02/arc,seed=105; `results\data\stage10_0142_20261024_190758_124569.csv`
- stage10_0143_20261024_190758_124569: accel_noise_0.02/spin,seed=101; `results\data\stage10_0143_20261024_190758_124569.csv`
- stage10_0144_20261024_190758_124569: accel_noise_0.02/spin,seed=102; `results\data\stage10_0144_20261024_190758_124569.csv`
- stage10_0145_20261024_190758_124569: accel_noise_0.02/spin,seed=103; `results\data\stage10_0145_20261024_190758_124569.csv`
- stage10_0146_20261024_190758_124569: accel_noise_0.02/spin,seed=104; `results\data\stage10_0146_20261024_190758_124569.csv`
- stage10_0147_20261024_190758_124569: accel_noise_0.02/spin,seed=105; `results\data\stage10_0147_20261024_190758_124569.csv`
- stage10_0148_20261024_190758_124569: accel_noise_0.02/square,seed=101; `results\data\stage10_0148_20261024_190758_124569.csv`
- stage10_0149_20261024_190758_124569: accel_noise_0.02/square,seed=102; `results\data\stage10_0149_20261024_190758_124569.csv`
- stage10_0150_20261024_190758_124569: accel_noise_0.02/square,seed=103; `results\data\stage10_0150_20261024_190758_124569.csv`
- stage10_0151_20261024_190758_124569: accel_noise_0.02/square,seed=104; `results\data\stage10_0151_20261024_190758_124569.csv`
- stage10_0152_20261024_190758_124569: accel_noise_0.02/square,seed=105; `results\data\stage10_0152_20261024_190758_124569.csv`
- stage10_0153_20261024_190758_124569: accel_noise_0.02/curved,seed=101; `results\data\stage10_0153_20261024_190758_124569.csv`
- stage10_0154_20261024_190758_124569: accel_noise_0.02/curved,seed=102; `results\data\stage10_0154_20261024_190758_124569.csv`
- stage10_0155_20261024_190758_124569: accel_noise_0.02/curved,seed=103; `results\data\stage10_0155_20261024_190758_124569.csv`
- stage10_0156_20261024_190758_124569: accel_noise_0.02/curved,seed=104; `results\data\stage10_0156_20261024_190758_124569.csv`
- stage10_0157_20261024_190758_124569: accel_noise_0.02/curved,seed=105; `results\data\stage10_0157_20261024_190758_124569.csv`
- stage10_0158_20261024_190758_124569: accel_noise_0.02/long,seed=101; `results\data\stage10_0158_20261024_190758_124569.csv`
- stage10_0159_20261024_190758_124569: accel_noise_0.02/long,seed=102; `results\data\stage10_0159_20261024_190758_124569.csv`
- stage10_0160_20261024_190758_124569: accel_noise_0.02/long,seed=103; `results\data\stage10_0160_20261024_190758_124569.csv`
- stage10_0161_20261024_190758_124569: accel_noise_0.02/long,seed=104; `results\data\stage10_0161_20261024_190758_124569.csv`
- stage10_0162_20261024_190758_124569: accel_noise_0.02/long,seed=105; `results\data\stage10_0162_20261024_190758_124569.csv`
- stage10_0163_20261024_190758_124569: accel_noise_0.02/slip,seed=101; `results\data\stage10_0163_20261024_190758_124569.csv`
- stage10_0164_20261024_190758_124569: accel_noise_0.02/slip,seed=102; `results\data\stage10_0164_20261024_190758_124569.csv`
- stage10_0165_20261024_190758_124569: accel_noise_0.02/slip,seed=103; `results\data\stage10_0165_20261024_190758_124569.csv`
- stage10_0166_20261024_190758_124569: accel_noise_0.02/slip,seed=104; `results\data\stage10_0166_20261024_190758_124569.csv`
- stage10_0167_20261024_190758_124569: accel_noise_0.02/slip,seed=105; `results\data\stage10_0167_20261024_190758_124569.csv`
- stage10_0168_20261024_190758_124569: accel_noise_0.1/stationary,seed=101; `results\data\stage10_0168_20261024_190758_124569.csv`
- stage10_0169_20261024_190758_124569: accel_noise_0.1/stationary,seed=102; `results\data\stage10_0169_20261024_190758_124569.csv`
- stage10_0170_20261024_190758_124569: accel_noise_0.1/stationary,seed=103; `results\data\stage10_0170_20261024_190758_124569.csv`
- stage10_0171_20261024_190758_124569: accel_noise_0.1/stationary,seed=104; `results\data\stage10_0171_20261024_190758_124569.csv`
- stage10_0172_20261024_190758_124569: accel_noise_0.1/stationary,seed=105; `results\data\stage10_0172_20261024_190758_124569.csv`
- stage10_0173_20261024_190758_124569: accel_noise_0.1/straight,seed=101; `results\data\stage10_0173_20261024_190758_124569.csv`
- stage10_0174_20261024_190758_124569: accel_noise_0.1/straight,seed=102; `results\data\stage10_0174_20261024_190758_124569.csv`
- stage10_0175_20261024_190758_124569: accel_noise_0.1/straight,seed=103; `results\data\stage10_0175_20261024_190758_124569.csv`
- stage10_0176_20261024_190758_124569: accel_noise_0.1/straight,seed=104; `results\data\stage10_0176_20261024_190758_124569.csv`
- stage10_0177_20261024_190758_124569: accel_noise_0.1/straight,seed=105; `results\data\stage10_0177_20261024_190758_124569.csv`
- stage10_0178_20261024_190758_124569: accel_noise_0.1/arc,seed=101; `results\data\stage10_0178_20261024_190758_124569.csv`
- stage10_0179_20261024_190758_124569: accel_noise_0.1/arc,seed=102; `results\data\stage10_0179_20261024_190758_124569.csv`
- stage10_0180_20261024_190758_124569: accel_noise_0.1/arc,seed=103; `results\data\stage10_0180_20261024_190758_124569.csv`
- stage10_0181_20261024_190758_124569: accel_noise_0.1/arc,seed=104; `results\data\stage10_0181_20261024_190758_124569.csv`
- stage10_0182_20261024_190758_124569: accel_noise_0.1/arc,seed=105; `results\data\stage10_0182_20261024_190758_124569.csv`
- stage10_0183_20261024_190758_124569: accel_noise_0.1/spin,seed=101; `results\data\stage10_0183_20261024_190758_124569.csv`
- stage10_0184_20261024_190758_124569: accel_noise_0.1/spin,seed=102; `results\data\stage10_0184_20261024_190758_124569.csv`
- stage10_0185_20261024_190758_124569: accel_noise_0.1/spin,seed=103; `results\data\stage10_0185_20261024_190758_124569.csv`
- stage10_0186_20261024_190758_124569: accel_noise_0.1/spin,seed=104; `results\data\stage10_0186_20261024_190758_124569.csv`
- stage10_0187_20261024_190758_124569: accel_noise_0.1/spin,seed=105; `results\data\stage10_0187_20261024_190758_124569.csv`
- stage10_0188_20261024_190758_124569: accel_noise_0.1/square,seed=101; `results\data\stage10_0188_20261024_190758_124569.csv`
- stage10_0189_20261024_190758_124569: accel_noise_0.1/square,seed=102; `results\data\stage10_0189_20261024_190758_124569.csv`
- stage10_0190_20261024_190758_124569: accel_noise_0.1/square,seed=103; `results\data\stage10_0190_20261024_190758_124569.csv`
- stage10_0191_20261024_190758_124569: accel_noise_0.1/square,seed=104; `results\data\stage10_0191_20261024_190758_124569.csv`
- stage10_0192_20261024_190758_124569: accel_noise_0.1/square,seed=105; `results\data\stage10_0192_20261024_190758_124569.csv`
- stage10_0193_20261024_190758_124569: accel_noise_0.1/curved,seed=101; `results\data\stage10_0193_20261024_190758_124569.csv`
- stage10_0194_20261024_190758_124569: accel_noise_0.1/curved,seed=102; `results\data\stage10_0194_20261024_190758_124569.csv`
- stage10_0195_20261024_190758_124569: accel_noise_0.1/curved,seed=103; `results\data\stage10_0195_20261024_190758_124569.csv`
- stage10_0196_20261024_190758_124569: accel_noise_0.1/curved,seed=104; `results\data\stage10_0196_20261024_190758_124569.csv`
- stage10_0197_20261024_190758_124569: accel_noise_0.1/curved,seed=105; `results\data\stage10_0197_20261024_190758_124569.csv`
- stage10_0198_20261024_190758_124569: accel_noise_0.1/long,seed=101; `results\data\stage10_0198_20261024_190758_124569.csv`
- stage10_0199_20261024_190758_124569: accel_noise_0.1/long,seed=102; `results\data\stage10_0199_20261024_190758_124569.csv`
- stage10_0200_20261024_190758_124569: accel_noise_0.1/long,seed=103; `results\data\stage10_0200_20261024_190758_124569.csv`
- stage10_0201_20261024_190758_124569: accel_noise_0.1/long,seed=104; `results\data\stage10_0201_20261024_190758_124569.csv`
- stage10_0202_20261024_190758_124569: accel_noise_0.1/long,seed=105; `results\data\stage10_0202_20261024_190758_124569.csv`
- stage10_0203_20261024_190758_124569: accel_noise_0.1/slip,seed=101; `results\data\stage10_0203_20261024_190758_124569.csv`
- stage10_0204_20261024_190758_124569: accel_noise_0.1/slip,seed=102; `results\data\stage10_0204_20261024_190758_124569.csv`
- stage10_0205_20261024_190758_124569: accel_noise_0.1/slip,seed=103; `results\data\stage10_0205_20261024_190758_124569.csv`
- stage10_0206_20261024_190758_124569: accel_noise_0.1/slip,seed=104; `results\data\stage10_0206_20261024_190758_124569.csv`
- stage10_0207_20261024_190758_124569: accel_noise_0.1/slip,seed=105; `results\data\stage10_0207_20261024_190758_124569.csv`
- stage10_0208_20261024_190758_124569: accel_noise_0.4/stationary,seed=101; `results\data\stage10_0208_20261024_190758_124569.csv`
- stage10_0209_20261024_190758_124569: accel_noise_0.4/stationary,seed=102; `results\data\stage10_0209_20261024_190758_124569.csv`
- stage10_0210_20261024_190758_124569: accel_noise_0.4/stationary,seed=103; `results\data\stage10_0210_20261024_190758_124569.csv`
- stage10_0211_20261024_190758_124569: accel_noise_0.4/stationary,seed=104; `results\data\stage10_0211_20261024_190758_124569.csv`
- stage10_0212_20261024_190758_124569: accel_noise_0.4/stationary,seed=105; `results\data\stage10_0212_20261024_190758_124569.csv`
- stage10_0213_20261024_190758_124569: accel_noise_0.4/straight,seed=101; `results\data\stage10_0213_20261024_190758_124569.csv`
- stage10_0214_20261024_190758_124569: accel_noise_0.4/straight,seed=102; `results\data\stage10_0214_20261024_190758_124569.csv`
- stage10_0215_20261024_190758_124569: accel_noise_0.4/straight,seed=103; `results\data\stage10_0215_20261024_190758_124569.csv`
- stage10_0216_20261024_190758_124569: accel_noise_0.4/straight,seed=104; `results\data\stage10_0216_20261024_190758_124569.csv`
- stage10_0217_20261024_190758_124569: accel_noise_0.4/straight,seed=105; `results\data\stage10_0217_20261024_190758_124569.csv`
- stage10_0218_20261024_190758_124569: accel_noise_0.4/arc,seed=101; `results\data\stage10_0218_20261024_190758_124569.csv`
- stage10_0219_20261024_190758_124569: accel_noise_0.4/arc,seed=102; `results\data\stage10_0219_20261024_190758_124569.csv`
- stage10_0220_20261024_190758_124569: accel_noise_0.4/arc,seed=103; `results\data\stage10_0220_20261024_190758_124569.csv`
- stage10_0221_20261024_190758_124569: accel_noise_0.4/arc,seed=104; `results\data\stage10_0221_20261024_190758_124569.csv`
- stage10_0222_20261024_190758_124569: accel_noise_0.4/arc,seed=105; `results\data\stage10_0222_20261024_190758_124569.csv`
- stage10_0223_20261024_190758_124569: accel_noise_0.4/spin,seed=101; `results\data\stage10_0223_20261024_190758_124569.csv`
- stage10_0224_20261024_190758_124569: accel_noise_0.4/spin,seed=102; `results\data\stage10_0224_20261024_190758_124569.csv`
- stage10_0225_20261024_190758_124569: accel_noise_0.4/spin,seed=103; `results\data\stage10_0225_20261024_190758_124569.csv`
- stage10_0226_20261024_190758_124569: accel_noise_0.4/spin,seed=104; `results\data\stage10_0226_20261024_190758_124569.csv`
- stage10_0227_20261024_190758_124569: accel_noise_0.4/spin,seed=105; `results\data\stage10_0227_20261024_190758_124569.csv`
- stage10_0228_20261024_190758_124569: accel_noise_0.4/square,seed=101; `results\data\stage10_0228_20261024_190758_124569.csv`
- stage10_0229_20261024_190758_124569: accel_noise_0.4/square,seed=102; `results\data\stage10_0229_20261024_190758_124569.csv`
- stage10_0230_20261024_190758_124569: accel_noise_0.4/square,seed=103; `results\data\stage10_0230_20261024_190758_124569.csv`
- stage10_0231_20261024_190758_124569: accel_noise_0.4/square,seed=104; `results\data\stage10_0231_20261024_190758_124569.csv`
- stage10_0232_20261024_190758_124569: accel_noise_0.4/square,seed=105; `results\data\stage10_0232_20261024_190758_124569.csv`
- stage10_0233_20261024_190758_124569: accel_noise_0.4/curved,seed=101; `results\data\stage10_0233_20261024_190758_124569.csv`
- stage10_0234_20261024_190758_124569: accel_noise_0.4/curved,seed=102; `results\data\stage10_0234_20261024_190758_124569.csv`
- stage10_0235_20261024_190758_124569: accel_noise_0.4/curved,seed=103; `results\data\stage10_0235_20261024_190758_124569.csv`
- stage10_0236_20261024_190758_124569: accel_noise_0.4/curved,seed=104; `results\data\stage10_0236_20261024_190758_124569.csv`
- stage10_0237_20261024_190758_124569: accel_noise_0.4/curved,seed=105; `results\data\stage10_0237_20261024_190758_124569.csv`
- stage10_0238_20261024_190758_124569: accel_noise_0.4/long,seed=101; `results\data\stage10_0238_20261024_190758_124569.csv`
- stage10_0239_20261024_190758_124569: accel_noise_0.4/long,seed=102; `results\data\stage10_0239_20261024_190758_124569.csv`
- stage10_0240_20261024_190758_124569: accel_noise_0.4/long,seed=103; `results\data\stage10_0240_20261024_190758_124569.csv`
- stage10_0241_20261024_190758_124569: accel_noise_0.4/long,seed=104; `results\data\stage10_0241_20261024_190758_124569.csv`
- stage10_0242_20261024_190758_124569: accel_noise_0.4/long,seed=105; `results\data\stage10_0242_20261024_190758_124569.csv`
- stage10_0243_20261024_190758_124569: accel_noise_0.4/slip,seed=101; `results\data\stage10_0243_20261024_190758_124569.csv`
- stage10_0244_20261024_190758_124569: accel_noise_0.4/slip,seed=102; `results\data\stage10_0244_20261024_190758_124569.csv`
- stage10_0245_20261024_190758_124569: accel_noise_0.4/slip,seed=103; `results\data\stage10_0245_20261024_190758_124569.csv`
- stage10_0246_20261024_190758_124569: accel_noise_0.4/slip,seed=104; `results\data\stage10_0246_20261024_190758_124569.csv`
- stage10_0247_20261024_190758_124569: accel_noise_0.4/slip,seed=105; `results\data\stage10_0247_20261024_190758_124569.csv`
- stage10_0248_20261024_190758_124569: gyro_bias_positive/stationary,seed=None; `results\data\stage10_0248_20261024_190758_124569.csv`
- stage10_0249_20261024_190758_124569: gyro_bias_positive/straight,seed=None; `results\data\stage10_0249_20261024_190758_124569.csv`
- stage10_0250_20261024_190758_124569: gyro_bias_positive/arc,seed=None; `results\data\stage10_0250_20261024_190758_124569.csv`
- stage10_0251_20261024_190758_124569: gyro_bias_positive/spin,seed=None; `results\data\stage10_0251_20261024_190758_124569.csv`
- stage10_0252_20261024_190758_124569: gyro_bias_positive/square,seed=None; `results\data\stage10_0252_20261024_190758_124569.csv`
- stage10_0253_20261024_190758_124569: gyro_bias_positive/curved,seed=None; `results\data\stage10_0253_20261024_190758_124569.csv`
- stage10_0254_20261024_190758_124569: gyro_bias_positive/long,seed=None; `results\data\stage10_0254_20261024_190758_124569.csv`
- stage10_0255_20261024_190758_124569: gyro_bias_positive/slip,seed=None; `results\data\stage10_0255_20261024_190758_124569.csv`
- stage10_0256_20261024_190758_124569: gyro_bias_negative/stationary,seed=None; `results\data\stage10_0256_20261024_190758_124569.csv`
- stage10_0257_20261024_190758_124569: gyro_bias_negative/straight,seed=None; `results\data\stage10_0257_20261024_190758_124569.csv`
- stage10_0258_20261024_190758_124569: gyro_bias_negative/arc,seed=None; `results\data\stage10_0258_20261024_190758_124569.csv`
- stage10_0259_20261024_190758_124569: gyro_bias_negative/spin,seed=None; `results\data\stage10_0259_20261024_190758_124569.csv`
- stage10_0260_20261024_190758_124569: gyro_bias_negative/square,seed=None; `results\data\stage10_0260_20261024_190758_124569.csv`
- stage10_0261_20261024_190758_124569: gyro_bias_negative/curved,seed=None; `results\data\stage10_0261_20261024_190758_124569.csv`
- stage10_0262_20261024_190758_124569: gyro_bias_negative/long,seed=None; `results\data\stage10_0262_20261024_190758_124569.csv`
- stage10_0263_20261024_190758_124569: gyro_bias_negative/slip,seed=None; `results\data\stage10_0263_20261024_190758_124569.csv`
- stage10_0264_20261024_190758_124569: accel_bias/stationary,seed=None; `results\data\stage10_0264_20261024_190758_124569.csv`
- stage10_0265_20261024_190758_124569: accel_bias/straight,seed=None; `results\data\stage10_0265_20261024_190758_124569.csv`
- stage10_0266_20261024_190758_124569: accel_bias/arc,seed=None; `results\data\stage10_0266_20261024_190758_124569.csv`
- stage10_0267_20261024_190758_124569: accel_bias/spin,seed=None; `results\data\stage10_0267_20261024_190758_124569.csv`
- stage10_0268_20261024_190758_124569: accel_bias/square,seed=None; `results\data\stage10_0268_20261024_190758_124569.csv`
- stage10_0269_20261024_190758_124569: accel_bias/curved,seed=None; `results\data\stage10_0269_20261024_190758_124569.csv`
- stage10_0270_20261024_190758_124569: accel_bias/long,seed=None; `results\data\stage10_0270_20261024_190758_124569.csv`
- stage10_0271_20261024_190758_124569: accel_bias/slip,seed=None; `results\data\stage10_0271_20261024_190758_124569.csv`
- stage10_0272_20261024_190758_124569: gyro_rw/stationary,seed=101; `results\data\stage10_0272_20261024_190758_124569.csv`
- stage10_0273_20261024_190758_124569: gyro_rw/stationary,seed=102; `results\data\stage10_0273_20261024_190758_124569.csv`
- stage10_0274_20261024_190758_124569: gyro_rw/stationary,seed=103; `results\data\stage10_0274_20261024_190758_124569.csv`
- stage10_0275_20261024_190758_124569: gyro_rw/stationary,seed=104; `results\data\stage10_0275_20261024_190758_124569.csv`
- stage10_0276_20261024_190758_124569: gyro_rw/stationary,seed=105; `results\data\stage10_0276_20261024_190758_124569.csv`
- stage10_0277_20261024_190758_124569: gyro_rw/straight,seed=101; `results\data\stage10_0277_20261024_190758_124569.csv`
- stage10_0278_20261024_190758_124569: gyro_rw/straight,seed=102; `results\data\stage10_0278_20261024_190758_124569.csv`
- stage10_0279_20261024_190758_124569: gyro_rw/straight,seed=103; `results\data\stage10_0279_20261024_190758_124569.csv`
- stage10_0280_20261024_190758_124569: gyro_rw/straight,seed=104; `results\data\stage10_0280_20261024_190758_124569.csv`
- stage10_0281_20261024_190758_124569: gyro_rw/straight,seed=105; `results\data\stage10_0281_20261024_190758_124569.csv`
- stage10_0282_20261024_190758_124569: gyro_rw/arc,seed=101; `results\data\stage10_0282_20261024_190758_124569.csv`
- stage10_0283_20261024_190758_124569: gyro_rw/arc,seed=102; `results\data\stage10_0283_20261024_190758_124569.csv`
- stage10_0284_20261024_190758_124569: gyro_rw/arc,seed=103; `results\data\stage10_0284_20261024_190758_124569.csv`
- stage10_0285_20261024_190758_124569: gyro_rw/arc,seed=104; `results\data\stage10_0285_20261024_190758_124569.csv`
- stage10_0286_20261024_190758_124569: gyro_rw/arc,seed=105; `results\data\stage10_0286_20261024_190758_124569.csv`
- stage10_0287_20261024_190758_124569: gyro_rw/spin,seed=101; `results\data\stage10_0287_20261024_190758_124569.csv`
- stage10_0288_20261024_190758_124569: gyro_rw/spin,seed=102; `results\data\stage10_0288_20261024_190758_124569.csv`
- stage10_0289_20261024_190758_124569: gyro_rw/spin,seed=103; `results\data\stage10_0289_20261024_190758_124569.csv`
- stage10_0290_20261024_190758_124569: gyro_rw/spin,seed=104; `results\data\stage10_0290_20261024_190758_124569.csv`
- stage10_0291_20261024_190758_124569: gyro_rw/spin,seed=105; `results\data\stage10_0291_20261024_190758_124569.csv`
- stage10_0292_20261024_190758_124569: gyro_rw/square,seed=101; `results\data\stage10_0292_20261024_190758_124569.csv`
- stage10_0293_20261024_190758_124569: gyro_rw/square,seed=102; `results\data\stage10_0293_20261024_190758_124569.csv`
- stage10_0294_20261024_190758_124569: gyro_rw/square,seed=103; `results\data\stage10_0294_20261024_190758_124569.csv`
- stage10_0295_20261024_190758_124569: gyro_rw/square,seed=104; `results\data\stage10_0295_20261024_190758_124569.csv`
- stage10_0296_20261024_190758_124569: gyro_rw/square,seed=105; `results\data\stage10_0296_20261024_190758_124569.csv`
- stage10_0297_20261024_190758_124569: gyro_rw/curved,seed=101; `results\data\stage10_0297_20261024_190758_124569.csv`
- stage10_0298_20261024_190758_124569: gyro_rw/curved,seed=102; `results\data\stage10_0298_20261024_190758_124569.csv`
- stage10_0299_20261024_190758_124569: gyro_rw/curved,seed=103; `results\data\stage10_0299_20261024_190758_124569.csv`
- stage10_0300_20261024_190758_124569: gyro_rw/curved,seed=104; `results\data\stage10_0300_20261024_190758_124569.csv`
- stage10_0301_20261024_190758_124569: gyro_rw/curved,seed=105; `results\data\stage10_0301_20261024_190758_124569.csv`
- stage10_0302_20261024_190758_124569: gyro_rw/long,seed=101; `results\data\stage10_0302_20261024_190758_124569.csv`
- stage10_0303_20261024_190758_124569: gyro_rw/long,seed=102; `results\data\stage10_0303_20261024_190758_124569.csv`
- stage10_0304_20261024_190758_124569: gyro_rw/long,seed=103; `results\data\stage10_0304_20261024_190758_124569.csv`
- stage10_0305_20261024_190758_124569: gyro_rw/long,seed=104; `results\data\stage10_0305_20261024_190758_124569.csv`
- stage10_0306_20261024_190758_124569: gyro_rw/long,seed=105; `results\data\stage10_0306_20261024_190758_124569.csv`
- stage10_0307_20261024_190758_124569: gyro_rw/slip,seed=101; `results\data\stage10_0307_20261024_190758_124569.csv`
- stage10_0308_20261024_190758_124569: gyro_rw/slip,seed=102; `results\data\stage10_0308_20261024_190758_124569.csv`
- stage10_0309_20261024_190758_124569: gyro_rw/slip,seed=103; `results\data\stage10_0309_20261024_190758_124569.csv`
- stage10_0310_20261024_190758_124569: gyro_rw/slip,seed=104; `results\data\stage10_0310_20261024_190758_124569.csv`
- stage10_0311_20261024_190758_124569: gyro_rw/slip,seed=105; `results\data\stage10_0311_20261024_190758_124569.csv`
- stage10_0312_20261024_190758_124569: accel_rw/stationary,seed=101; `results\data\stage10_0312_20261024_190758_124569.csv`
- stage10_0313_20261024_190758_124569: accel_rw/stationary,seed=102; `results\data\stage10_0313_20261024_190758_124569.csv`
- stage10_0314_20261024_190758_124569: accel_rw/stationary,seed=103; `results\data\stage10_0314_20261024_190758_124569.csv`
- stage10_0315_20261024_190758_124569: accel_rw/stationary,seed=104; `results\data\stage10_0315_20261024_190758_124569.csv`
- stage10_0316_20261024_190758_124569: accel_rw/stationary,seed=105; `results\data\stage10_0316_20261024_190758_124569.csv`
- stage10_0317_20261024_190758_124569: accel_rw/straight,seed=101; `results\data\stage10_0317_20261024_190758_124569.csv`
- stage10_0318_20261024_190758_124569: accel_rw/straight,seed=102; `results\data\stage10_0318_20261024_190758_124569.csv`
- stage10_0319_20261024_190758_124569: accel_rw/straight,seed=103; `results\data\stage10_0319_20261024_190758_124569.csv`
- stage10_0320_20261024_190758_124569: accel_rw/straight,seed=104; `results\data\stage10_0320_20261024_190758_124569.csv`
- stage10_0321_20261024_190758_124569: accel_rw/straight,seed=105; `results\data\stage10_0321_20261024_190758_124569.csv`
- stage10_0322_20261024_190758_124569: accel_rw/arc,seed=101; `results\data\stage10_0322_20261024_190758_124569.csv`
- stage10_0323_20261024_190758_124569: accel_rw/arc,seed=102; `results\data\stage10_0323_20261024_190758_124569.csv`
- stage10_0324_20261024_190758_124569: accel_rw/arc,seed=103; `results\data\stage10_0324_20261024_190758_124569.csv`
- stage10_0325_20261024_190758_124569: accel_rw/arc,seed=104; `results\data\stage10_0325_20261024_190758_124569.csv`
- stage10_0326_20261024_190758_124569: accel_rw/arc,seed=105; `results\data\stage10_0326_20261024_190758_124569.csv`
- stage10_0327_20261024_190758_124569: accel_rw/spin,seed=101; `results\data\stage10_0327_20261024_190758_124569.csv`
- stage10_0328_20261024_190758_124569: accel_rw/spin,seed=102; `results\data\stage10_0328_20261024_190758_124569.csv`
- stage10_0329_20261024_190758_124569: accel_rw/spin,seed=103; `results\data\stage10_0329_20261024_190758_124569.csv`
- stage10_0330_20261024_190758_124569: accel_rw/spin,seed=104; `results\data\stage10_0330_20261024_190758_124569.csv`
- stage10_0331_20261024_190758_124569: accel_rw/spin,seed=105; `results\data\stage10_0331_20261024_190758_124569.csv`
- stage10_0332_20261024_190758_124569: accel_rw/square,seed=101; `results\data\stage10_0332_20261024_190758_124569.csv`
- stage10_0333_20261024_190758_124569: accel_rw/square,seed=102; `results\data\stage10_0333_20261024_190758_124569.csv`
- stage10_0334_20261024_190758_124569: accel_rw/square,seed=103; `results\data\stage10_0334_20261024_190758_124569.csv`
- stage10_0335_20261024_190758_124569: accel_rw/square,seed=104; `results\data\stage10_0335_20261024_190758_124569.csv`
- stage10_0336_20261024_190758_124569: accel_rw/square,seed=105; `results\data\stage10_0336_20261024_190758_124569.csv`
- stage10_0337_20261024_190758_124569: accel_rw/curved,seed=101; `results\data\stage10_0337_20261024_190758_124569.csv`
- stage10_0338_20261024_190758_124569: accel_rw/curved,seed=102; `results\data\stage10_0338_20261024_190758_124569.csv`
- stage10_0339_20261024_190758_124569: accel_rw/curved,seed=103; `results\data\stage10_0339_20261024_190758_124569.csv`
- stage10_0340_20261024_190758_124569: accel_rw/curved,seed=104; `results\data\stage10_0340_20261024_190758_124569.csv`
- stage10_0341_20261024_190758_124569: accel_rw/curved,seed=105; `results\data\stage10_0341_20261024_190758_124569.csv`
- stage10_0342_20261024_190758_124569: accel_rw/long,seed=101; `results\data\stage10_0342_20261024_190758_124569.csv`
- stage10_0343_20261024_190758_124569: accel_rw/long,seed=102; `results\data\stage10_0343_20261024_190758_124569.csv`
- stage10_0344_20261024_190758_124569: accel_rw/long,seed=103; `results\data\stage10_0344_20261024_190758_124569.csv`
- stage10_0345_20261024_190758_124569: accel_rw/long,seed=104; `results\data\stage10_0345_20261024_190758_124569.csv`
- stage10_0346_20261024_190758_124569: accel_rw/long,seed=105; `results\data\stage10_0346_20261024_190758_124569.csv`
- stage10_0347_20261024_190758_124569: accel_rw/slip,seed=101; `results\data\stage10_0347_20261024_190758_124569.csv`
- stage10_0348_20261024_190758_124569: accel_rw/slip,seed=102; `results\data\stage10_0348_20261024_190758_124569.csv`
- stage10_0349_20261024_190758_124569: accel_rw/slip,seed=103; `results\data\stage10_0349_20261024_190758_124569.csv`
- stage10_0350_20261024_190758_124569: accel_rw/slip,seed=104; `results\data\stage10_0350_20261024_190758_124569.csv`
- stage10_0351_20261024_190758_124569: accel_rw/slip,seed=105; `results\data\stage10_0351_20261024_190758_124569.csv`
- stage10_0352_20261024_190758_124569: combined/stationary,seed=101; `results\data\stage10_0352_20261024_190758_124569.csv`
- stage10_0353_20261024_190758_124569: combined/stationary,seed=102; `results\data\stage10_0353_20261024_190758_124569.csv`
- stage10_0354_20261024_190758_124569: combined/stationary,seed=103; `results\data\stage10_0354_20261024_190758_124569.csv`
- stage10_0355_20261024_190758_124569: combined/stationary,seed=104; `results\data\stage10_0355_20261024_190758_124569.csv`
- stage10_0356_20261024_190758_124569: combined/stationary,seed=105; `results\data\stage10_0356_20261024_190758_124569.csv`
- stage10_0357_20261024_190758_124569: combined/straight,seed=101; `results\data\stage10_0357_20261024_190758_124569.csv`
- stage10_0358_20261024_190758_124569: combined/straight,seed=102; `results\data\stage10_0358_20261024_190758_124569.csv`
- stage10_0359_20261024_190758_124569: combined/straight,seed=103; `results\data\stage10_0359_20261024_190758_124569.csv`
- stage10_0360_20261024_190758_124569: combined/straight,seed=104; `results\data\stage10_0360_20261024_190758_124569.csv`
- stage10_0361_20261024_190758_124569: combined/straight,seed=105; `results\data\stage10_0361_20261024_190758_124569.csv`
- stage10_0362_20261024_190758_124569: combined/arc,seed=101; `results\data\stage10_0362_20261024_190758_124569.csv`
- stage10_0363_20261024_190758_124569: combined/arc,seed=102; `results\data\stage10_0363_20261024_190758_124569.csv`
- stage10_0364_20261024_190758_124569: combined/arc,seed=103; `results\data\stage10_0364_20261024_190758_124569.csv`
- stage10_0365_20261024_190758_124569: combined/arc,seed=104; `results\data\stage10_0365_20261024_190758_124569.csv`
- stage10_0366_20261024_190758_124569: combined/arc,seed=105; `results\data\stage10_0366_20261024_190758_124569.csv`
- stage10_0367_20261024_190758_124569: combined/spin,seed=101; `results\data\stage10_0367_20261024_190758_124569.csv`
- stage10_0368_20261024_190758_124569: combined/spin,seed=102; `results\data\stage10_0368_20261024_190758_124569.csv`
- stage10_0369_20261024_190758_124569: combined/spin,seed=103; `results\data\stage10_0369_20261024_190758_124569.csv`
- stage10_0370_20261024_190758_124569: combined/spin,seed=104; `results\data\stage10_0370_20261024_190758_124569.csv`
- stage10_0371_20261024_190758_124569: combined/spin,seed=105; `results\data\stage10_0371_20261024_190758_124569.csv`
- stage10_0372_20261024_190758_124569: combined/square,seed=101; `results\data\stage10_0372_20261024_190758_124569.csv`
- stage10_0373_20261024_190758_124569: combined/square,seed=102; `results\data\stage10_0373_20261024_190758_124569.csv`
- stage10_0374_20261024_190758_124569: combined/square,seed=103; `results\data\stage10_0374_20261024_190758_124569.csv`
- stage10_0375_20261024_190758_124569: combined/square,seed=104; `results\data\stage10_0375_20261024_190758_124569.csv`
- stage10_0376_20261024_190758_124569: combined/square,seed=105; `results\data\stage10_0376_20261024_190758_124569.csv`
- stage10_0377_20261024_190758_124569: combined/curved,seed=101; `results\data\stage10_0377_20261024_190758_124569.csv`
- stage10_0378_20261024_190758_124569: combined/curved,seed=102; `results\data\stage10_0378_20261024_190758_124569.csv`
- stage10_0379_20261024_190758_124569: combined/curved,seed=103; `results\data\stage10_0379_20261024_190758_124569.csv`
- stage10_0380_20261024_190758_124569: combined/curved,seed=104; `results\data\stage10_0380_20261024_190758_124569.csv`
- stage10_0381_20261024_190758_124569: combined/curved,seed=105; `results\data\stage10_0381_20261024_190758_124569.csv`
- stage10_0382_20261024_190758_124569: combined/long,seed=101; `results\data\stage10_0382_20261024_190758_124569.csv`
- stage10_0383_20261024_190758_124569: combined/long,seed=102; `results\data\stage10_0383_20261024_190758_124569.csv`
- stage10_0384_20261024_190758_124569: combined/long,seed=103; `results\data\stage10_0384_20261024_190758_124569.csv`
- stage10_0385_20261024_190758_124569: combined/long,seed=104; `results\data\stage10_0385_20261024_190758_124569.csv`
- stage10_0386_20261024_190758_124569: combined/long,seed=105; `results\data\stage10_0386_20261024_190758_124569.csv`
- stage10_0387_20261024_190758_124569: combined/slip,seed=101; `results\data\stage10_0387_20261024_190758_124569.csv`
- stage10_0388_20261024_190758_124569: combined/slip,seed=102; `results\data\stage10_0388_20261024_190758_124569.csv`
- stage10_0389_20261024_190758_124569: combined/slip,seed=103; `results\data\stage10_0389_20261024_190758_124569.csv`
- stage10_0390_20261024_190758_124569: combined/slip,seed=104; `results\data\stage10_0390_20261024_190758_124569.csv`
- stage10_0391_20261024_190758_124569: combined/slip,seed=105; `results\data\stage10_0391_20261024_190758_124569.csv`
- stage10_0392_20261024_190758_124569: rate_5/stationary,seed=None; `results\data\stage10_0392_20261024_190758_124569.csv`
- stage10_0393_20261024_190758_124569: rate_5/straight,seed=None; `results\data\stage10_0393_20261024_190758_124569.csv`
- stage10_0394_20261024_190758_124569: rate_5/arc,seed=None; `results\data\stage10_0394_20261024_190758_124569.csv`
- stage10_0395_20261024_190758_124569: rate_5/spin,seed=None; `results\data\stage10_0395_20261024_190758_124569.csv`
- stage10_0396_20261024_190758_124569: rate_5/square,seed=None; `results\data\stage10_0396_20261024_190758_124569.csv`
- stage10_0397_20261024_190758_124569: rate_5/curved,seed=None; `results\data\stage10_0397_20261024_190758_124569.csv`
- stage10_0398_20261024_190758_124569: rate_5/long,seed=None; `results\data\stage10_0398_20261024_190758_124569.csv`
- stage10_0399_20261024_190758_124569: rate_5/slip,seed=None; `results\data\stage10_0399_20261024_190758_124569.csv`
- stage10_0400_20261024_190758_124569: rate_20/stationary,seed=None; `results\data\stage10_0400_20261024_190758_124569.csv`
- stage10_0401_20261024_190758_124569: rate_20/straight,seed=None; `results\data\stage10_0401_20261024_190758_124569.csv`
- stage10_0402_20261024_190758_124569: rate_20/arc,seed=None; `results\data\stage10_0402_20261024_190758_124569.csv`
- stage10_0403_20261024_190758_124569: rate_20/spin,seed=None; `results\data\stage10_0403_20261024_190758_124569.csv`
- stage10_0404_20261024_190758_124569: rate_20/square,seed=None; `results\data\stage10_0404_20261024_190758_124569.csv`
- stage10_0405_20261024_190758_124569: rate_20/curved,seed=None; `results\data\stage10_0405_20261024_190758_124569.csv`
- stage10_0406_20261024_190758_124569: rate_20/long,seed=None; `results\data\stage10_0406_20261024_190758_124569.csv`
- stage10_0407_20261024_190758_124569: rate_20/slip,seed=None; `results\data\stage10_0407_20261024_190758_124569.csv`
- stage10_0408_20261024_190758_124569: rate_100/stationary,seed=None; `results\data\stage10_0408_20261024_190758_124569.csv`
- stage10_0409_20261024_190758_124569: rate_100/straight,seed=None; `results\data\stage10_0409_20261024_190758_124569.csv`
- stage10_0410_20261024_190758_124569: rate_100/arc,seed=None; `results\data\stage10_0410_20261024_190758_124569.csv`
- stage10_0411_20261024_190758_124569: rate_100/spin,seed=None; `results\data\stage10_0411_20261024_190758_124569.csv`
- stage10_0412_20261024_190758_124569: rate_100/square,seed=None; `results\data\stage10_0412_20261024_190758_124569.csv`
- stage10_0413_20261024_190758_124569: rate_100/curved,seed=None; `results\data\stage10_0413_20261024_190758_124569.csv`
- stage10_0414_20261024_190758_124569: rate_100/long,seed=None; `results\data\stage10_0414_20261024_190758_124569.csv`
- stage10_0415_20261024_190758_124569: rate_100/slip,seed=None; `results\data\stage10_0415_20261024_190758_124569.csv`
- stage10_0416_20261024_190758_124569: dropout/stationary,seed=101; `results\data\stage10_0416_20261024_190758_124569.csv`
- stage10_0417_20261024_190758_124569: dropout/stationary,seed=102; `results\data\stage10_0417_20261024_190758_124569.csv`
- stage10_0418_20261024_190758_124569: dropout/stationary,seed=103; `results\data\stage10_0418_20261024_190758_124569.csv`
- stage10_0419_20261024_190758_124569: dropout/stationary,seed=104; `results\data\stage10_0419_20261024_190758_124569.csv`
- stage10_0420_20261024_190758_124569: dropout/stationary,seed=105; `results\data\stage10_0420_20261024_190758_124569.csv`
- stage10_0421_20261024_190758_124569: dropout/straight,seed=101; `results\data\stage10_0421_20261024_190758_124569.csv`
- stage10_0422_20261024_190758_124569: dropout/straight,seed=102; `results\data\stage10_0422_20261024_190758_124569.csv`
- stage10_0423_20261024_190758_124569: dropout/straight,seed=103; `results\data\stage10_0423_20261024_190758_124569.csv`
- stage10_0424_20261024_190758_124569: dropout/straight,seed=104; `results\data\stage10_0424_20261024_190758_124569.csv`
- stage10_0425_20261024_190758_124569: dropout/straight,seed=105; `results\data\stage10_0425_20261024_190758_124569.csv`
- stage10_0426_20261024_190758_124569: dropout/arc,seed=101; `results\data\stage10_0426_20261024_190758_124569.csv`
- stage10_0427_20261024_190758_124569: dropout/arc,seed=102; `results\data\stage10_0427_20261024_190758_124569.csv`
- stage10_0428_20261024_190758_124569: dropout/arc,seed=103; `results\data\stage10_0428_20261024_190758_124569.csv`
- stage10_0429_20261024_190758_124569: dropout/arc,seed=104; `results\data\stage10_0429_20261024_190758_124569.csv`
- stage10_0430_20261024_190758_124569: dropout/arc,seed=105; `results\data\stage10_0430_20261024_190758_124569.csv`
- stage10_0431_20261024_190758_124569: dropout/spin,seed=101; `results\data\stage10_0431_20261024_190758_124569.csv`
- stage10_0432_20261024_190758_124569: dropout/spin,seed=102; `results\data\stage10_0432_20261024_190758_124569.csv`
- stage10_0433_20261024_190758_124569: dropout/spin,seed=103; `results\data\stage10_0433_20261024_190758_124569.csv`
- stage10_0434_20261024_190758_124569: dropout/spin,seed=104; `results\data\stage10_0434_20261024_190758_124569.csv`
- stage10_0435_20261024_190758_124569: dropout/spin,seed=105; `results\data\stage10_0435_20261024_190758_124569.csv`
- stage10_0436_20261024_190758_124569: dropout/square,seed=101; `results\data\stage10_0436_20261024_190758_124569.csv`
- stage10_0437_20261024_190758_124569: dropout/square,seed=102; `results\data\stage10_0437_20261024_190758_124569.csv`
- stage10_0438_20261024_190758_124569: dropout/square,seed=103; `results\data\stage10_0438_20261024_190758_124569.csv`
- stage10_0439_20261024_190758_124569: dropout/square,seed=104; `results\data\stage10_0439_20261024_190758_124569.csv`
- stage10_0440_20261024_190758_124569: dropout/square,seed=105; `results\data\stage10_0440_20261024_190758_124569.csv`
- stage10_0441_20261024_190758_124569: dropout/curved,seed=101; `results\data\stage10_0441_20261024_190758_124569.csv`
- stage10_0442_20261024_190758_124569: dropout/curved,seed=102; `results\data\stage10_0442_20261024_190758_124569.csv`
- stage10_0443_20261024_190758_124569: dropout/curved,seed=103; `results\data\stage10_0443_20261024_190758_124569.csv`
- stage10_0444_20261024_190758_124569: dropout/curved,seed=104; `results\data\stage10_0444_20261024_190758_124569.csv`
- stage10_0445_20261024_190758_124569: dropout/curved,seed=105; `results\data\stage10_0445_20261024_190758_124569.csv`
- stage10_0446_20261024_190758_124569: dropout/long,seed=101; `results\data\stage10_0446_20261024_190758_124569.csv`
- stage10_0447_20261024_190758_124569: dropout/long,seed=102; `results\data\stage10_0447_20261024_190758_124569.csv`
- stage10_0448_20261024_190758_124569: dropout/long,seed=103; `results\data\stage10_0448_20261024_190758_124569.csv`
- stage10_0449_20261024_190758_124569: dropout/long,seed=104; `results\data\stage10_0449_20261024_190758_124569.csv`
- stage10_0450_20261024_190758_124569: dropout/long,seed=105; `results\data\stage10_0450_20261024_190758_124569.csv`
- stage10_0451_20261024_190758_124569: dropout/slip,seed=101; `results\data\stage10_0451_20261024_190758_124569.csv`
- stage10_0452_20261024_190758_124569: dropout/slip,seed=102; `results\data\stage10_0452_20261024_190758_124569.csv`
- stage10_0453_20261024_190758_124569: dropout/slip,seed=103; `results\data\stage10_0453_20261024_190758_124569.csv`
- stage10_0454_20261024_190758_124569: dropout/slip,seed=104; `results\data\stage10_0454_20261024_190758_124569.csv`
- stage10_0455_20261024_190758_124569: dropout/slip,seed=105; `results\data\stage10_0455_20261024_190758_124569.csv`
- stage10_0456_20261024_190758_124569: temporary_failure/stationary,seed=None; `results\data\stage10_0456_20261024_190758_124569.csv`
- stage10_0457_20261024_190758_124569: temporary_failure/straight,seed=None; `results\data\stage10_0457_20261024_190758_124569.csv`
- stage10_0458_20261024_190758_124569: temporary_failure/arc,seed=None; `results\data\stage10_0458_20261024_190758_124569.csv`
- stage10_0459_20261024_190758_124569: temporary_failure/spin,seed=None; `results\data\stage10_0459_20261024_190758_124569.csv`
- stage10_0460_20261024_190758_124569: temporary_failure/square,seed=None; `results\data\stage10_0460_20261024_190758_124569.csv`
- stage10_0461_20261024_190758_124569: temporary_failure/curved,seed=None; `results\data\stage10_0461_20261024_190758_124569.csv`
- stage10_0462_20261024_190758_124569: temporary_failure/long,seed=None; `results\data\stage10_0462_20261024_190758_124569.csv`
- stage10_0463_20261024_190758_124569: temporary_failure/slip,seed=None; `results\data\stage10_0463_20261024_190758_124569.csv`
- stage10_0464_20261024_190758_124569: full_failure/stationary,seed=None; `results\data\stage10_0464_20261024_190758_124569.csv`
- stage10_0465_20261024_190758_124569: full_failure/straight,seed=None; `results\data\stage10_0465_20261024_190758_124569.csv`
- stage10_0466_20261024_190758_124569: full_failure/arc,seed=None; `results\data\stage10_0466_20261024_190758_124569.csv`
- stage10_0467_20261024_190758_124569: full_failure/spin,seed=None; `results\data\stage10_0467_20261024_190758_124569.csv`
- stage10_0468_20261024_190758_124569: full_failure/square,seed=None; `results\data\stage10_0468_20261024_190758_124569.csv`
- stage10_0469_20261024_190758_124569: full_failure/curved,seed=None; `results\data\stage10_0469_20261024_190758_124569.csv`
- stage10_0470_20261024_190758_124569: full_failure/long,seed=None; `results\data\stage10_0470_20261024_190758_124569.csv`
- stage10_0471_20261024_190758_124569: full_failure/slip,seed=None; `results\data\stage10_0471_20261024_190758_124569.csv`
- stage10_0472_20261024_190758_124569: time_varying_bias/stationary,seed=None; `results\data\stage10_0472_20261024_190758_124569.csv`
- stage10_0473_20261024_190758_124569: time_varying_bias/straight,seed=None; `results\data\stage10_0473_20261024_190758_124569.csv`
- stage10_0474_20261024_190758_124569: time_varying_bias/arc,seed=None; `results\data\stage10_0474_20261024_190758_124569.csv`
- stage10_0475_20261024_190758_124569: time_varying_bias/spin,seed=None; `results\data\stage10_0475_20261024_190758_124569.csv`
- stage10_0476_20261024_190758_124569: time_varying_bias/square,seed=None; `results\data\stage10_0476_20261024_190758_124569.csv`
- stage10_0477_20261024_190758_124569: time_varying_bias/curved,seed=None; `results\data\stage10_0477_20261024_190758_124569.csv`
- stage10_0478_20261024_190758_124569: time_varying_bias/long,seed=None; `results\data\stage10_0478_20261024_190758_124569.csv`
- stage10_0479_20261024_190758_124569: time_varying_bias/slip,seed=None; `results\data\stage10_0479_20261024_190758_124569.csv`
- stage10_0480_20261024_190758_124569: mount_yaw/stationary,seed=None; `results\data\stage10_0480_20261024_190758_124569.csv`
- stage10_0481_20261024_190758_124569: mount_yaw/straight,seed=None; `results\data\stage10_0481_20261024_190758_124569.csv`
- stage10_0482_20261024_190758_124569: mount_yaw/arc,seed=None; `results\data\stage10_0482_20261024_190758_124569.csv`
- stage10_0483_20261024_190758_124569: mount_yaw/spin,seed=None; `results\data\stage10_0483_20261024_190758_124569.csv`
- stage10_0484_20261024_190758_124569: mount_yaw/square,seed=None; `results\data\stage10_0484_20261024_190758_124569.csv`
- stage10_0485_20261024_190758_124569: mount_yaw/curved,seed=None; `results\data\stage10_0485_20261024_190758_124569.csv`
- stage10_0486_20261024_190758_124569: mount_yaw/long,seed=None; `results\data\stage10_0486_20261024_190758_124569.csv`
- stage10_0487_20261024_190758_124569: mount_yaw/slip,seed=None; `results\data\stage10_0487_20261024_190758_124569.csv`
- stage10_0488_20261024_190758_124569: mount_offset/stationary,seed=None; `results\data\stage10_0488_20261024_190758_124569.csv`
- stage10_0489_20261024_190758_124569: mount_offset/straight,seed=None; `results\data\stage10_0489_20261024_190758_124569.csv`
- stage10_0490_20261024_190758_124569: mount_offset/arc,seed=None; `results\data\stage10_0490_20261024_190758_124569.csv`
- stage10_0491_20261024_190758_124569: mount_offset/spin,seed=None; `results\data\stage10_0491_20261024_190758_124569.csv`
- stage10_0492_20261024_190758_124569: mount_offset/square,seed=None; `results\data\stage10_0492_20261024_190758_124569.csv`
- stage10_0493_20261024_190758_124569: mount_offset/curved,seed=None; `results\data\stage10_0493_20261024_190758_124569.csv`
- stage10_0494_20261024_190758_124569: mount_offset/long,seed=None; `results\data\stage10_0494_20261024_190758_124569.csv`
- stage10_0495_20261024_190758_124569: mount_offset/slip,seed=None; `results\data\stage10_0495_20261024_190758_124569.csv`
- stage10_0496_20261024_190758_124569: quantized/stationary,seed=None; `results\data\stage10_0496_20261024_190758_124569.csv`
- stage10_0497_20261024_190758_124569: quantized/straight,seed=None; `results\data\stage10_0497_20261024_190758_124569.csv`
- stage10_0498_20261024_190758_124569: quantized/arc,seed=None; `results\data\stage10_0498_20261024_190758_124569.csv`
- stage10_0499_20261024_190758_124569: quantized/spin,seed=None; `results\data\stage10_0499_20261024_190758_124569.csv`
- stage10_0500_20261024_190758_124569: quantized/square,seed=None; `results\data\stage10_0500_20261024_190758_124569.csv`
- stage10_0501_20261024_190758_124569: quantized/curved,seed=None; `results\data\stage10_0501_20261024_190758_124569.csv`
- stage10_0502_20261024_190758_124569: quantized/long,seed=None; `results\data\stage10_0502_20261024_190758_124569.csv`
- stage10_0503_20261024_190758_124569: quantized/slip,seed=None; `results\data\stage10_0503_20261024_190758_124569.csv`


### Stage10 final synchronized review — 20261024_190758_124569

504runs complete; all acceptance checks PASS. Original encoder/IMU omega diagnostic compared endpoint encoder twist with preceding exposure-mean gyro; at boundaries this includes a timing mismatch. Use `results\data\stage_10_synchronized_encoder_imu_20261024_190758_124569.csv` for the authoritative synchronized comparison, with both averages on[t-dt,t]. Original records preserved. Ideal slip track synchronized RMS=0.220275432rad/s, during-slip RMS=0.517703163rad/s, outside-slip RMS=0.001119032rad/s. `results\figures\stage10_21_synchronized_slip_20261024_190758_124569.png` visualizes the aligned signals. No slip detector/fusion claim.

Noise/RW validation expanded to both accelerometer axes and gyro, with discrete variance scaling; constant-spin offset exposure matches analytical integrated centripetal acceleration. Original signal plots use seed101; runtime scatter aggregates all seeds.21PNGs and6GIFs total. Numerical matrix=45.355618s, visualization=117.924614s, documentation=0.084130s,validation=97.203216s,active main invocations=151.326562s.

Final review `results\data\stage_10_final_scientific_review_20261024_190758_124569.json`; Stage10 accepted within declared limitations. Next Stage11 sensor fusion remains unstarted.


Final visual inspection completed:21PNG plots and sixGIFs ([32, 32, 32, 32, 32, 32]frames) valid and correspond to actual saved data. Finalized UTC=2026-10-24T19:17:54.912993+00:00; elapsed since suite-ID creation=596.788s, including development/resume gaps and the failed graphical-regression attempt. Active invocation counter is incomplete for that failed attempt and must not be called total execution wall time. Final regressions all PASS using Agg.6753 original file contents or documentation prefixes preserved. Stage10 accepted within documented scope; Stage11 fusion unstarted.


## Stage11 verified results — 20261024_192616_404353

# Stage11 multi-sensor fusion scientific report — 20261024_192616_404353

Authoritative46page roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf`,sha256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`;sequentialStage11p11,detailed9.1–9.4pp31–32 covered. Roadmap LiDAR in localization tables is explicitly synthetic known-ID landmark channel; raw rays are separate diagnostics. Additional10.x tests are supplementary and do not replace roadmap.

22configurations on curved23.2s plus six configurations on long112s,each seeds101–105 =>140 matched sensor realizations,1260 original estimator evaluations plus140 exact-count odometry saved-data evaluations=1400 total in ten modes. All modes within a realization consume the identical stored packet history with sensor-subset masking; no arbitrary observation differences. Physical states reuse immutable Stage9 actual ground motion. encoder_counts_exact is the canonical count-accumulated baseline: integrate received increments once at packet endpoints, causally extrapolate between packets; never reconstruct missing delta packets. Original encoder_only is retained as the separate held-rate predictor, which can incur systematic event-lag error. Completed fusion runs were not rerun for this reference.

Equations: p_next=p+v dt+0.5 R(theta)(a_m-b_a)dt²;v_next=v+R(theta)(a_m-b_a)dt;theta_next=theta+omega dt. Gyro z=omega+b_g+n. Encoder z=[cos(theta)vx+sin(theta)vy,omega],plus labeled soft lateral constraint0=-sin(theta)vx+cos(theta)vy+model_noise. Bias states randomwalk; effective velocity/yaw processnoise represents motion-model mismatch. Gaussian measurement updates use Joseph covariance. Landmark initialization includes full joint cross covariance; subsequent range/bearing innovations wrap bearing. Gyro is a measurement, never also a prediction control in EKF. Acceleration is control only. Landmark data never feeds the PF motion front-end.

No adaptive uncertainty or trained detector implemented; optional10.20 is not applicable. Diagnostic discrepancy is not automatic detection; detection latency unavailable. Packet delay experiments explicitly reject stale packets rather than applying them to the wrong historical state.

|Nominal curved mode|Effective pose n|Position RMSE mean±sampleSD m|Heading RMSE rad|Map RMSE m|Runtime s|
|---|---:|---:|---:|---:|---:|
|encoder_only|1|0.036806|0.027105|N/A|0.004511|
|imu_only|5|0.231097±0.121975|0.007599|N/A|0.012133|
|encoder_imu|5|0.041911±0.017559|0.011477|N/A|0.109182|
|encoder_landmarks|5|0.070363±0.025063|0.017342|0.09717469995686492|0.063104|
|full_fusion|5|0.032470±0.012104|0.010105|0.03582965091977325|0.112815|
|landmarks_only|5|0.228736±0.167610|0.049660|0.2840606917527435|0.047060|
|imu_landmarks|5|0.051367±0.010574|0.012075|0.03848875149626762|0.098480|
|PF_encoder_landmarks|5|0.103715±0.049729|0.017669|0.12733164321439905|0.476033|
|PF_full_fusion|5|0.037081±0.033298|0.007073|0.06990921539796545|0.526235|
|encoder_counts_exact|1|0.000856|0.003358|N/A|0.003146|

|Condition,curved|Encoder RMSE m|Encoder+IMU m|Encoder+landmark m|Full EKF m|PF encoder+landmark m|PF full m|
|---|---:|---:|---:|---:|---:|---:|
|accel_bias|0.000856|0.041928|0.070363|0.032527|0.103715|0.027300|
|combined|7.817502|8.004303|1.312451|0.513944|6.137238|7.240825|
|encoder_calibration|4.300826|4.262468|0.197650|0.087345|0.411764|3.351757|
|encoder_delay|3.580337|0.214659|0.228736|0.051367|0.283865|0.052964|
|encoder_dropout|2.010444|0.041650|0.144118|0.034606|0.151282|0.030830|
|encoder_failure|1.846817|0.053211|0.064846|0.036232|1.471731|0.032515|
|gyro_bias_negative|0.000856|0.054470|0.070363|0.032350|0.103715|0.068779|
|gyro_bias_positive|0.000856|0.032571|0.070363|0.032623|0.103715|0.066272|
|imu_delay|0.000856|0.084012|0.070363|0.070363|0.103715|0.151821|
|imu_dropout|0.000856|0.028268|0.070363|0.036996|0.103715|0.060555|
|imu_failure|0.000856|0.164462|0.070363|0.042240|0.103715|0.063569|
|intermittent_slip|5.070834|5.270464|0.954925|0.162713|2.605082|3.009706|
|landmark_dropout|0.000856|0.041911|0.102654|0.043189|0.155367|0.033233|
|landmark_failure|0.000856|0.041911|0.062524|0.038476|0.140335|0.025540|
|landmark_noisy|0.000856|0.041911|0.080805|0.038307|0.143894|0.027945|
|left_slip|6.673878|6.782127|0.361442|0.184767|5.048963|6.572534|
|nominal|0.000856|0.041911|0.070363|0.032470|0.103715|0.037081|
|rates_high|0.000159|0.014531|0.039697|0.027752|0.058275|0.021071|
|rates_low|0.002659|0.044615|0.149428|0.094106|0.334949|0.131931|
|right_slip|6.009486|5.983153|0.710322|0.469706|4.860483|5.656767|
|severe_slip|4.859790|5.771352|2.671881|1.548575|5.045639|5.082724|
|symmetric_slip|1.155116|1.316360|1.200658|0.343932|1.090851|1.161656|

Long-duration112s:
- nominal: encoder_counts_exact positionRMSE=0.003260m; imu_only positionRMSE=2.900306m; encoder_imu positionRMSE=0.029411m; encoder_landmarks positionRMSE=0.034365m; full_fusion positionRMSE=0.023387m; PF_full_fusion positionRMSE=0.020087m
- gyro_bias_positive: encoder_counts_exact positionRMSE=0.003260m; imu_only positionRMSE=3.994279m; encoder_imu positionRMSE=0.025448m; encoder_landmarks positionRMSE=0.034365m; full_fusion positionRMSE=0.023452m; PF_full_fusion positionRMSE=0.026936m
- accel_bias: encoder_counts_exact positionRMSE=0.003260m; imu_only positionRMSE=12.859825m; encoder_imu positionRMSE=0.029451m; encoder_landmarks positionRMSE=0.034365m; full_fusion positionRMSE=0.023390m; PF_full_fusion positionRMSE=0.021455m
- intermittent_slip: encoder_counts_exact positionRMSE=3.564716m; imu_only positionRMSE=1.653450m; encoder_imu positionRMSE=3.686574m; encoder_landmarks positionRMSE=0.408036m; full_fusion positionRMSE=0.149461m; PF_full_fusion positionRMSE=3.560588m
- severe_slip: encoder_counts_exact positionRMSE=1.863709m; imu_only positionRMSE=2.055679m; encoder_imu positionRMSE=1.869222m; encoder_landmarks positionRMSE=2.095515m; full_fusion positionRMSE=1.721348m; PF_full_fusion positionRMSE=2.263425m
- combined: encoder_counts_exact positionRMSE=1.939701m; imu_only positionRMSE=25.132326m; encoder_imu positionRMSE=2.053589m; encoder_landmarks positionRMSE=0.521792m; full_fusion positionRMSE=0.190484m; PF_full_fusion positionRMSE=2.053976m

Failure recovery: position<0.5m for ten consecutive50Hz outputs after restoration10s; latency reports beginning of qualifying run. None=censored/not recovered, never zero substituted.
- imu_failure/encoder_landmarks: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.6533171142730742.
- imu_failure/full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.30916126431589286.
- imu_failure/PF_full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=None;NIS/dimension=0.08077110822954858.
- encoder_failure/encoder_landmarks: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.6933866877460992.
- encoder_failure/full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.2808783194529722.
- encoder_failure/PF_full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=None;NIS/dimension=0.07686519506849891.
- landmark_failure/encoder_landmarks: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.6007256870446573.
- landmark_failure/full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=1;NIS/dimension=0.23336815114252993.
- landmark_failure/PF_full_fusion: latency mean=-2.7755575615628914e-16,uncensored count=5/5;final95%pose coverage=None;NIS/dimension=0.07457727107958925.

Covariance,degeneracy and divergence diagnostics:
- nominal/full_fusion: divergence fraction=0;mean pre-resample ESS=None;resamplings=None;NIS/dim=0.2746329213553614;final pose95%coverage=1.
- nominal/PF_encoder_landmarks: divergence fraction=0;mean pre-resample ESS=40.0204254816158;resamplings=50;NIS/dim=0.15515157023453638;final pose95%coverage=None.
- nominal/PF_full_fusion: divergence fraction=0;mean pre-resample ESS=38.829463169752934;resamplings=13.8;NIS/dim=0.07457727107958925;final pose95%coverage=None.
- left_slip/full_fusion: divergence fraction=0;mean pre-resample ESS=None;resamplings=None;NIS/dim=2.603702294863934;final pose95%coverage=0.
- left_slip/PF_encoder_landmarks: divergence fraction=1;mean pre-resample ESS=45.15278129449748;resamplings=114.8;NIS/dim=0.15796091243980215;final pose95%coverage=None.
- left_slip/PF_full_fusion: divergence fraction=1;mean pre-resample ESS=45.257113952443255;resamplings=111;NIS/dim=0.13283204234627477;final pose95%coverage=None.
- severe_slip/full_fusion: divergence fraction=1;mean pre-resample ESS=None;resamplings=None;NIS/dim=10.163577045271012;final pose95%coverage=0.
- severe_slip/PF_encoder_landmarks: divergence fraction=1;mean pre-resample ESS=44.813652868386015;resamplings=109.2;NIS/dim=0.3352986112570022;final pose95%coverage=None.
- severe_slip/PF_full_fusion: divergence fraction=1;mean pre-resample ESS=44.9756808280383;resamplings=105.2;NIS/dim=1.0513934314768647;final pose95%coverage=None.
- combined/full_fusion: divergence fraction=0.8;mean pre-resample ESS=None;resamplings=None;NIS/dim=1.9846808600664092;final pose95%coverage=0.
- combined/PF_encoder_landmarks: divergence fraction=1;mean pre-resample ESS=46.762800039882144;resamplings=76.8;NIS/dim=0.18493471527186292;final pose95%coverage=None.
- combined/PF_full_fusion: divergence fraction=1;mean pre-resample ESS=46.66579309373987;resamplings=74.6;NIS/dim=0.1556028338163136;final pose95%coverage=None.

Scientific interpretation: comparisons are descriptive and may favor different architectures under different degradation. IMU can constrain yaw but symmetric translational slip is weakly observable without landmark/velocity information. Landmark corrections can reduce drift but are limited by visibility, initialization, bias and linearization. PF proposal support may still fail under systematic bias; all failures are retained. Recovery means a measured error threshold, not a reset. Fixed effective covariance and ignored temporal correlations may produce overconfidence. Promising candidate: rate-aware bias/process uncertainty and physically motivated encoder/IMU consistency for robust fusion; no final thesis selected. Advisor questions: calibrate effective covariances on separate data? evaluate asynchronous delayed updates? expand geometry and landmarks? compare adaptive policies only with explicit training/test separation?

Limitations:
- Track A is real ray-casting with two17-beam180deg sensors at±0.25m,range60m,in shared boundary[-12,-12,24,24]. Track B uses four synthetic known-ID robot-center landmarks,range10m,FOV270deg. No raw beam feature extraction or raw-LiDAR SLAM.
- EKF state[x,y,theta,vx_world,vy_world,omega,bg,bax,bay,landmarks]. IMU centered and mounting yaw0; horizontal level plane. Accel is a body-frame control; gyro measures omega+bg; encoder observes forward velocity and omega plus explicit soft zero-lateral-velocity kinematic constraint. No lateral-slip model.
- Default encoder velocity STD0.03m/s,omegaSTD0.05rad/s,and lateral kinematic STD0.05m/s are declared effective model floors, not pulse-only hardware uncertainty. IMU white noise STD0.01rad/s,0.05m/s2. Landmark STD0.05m/0.03rad (noisy case0.2m). No parameter fitting or GT-based model selection.
- IMU and count observations are finite exposure averages used as endpoint velocity/rate measurements; instantaneous state approximation is imperfect at Stage9 idealized wheel-speed jumps. Causal held acceleration errors and temporal correlations are not fully represented, so covariance/NIS diagnostics are descriptive, not established statistical consistency.
- Event acquisition and delivery timestamps are separate. Only packets whose acquisition time equals current state time are accepted. All stale packets are explicitly rejected, including delayed encoder/IMU experiments. No smoothing, retroactive update, future-data access or silent timestamp correction.
- FastSLAM core landmark update/resampling unchanged. PF_encoder_landmarks uses an encoder-only motion front-end; PF_full_fusion uses a separate encoder+IMU front-end with NO landmark feedback. Each motion datum conditions the front-end once, never reappears as a PF observation. Posterior velocity covariance generates local Gaussian increments plus declared floors. Increment temporal correlations and front-end/map correlations are omitted; approximate cascaded architecture, not exact joint inertial FastSLAM.
- Modes without landmarks perform dead reckoning; known initial pose and velocity are shared. Missing acceleration is held causally; absent gyro/encoder updates leave dynamic prediction and covariance growth. No GT reset on restoration.
- encoder_counts_exact is the canonical received-pulse odometry reference with causal extrapolation between packet endpoints. Legacy encoder_only is a separately retained held-rate predictor. Encoder packets carry increments over their acquisition exposure; missing delta packets are lost, not recovered from a later cumulative counter. This is a declared transport assumption, not a claim about all hardware encoders.
- Disagreement is recorded only at common accepted encoder/gyro endpoints; exposures have different widths. It is a consistency diagnostic, not a trained/tested slip detector. Detection latency is unavailable because no detector exists. Symmetric steady slip need not produce gyro discrepancy.
- Fixed uncertainty only; optional adaptive fusion10.20 is not implemented. No slip threshold tuning, adaptive sensor selection, automatic slip recovery or statistical significance claim.
- Five sensor/particle seeds101–105 per stochastic comparison. Encoder-only pose metrics have effective n1 when encoder dropout is0; five repeated timing observations are real timing trials. Other modes have genuine sensor/particle stochasticity. Initial known association, four landmarks and limited trajectories restrict external validity.
- PF map error uses the protected core best-weight-particle map, not a calibrated global Gaussian map. EKF has joint map cross covariances. Normalized NIS mixes sensor dimensions descriptively and is not a formal single chi-square test; final position ellipse coverage is descriptive over five matched seeds.
- Roadmap Stage11 detailed9.1–9.4 is covered by landmark-only,encoder+landmark,IMU+landmark,full modes. Supplementary fault tests here do not declare the next roadmap Stage12 combined-failure research completed.

Measured execution phases at report creation:
```json
{
  "truth_cache": 3.8953350000083447,
  "numerical_matrix": 612.2848185999901,
  "numerical_quantization_correction": 9.189797900035046,
  "exact_count_reference_postprocessing": 26.83565899997484,
  "visualization": 41.9156009000144
}
```
Performance/profile:
```json
{
  "profile": "         5093017 function calls (5089901 primitive calls) in 8.066 seconds\n\n   Ordered by: cumulative time\n   List reduced from 214 to 12 due to restriction <12>\n\n   ncalls  tottime  percall  cumtime  percall filename:lineno(function)\n        1    0.275    0.275    8.338    8.338 C:\\Projects\\2d-slam-research\\experiments\\stage_11_engine.py:26(evaluate)\n     2320    1.757    0.001    3.216    0.001 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:75(predict_local)\n     7312    0.629    0.000    1.386    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:34(update)\n     8120    0.779    0.000    1.065    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:18(predict)\n     4640    0.029    0.000    0.921    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:42(gyro)\n      232    0.343    0.001    0.865    0.004 C:\\Projects\\2d-slam-research\\algorithms\\fastslam.py:43(update)\n   367556    0.449    0.000    0.716    0.000 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\random.py:555(gauss)\n    16897    0.273    0.000    0.536    0.000 C:\\Projects\\2d-slam-research\\.venv\\Lib\\site-packages\\numpy\\linalg\\_linalg.py:374(solve)\n        1    0.029    0.029    0.422    0.422 C:\\Projects\\2d-slam-research\\simulator\\fusion_observations.py:56(packets)\n     1528    0.039    0.000    0.355    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:52(landmark)\n    12079    0.135    0.000    0.345    0.000 {built-in method builtins.sum}\n   143840    0.318    0.000    0.318    0.000 {built-in method numpy.array}\n\n\n",
  "single_probe_s": 6.523076599987689,
  "workers": 2,
  "thread_limit": 1,
  "optimizations": [
    "Cached immutable physical trajectories/exposures",
    "All nine estimators share one sensor realization",
    "Buffer per-mode CSVs and gzip histories",
    "Parallel independent seed bundles with two processes",
    "Plots and GIFs after numeric phase",
    "Resume completed metadata without reruns"
  ],
  "two_cold_parallel_probe_s": 1.9816216999897733,
  "scope": "One sequential probe versus two parallel probes INCLUDING spawn. No full-suite speedup claim. Identical seeds give identical numerical metrics."
}
```

Artifacts:
- `results\data\stage_11_master_20261024_192616_404353.json`
- `results\data\stage_11_fusion_configuration_manifest_20261024_192616_404353.json`
- `results\data\stage_11_master_20261024_192616_404353.csv`
- `results\data\stage_11_multiseed_statistics_20261024_192616_404353.csv`
- `results\figures\stage11_01_20261024_192616_404353.png`
- `results\figures\stage11_02_20261024_192616_404353.png`
- `results\figures\stage11_03_20261024_192616_404353.png`
- `results\figures\stage11_04_20261024_192616_404353.png`
- `results\figures\stage11_05_20261024_192616_404353.png`
- `results\figures\stage11_06_20261024_192616_404353.png`
- `results\figures\stage11_07_20261024_192616_404353.png`
- `results\figures\stage11_08_20261024_192616_404353.png`
- `results\figures\stage11_09_20261024_192616_404353.png`
- `results\figures\stage11_10_20261024_192616_404353.png`
- `results\figures\stage11_11_20261024_192616_404353.png`
- `results\figures\stage11_12_20261024_192616_404353.png`
- `results\figures\stage11_13_20261024_192616_404353.png`
- `results\figures\stage11_14_20261024_192616_404353.png`
- `results\figures\stage11_15_20261024_192616_404353.png`
- `results\figures\stage11_16_20261024_192616_404353.png`
- `results\figures\stage11_17_20261024_192616_404353.png`
- `results\figures\stage11_18_20261024_192616_404353.png`
- `results\figures\stage11_19_20261024_192616_404353.png`
- `results\figures\stage11_20_20261024_192616_404353.png`
- `results\figures\stage11_robot_nominal_encoder_counts_exact_20261024_192616_404353.gif`
- `results\figures\stage11_robot_nominal_encoder_imu_20261024_192616_404353.gif`
- `results\figures\stage11_robot_nominal_encoder_landmarks_20261024_192616_404353.gif`
- `results\figures\stage11_robot_nominal_full_fusion_20261024_192616_404353.gif`
- `results\figures\stage11_robot_intermittent_slip_full_fusion_20261024_192616_404353.gif`
- `results\figures\stage11_robot_imu_failure_full_fusion_20261024_192616_404353.gif`

Sensor run IDs (each nine explicitly named estimator evaluations):
- stage11_0000_20261024_192616_404353: nominal/curved,seed101; `results\data\stage11_0000_20261024_192616_404353_sensors.json.gz`
- stage11_0001_20261024_192616_404353: nominal/curved,seed102; `results\data\stage11_0001_20261024_192616_404353_sensors.json.gz`
- stage11_0002_20261024_192616_404353: nominal/curved,seed103; `results\data\stage11_0002_20261024_192616_404353_sensors.json.gz`
- stage11_0003_20261024_192616_404353: nominal/curved,seed104; `results\data\stage11_0003_20261024_192616_404353_sensors.json.gz`
- stage11_0004_20261024_192616_404353: nominal/curved,seed105; `results\data\stage11_0004_20261024_192616_404353_sensors.json.gz`
- stage11_0005_20261024_192616_404353: nominal/long,seed101; `results\data\stage11_0005_20261024_192616_404353_sensors.json.gz`
- stage11_0006_20261024_192616_404353: nominal/long,seed102; `results\data\stage11_0006_20261024_192616_404353_sensors.json.gz`
- stage11_0007_20261024_192616_404353: nominal/long,seed103; `results\data\stage11_0007_20261024_192616_404353_sensors.json.gz`
- stage11_0008_20261024_192616_404353: nominal/long,seed104; `results\data\stage11_0008_20261024_192616_404353_sensors.json.gz`
- stage11_0009_20261024_192616_404353: nominal/long,seed105; `results\data\stage11_0009_20261024_192616_404353_sensors.json.gz`
- stage11_0010_20261024_192616_404353: rates_low/curved,seed101; `results\data\stage11_0010_20261024_192616_404353_sensors.json.gz`
- stage11_0011_20261024_192616_404353: rates_low/curved,seed102; `results\data\stage11_0011_20261024_192616_404353_sensors.json.gz`
- stage11_0012_20261024_192616_404353: rates_low/curved,seed103; `results\data\stage11_0012_20261024_192616_404353_sensors.json.gz`
- stage11_0013_20261024_192616_404353: rates_low/curved,seed104; `results\data\stage11_0013_20261024_192616_404353_sensors.json.gz`
- stage11_0014_20261024_192616_404353: rates_low/curved,seed105; `results\data\stage11_0014_20261024_192616_404353_sensors.json.gz`
- stage11_0015_20261024_192616_404353_integerpulse: rates_high/curved,seed101; `results\data\stage11_0015_20261024_192616_404353_integerpulse_sensors.json.gz`
- stage11_0016_20261024_192616_404353_integerpulse: rates_high/curved,seed102; `results\data\stage11_0016_20261024_192616_404353_integerpulse_sensors.json.gz`
- stage11_0017_20261024_192616_404353_integerpulse: rates_high/curved,seed103; `results\data\stage11_0017_20261024_192616_404353_integerpulse_sensors.json.gz`
- stage11_0018_20261024_192616_404353_integerpulse: rates_high/curved,seed104; `results\data\stage11_0018_20261024_192616_404353_integerpulse_sensors.json.gz`
- stage11_0019_20261024_192616_404353_integerpulse: rates_high/curved,seed105; `results\data\stage11_0019_20261024_192616_404353_integerpulse_sensors.json.gz`
- stage11_0020_20261024_192616_404353: imu_delay/curved,seed101; `results\data\stage11_0020_20261024_192616_404353_sensors.json.gz`
- stage11_0021_20261024_192616_404353: imu_delay/curved,seed102; `results\data\stage11_0021_20261024_192616_404353_sensors.json.gz`
- stage11_0022_20261024_192616_404353: imu_delay/curved,seed103; `results\data\stage11_0022_20261024_192616_404353_sensors.json.gz`
- stage11_0023_20261024_192616_404353: imu_delay/curved,seed104; `results\data\stage11_0023_20261024_192616_404353_sensors.json.gz`
- stage11_0024_20261024_192616_404353: imu_delay/curved,seed105; `results\data\stage11_0024_20261024_192616_404353_sensors.json.gz`
- stage11_0025_20261024_192616_404353: encoder_delay/curved,seed101; `results\data\stage11_0025_20261024_192616_404353_sensors.json.gz`
- stage11_0026_20261024_192616_404353: encoder_delay/curved,seed102; `results\data\stage11_0026_20261024_192616_404353_sensors.json.gz`
- stage11_0027_20261024_192616_404353: encoder_delay/curved,seed103; `results\data\stage11_0027_20261024_192616_404353_sensors.json.gz`
- stage11_0028_20261024_192616_404353: encoder_delay/curved,seed104; `results\data\stage11_0028_20261024_192616_404353_sensors.json.gz`
- stage11_0029_20261024_192616_404353: encoder_delay/curved,seed105; `results\data\stage11_0029_20261024_192616_404353_sensors.json.gz`
- stage11_0030_20261024_192616_404353: gyro_bias_positive/curved,seed101; `results\data\stage11_0030_20261024_192616_404353_sensors.json.gz`
- stage11_0031_20261024_192616_404353: gyro_bias_positive/curved,seed102; `results\data\stage11_0031_20261024_192616_404353_sensors.json.gz`
- stage11_0032_20261024_192616_404353: gyro_bias_positive/curved,seed103; `results\data\stage11_0032_20261024_192616_404353_sensors.json.gz`
- stage11_0033_20261024_192616_404353: gyro_bias_positive/curved,seed104; `results\data\stage11_0033_20261024_192616_404353_sensors.json.gz`
- stage11_0034_20261024_192616_404353: gyro_bias_positive/curved,seed105; `results\data\stage11_0034_20261024_192616_404353_sensors.json.gz`
- stage11_0035_20261024_192616_404353: gyro_bias_positive/long,seed101; `results\data\stage11_0035_20261024_192616_404353_sensors.json.gz`
- stage11_0036_20261024_192616_404353: gyro_bias_positive/long,seed102; `results\data\stage11_0036_20261024_192616_404353_sensors.json.gz`
- stage11_0037_20261024_192616_404353: gyro_bias_positive/long,seed103; `results\data\stage11_0037_20261024_192616_404353_sensors.json.gz`
- stage11_0038_20261024_192616_404353: gyro_bias_positive/long,seed104; `results\data\stage11_0038_20261024_192616_404353_sensors.json.gz`
- stage11_0039_20261024_192616_404353: gyro_bias_positive/long,seed105; `results\data\stage11_0039_20261024_192616_404353_sensors.json.gz`
- stage11_0040_20261024_192616_404353: gyro_bias_negative/curved,seed101; `results\data\stage11_0040_20261024_192616_404353_sensors.json.gz`
- stage11_0041_20261024_192616_404353: gyro_bias_negative/curved,seed102; `results\data\stage11_0041_20261024_192616_404353_sensors.json.gz`
- stage11_0042_20261024_192616_404353: gyro_bias_negative/curved,seed103; `results\data\stage11_0042_20261024_192616_404353_sensors.json.gz`
- stage11_0043_20261024_192616_404353: gyro_bias_negative/curved,seed104; `results\data\stage11_0043_20261024_192616_404353_sensors.json.gz`
- stage11_0044_20261024_192616_404353: gyro_bias_negative/curved,seed105; `results\data\stage11_0044_20261024_192616_404353_sensors.json.gz`
- stage11_0045_20261024_192616_404353: accel_bias/curved,seed101; `results\data\stage11_0045_20261024_192616_404353_sensors.json.gz`
- stage11_0046_20261024_192616_404353: accel_bias/curved,seed102; `results\data\stage11_0046_20261024_192616_404353_sensors.json.gz`
- stage11_0047_20261024_192616_404353: accel_bias/curved,seed103; `results\data\stage11_0047_20261024_192616_404353_sensors.json.gz`
- stage11_0048_20261024_192616_404353: accel_bias/curved,seed104; `results\data\stage11_0048_20261024_192616_404353_sensors.json.gz`
- stage11_0049_20261024_192616_404353: accel_bias/curved,seed105; `results\data\stage11_0049_20261024_192616_404353_sensors.json.gz`
- stage11_0050_20261024_192616_404353: accel_bias/long,seed101; `results\data\stage11_0050_20261024_192616_404353_sensors.json.gz`
- stage11_0051_20261024_192616_404353: accel_bias/long,seed102; `results\data\stage11_0051_20261024_192616_404353_sensors.json.gz`
- stage11_0052_20261024_192616_404353: accel_bias/long,seed103; `results\data\stage11_0052_20261024_192616_404353_sensors.json.gz`
- stage11_0053_20261024_192616_404353: accel_bias/long,seed104; `results\data\stage11_0053_20261024_192616_404353_sensors.json.gz`
- stage11_0054_20261024_192616_404353: accel_bias/long,seed105; `results\data\stage11_0054_20261024_192616_404353_sensors.json.gz`
- stage11_0055_20261024_192616_404353: encoder_calibration/curved,seed101; `results\data\stage11_0055_20261024_192616_404353_sensors.json.gz`
- stage11_0056_20261024_192616_404353: encoder_calibration/curved,seed102; `results\data\stage11_0056_20261024_192616_404353_sensors.json.gz`
- stage11_0057_20261024_192616_404353: encoder_calibration/curved,seed103; `results\data\stage11_0057_20261024_192616_404353_sensors.json.gz`
- stage11_0058_20261024_192616_404353: encoder_calibration/curved,seed104; `results\data\stage11_0058_20261024_192616_404353_sensors.json.gz`
- stage11_0059_20261024_192616_404353: encoder_calibration/curved,seed105; `results\data\stage11_0059_20261024_192616_404353_sensors.json.gz`
- stage11_0060_20261024_192616_404353: symmetric_slip/curved,seed101; `results\data\stage11_0060_20261024_192616_404353_sensors.json.gz`
- stage11_0061_20261024_192616_404353: symmetric_slip/curved,seed102; `results\data\stage11_0061_20261024_192616_404353_sensors.json.gz`
- stage11_0062_20261024_192616_404353: symmetric_slip/curved,seed103; `results\data\stage11_0062_20261024_192616_404353_sensors.json.gz`
- stage11_0063_20261024_192616_404353: symmetric_slip/curved,seed104; `results\data\stage11_0063_20261024_192616_404353_sensors.json.gz`
- stage11_0064_20261024_192616_404353: symmetric_slip/curved,seed105; `results\data\stage11_0064_20261024_192616_404353_sensors.json.gz`
- stage11_0065_20261024_192616_404353: left_slip/curved,seed101; `results\data\stage11_0065_20261024_192616_404353_sensors.json.gz`
- stage11_0066_20261024_192616_404353: left_slip/curved,seed102; `results\data\stage11_0066_20261024_192616_404353_sensors.json.gz`
- stage11_0067_20261024_192616_404353: left_slip/curved,seed103; `results\data\stage11_0067_20261024_192616_404353_sensors.json.gz`
- stage11_0068_20261024_192616_404353: left_slip/curved,seed104; `results\data\stage11_0068_20261024_192616_404353_sensors.json.gz`
- stage11_0069_20261024_192616_404353: left_slip/curved,seed105; `results\data\stage11_0069_20261024_192616_404353_sensors.json.gz`
- stage11_0070_20261024_192616_404353: right_slip/curved,seed101; `results\data\stage11_0070_20261024_192616_404353_sensors.json.gz`
- stage11_0071_20261024_192616_404353: right_slip/curved,seed102; `results\data\stage11_0071_20261024_192616_404353_sensors.json.gz`
- stage11_0072_20261024_192616_404353: right_slip/curved,seed103; `results\data\stage11_0072_20261024_192616_404353_sensors.json.gz`
- stage11_0073_20261024_192616_404353: right_slip/curved,seed104; `results\data\stage11_0073_20261024_192616_404353_sensors.json.gz`
- stage11_0074_20261024_192616_404353: right_slip/curved,seed105; `results\data\stage11_0074_20261024_192616_404353_sensors.json.gz`
- stage11_0075_20261024_192616_404353: intermittent_slip/curved,seed101; `results\data\stage11_0075_20261024_192616_404353_sensors.json.gz`
- stage11_0076_20261024_192616_404353: intermittent_slip/curved,seed102; `results\data\stage11_0076_20261024_192616_404353_sensors.json.gz`
- stage11_0077_20261024_192616_404353: intermittent_slip/curved,seed103; `results\data\stage11_0077_20261024_192616_404353_sensors.json.gz`
- stage11_0078_20261024_192616_404353: intermittent_slip/curved,seed104; `results\data\stage11_0078_20261024_192616_404353_sensors.json.gz`
- stage11_0079_20261024_192616_404353: intermittent_slip/curved,seed105; `results\data\stage11_0079_20261024_192616_404353_sensors.json.gz`
- stage11_0080_20261024_192616_404353: intermittent_slip/long,seed101; `results\data\stage11_0080_20261024_192616_404353_sensors.json.gz`
- stage11_0081_20261024_192616_404353: intermittent_slip/long,seed102; `results\data\stage11_0081_20261024_192616_404353_sensors.json.gz`
- stage11_0082_20261024_192616_404353: intermittent_slip/long,seed103; `results\data\stage11_0082_20261024_192616_404353_sensors.json.gz`
- stage11_0083_20261024_192616_404353: intermittent_slip/long,seed104; `results\data\stage11_0083_20261024_192616_404353_sensors.json.gz`
- stage11_0084_20261024_192616_404353: intermittent_slip/long,seed105; `results\data\stage11_0084_20261024_192616_404353_sensors.json.gz`
- stage11_0085_20261024_192616_404353: severe_slip/curved,seed101; `results\data\stage11_0085_20261024_192616_404353_sensors.json.gz`
- stage11_0086_20261024_192616_404353: severe_slip/curved,seed102; `results\data\stage11_0086_20261024_192616_404353_sensors.json.gz`
- stage11_0087_20261024_192616_404353: severe_slip/curved,seed103; `results\data\stage11_0087_20261024_192616_404353_sensors.json.gz`
- stage11_0088_20261024_192616_404353: severe_slip/curved,seed104; `results\data\stage11_0088_20261024_192616_404353_sensors.json.gz`
- stage11_0089_20261024_192616_404353: severe_slip/curved,seed105; `results\data\stage11_0089_20261024_192616_404353_sensors.json.gz`
- stage11_0090_20261024_192616_404353: severe_slip/long,seed101; `results\data\stage11_0090_20261024_192616_404353_sensors.json.gz`
- stage11_0091_20261024_192616_404353: severe_slip/long,seed102; `results\data\stage11_0091_20261024_192616_404353_sensors.json.gz`
- stage11_0092_20261024_192616_404353: severe_slip/long,seed103; `results\data\stage11_0092_20261024_192616_404353_sensors.json.gz`
- stage11_0093_20261024_192616_404353: severe_slip/long,seed104; `results\data\stage11_0093_20261024_192616_404353_sensors.json.gz`
- stage11_0094_20261024_192616_404353: severe_slip/long,seed105; `results\data\stage11_0094_20261024_192616_404353_sensors.json.gz`
- stage11_0095_20261024_192616_404353: imu_dropout/curved,seed101; `results\data\stage11_0095_20261024_192616_404353_sensors.json.gz`
- stage11_0096_20261024_192616_404353: imu_dropout/curved,seed102; `results\data\stage11_0096_20261024_192616_404353_sensors.json.gz`
- stage11_0097_20261024_192616_404353: imu_dropout/curved,seed103; `results\data\stage11_0097_20261024_192616_404353_sensors.json.gz`
- stage11_0098_20261024_192616_404353: imu_dropout/curved,seed104; `results\data\stage11_0098_20261024_192616_404353_sensors.json.gz`
- stage11_0099_20261024_192616_404353: imu_dropout/curved,seed105; `results\data\stage11_0099_20261024_192616_404353_sensors.json.gz`
- stage11_0100_20261024_192616_404353: encoder_dropout/curved,seed101; `results\data\stage11_0100_20261024_192616_404353_sensors.json.gz`
- stage11_0101_20261024_192616_404353: encoder_dropout/curved,seed102; `results\data\stage11_0101_20261024_192616_404353_sensors.json.gz`
- stage11_0102_20261024_192616_404353: encoder_dropout/curved,seed103; `results\data\stage11_0102_20261024_192616_404353_sensors.json.gz`
- stage11_0103_20261024_192616_404353: encoder_dropout/curved,seed104; `results\data\stage11_0103_20261024_192616_404353_sensors.json.gz`
- stage11_0104_20261024_192616_404353: encoder_dropout/curved,seed105; `results\data\stage11_0104_20261024_192616_404353_sensors.json.gz`
- stage11_0105_20261024_192616_404353: landmark_dropout/curved,seed101; `results\data\stage11_0105_20261024_192616_404353_sensors.json.gz`
- stage11_0106_20261024_192616_404353: landmark_dropout/curved,seed102; `results\data\stage11_0106_20261024_192616_404353_sensors.json.gz`
- stage11_0107_20261024_192616_404353: landmark_dropout/curved,seed103; `results\data\stage11_0107_20261024_192616_404353_sensors.json.gz`
- stage11_0108_20261024_192616_404353: landmark_dropout/curved,seed104; `results\data\stage11_0108_20261024_192616_404353_sensors.json.gz`
- stage11_0109_20261024_192616_404353: landmark_dropout/curved,seed105; `results\data\stage11_0109_20261024_192616_404353_sensors.json.gz`
- stage11_0110_20261024_192616_404353: imu_failure/curved,seed101; `results\data\stage11_0110_20261024_192616_404353_sensors.json.gz`
- stage11_0111_20261024_192616_404353: imu_failure/curved,seed102; `results\data\stage11_0111_20261024_192616_404353_sensors.json.gz`
- stage11_0112_20261024_192616_404353: imu_failure/curved,seed103; `results\data\stage11_0112_20261024_192616_404353_sensors.json.gz`
- stage11_0113_20261024_192616_404353: imu_failure/curved,seed104; `results\data\stage11_0113_20261024_192616_404353_sensors.json.gz`
- stage11_0114_20261024_192616_404353: imu_failure/curved,seed105; `results\data\stage11_0114_20261024_192616_404353_sensors.json.gz`
- stage11_0115_20261024_192616_404353: encoder_failure/curved,seed101; `results\data\stage11_0115_20261024_192616_404353_sensors.json.gz`
- stage11_0116_20261024_192616_404353: encoder_failure/curved,seed102; `results\data\stage11_0116_20261024_192616_404353_sensors.json.gz`
- stage11_0117_20261024_192616_404353: encoder_failure/curved,seed103; `results\data\stage11_0117_20261024_192616_404353_sensors.json.gz`
- stage11_0118_20261024_192616_404353: encoder_failure/curved,seed104; `results\data\stage11_0118_20261024_192616_404353_sensors.json.gz`
- stage11_0119_20261024_192616_404353: encoder_failure/curved,seed105; `results\data\stage11_0119_20261024_192616_404353_sensors.json.gz`
- stage11_0120_20261024_192616_404353: landmark_failure/curved,seed101; `results\data\stage11_0120_20261024_192616_404353_sensors.json.gz`
- stage11_0121_20261024_192616_404353: landmark_failure/curved,seed102; `results\data\stage11_0121_20261024_192616_404353_sensors.json.gz`
- stage11_0122_20261024_192616_404353: landmark_failure/curved,seed103; `results\data\stage11_0122_20261024_192616_404353_sensors.json.gz`
- stage11_0123_20261024_192616_404353: landmark_failure/curved,seed104; `results\data\stage11_0123_20261024_192616_404353_sensors.json.gz`
- stage11_0124_20261024_192616_404353: landmark_failure/curved,seed105; `results\data\stage11_0124_20261024_192616_404353_sensors.json.gz`
- stage11_0125_20261024_192616_404353: combined/curved,seed101; `results\data\stage11_0125_20261024_192616_404353_sensors.json.gz`
- stage11_0126_20261024_192616_404353: combined/curved,seed102; `results\data\stage11_0126_20261024_192616_404353_sensors.json.gz`
- stage11_0127_20261024_192616_404353: combined/curved,seed103; `results\data\stage11_0127_20261024_192616_404353_sensors.json.gz`
- stage11_0128_20261024_192616_404353: combined/curved,seed104; `results\data\stage11_0128_20261024_192616_404353_sensors.json.gz`
- stage11_0129_20261024_192616_404353: combined/curved,seed105; `results\data\stage11_0129_20261024_192616_404353_sensors.json.gz`
- stage11_0130_20261024_192616_404353: combined/long,seed101; `results\data\stage11_0130_20261024_192616_404353_sensors.json.gz`
- stage11_0131_20261024_192616_404353: combined/long,seed102; `results\data\stage11_0131_20261024_192616_404353_sensors.json.gz`
- stage11_0132_20261024_192616_404353: combined/long,seed103; `results\data\stage11_0132_20261024_192616_404353_sensors.json.gz`
- stage11_0133_20261024_192616_404353: combined/long,seed104; `results\data\stage11_0133_20261024_192616_404353_sensors.json.gz`
- stage11_0134_20261024_192616_404353: combined/long,seed105; `results\data\stage11_0134_20261024_192616_404353_sensors.json.gz`
- stage11_0135_20261024_192616_404353: landmark_noisy/curved,seed101; `results\data\stage11_0135_20261024_192616_404353_sensors.json.gz`
- stage11_0136_20261024_192616_404353: landmark_noisy/curved,seed102; `results\data\stage11_0136_20261024_192616_404353_sensors.json.gz`
- stage11_0137_20261024_192616_404353: landmark_noisy/curved,seed103; `results\data\stage11_0137_20261024_192616_404353_sensors.json.gz`
- stage11_0138_20261024_192616_404353: landmark_noisy/curved,seed104; `results\data\stage11_0138_20261024_192616_404353_sensors.json.gz`
- stage11_0139_20261024_192616_404353: landmark_noisy/curved,seed105; `results\data\stage11_0139_20261024_192616_404353_sensors.json.gz`


### Stage11 final scientific review — 20261024_192616_404353

Accepted:140 matched sensor realizations,1260 original estimator evaluations+140 exact-count references=1400. Five25Hz trials were replaced after correcting fractional-count interpolation to cumulative integer quantization of actual shaft phase; superseded artifacts retained. Final audit proves other5/10Hz inputs equivalent. Canonical count odometry checked at53320 packet endpoints against independent Stage9 saved odometry,maximum residual9.680e-13m.

Clean curved RMSE:exact counts0.000855506m,fullEKF0.032469618m,PFfull0.037081156m; no automatic gain from added noisy sensors. Severe slip:IMU+landmarks0.040699618m,fullEKF1.548575106m,PFfull5.082723874m. Fixed trust in degraded encoder harms full fusion. PF severe meanESS44.97568/50 despite5.08272m RMSE:ESS alone is insufficient. FullEKF final95%position coverage5/5 nominal but0/5 severe andcombined; overconfidence remains. PF NIS covers its motion front-end only and is not directly comparable with joint-EKF NIS. Recovery latencies~-2.8e-16s represent numerical zero; already inside threshold at restoration is retained accuracy, not guaranteed future recovery.

Final active phases: `{"truth_cache": 3.8953350000083447, "numerical_matrix": 612.2848185999901, "numerical_quantization_correction": 9.189797900035046, "exact_count_reference_postprocessing": 26.83565899997484, "visualization": 41.9156009000144, "documentation": 0.003437899984419346, "validation_attempt": 44.36581750004552}`. Elapsed since suite-ID creation989.881s includes implementation/reporting gaps. Source/audit/final report hashes and limitations are in `results\data\stage_11_final_scientific_review_20261024_192616_404353.json`. Four append-only records preserved. Stage11 accepted within declared approximate landmark-fusion scope; next sequentialStage12 combined-fault experiments remains uncompleted.


Final ESS interpretation: the original mean_ess metric averages all50Hz output steps, including uniform-weight plateaus after resampling. It must not be interpreted as update-only degeneracy. The saved-data supplement `results\data\stage_11_landmark_update_ESS_20261024_192616_404353.csv` reports ESS immediately before resampling at accepted landmark-packet events. Five-seed means on curved route: nominal/PF_encoder_landmarks=27.678328/50; nominal/PF_full_fusion=35.766134/50; severe_slip/PF_encoder_landmarks=5.445348/50; severe_slip/PF_full_fusion=10.455076/50; combined/PF_encoder_landmarks=3.956360/50; combined/PF_full_fusion=5.708518/50. Severe/bias cases do exhibit update-time weight degeneracy; high time-averaged ESS alone remains insufficient evidence of accurate localization. No numerical experiment rerun.

All20 scientific PNGs and the six GIF contact sheets visually inspected; actual trajectories, estimated landmarks, sensor status and diagnostic raw rays are visible. Every GIF contains30 decoded frames and actual ground-truth movement is verified by the acceptance audit.


## Stage12 verified results — 20261024_200250_700636

# Stage12 combined-failure scientific report — 20261024_200250_700636

Authoritative46page roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf`,SHA256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`;Stage12pp12–13,controlledsensorcasesA–H pp32–33. Normal/noisy landmark/encoder drift/IMU drift/single dropout/two faults and normal→degradation→failure→restoration executed. Additional user11.1–11.16 combinations,training,gating,oracle and recovery definitions explicitly supplementary.

26 scenarios(21curved23.2s,5long112s)×seeds101–105=130 matched sensor realizations;5 strategies=650 estimator evaluations. Training seeds201–205 on clean curved/long histories give10 calibration runs excluded from scientific evaluation counts. Actual wheel-ground slip changes GT; measurement faults never change GT. All strategies consume the identical corrupted packet history; oracle alone sees offline labels.

Strategies: canonical integer-count odometry with causal extrapolation; unchanged fixed joint EKF; unchanged approximate FastSLAM-compatible motion-front-end+conditional map; hard NIS-gated EKF; explicitly OFFLINE true-corruption exclusion EKF. Gating can re-admit any measurement as soon as its current NIS passes; no hysteresis,adaptive covariance or hidden GT selection. First landmark initialization and acceleration controls are not gated.

Threshold calibration: `results\data\stage_12_threshold_training_20261024_200250_700636.json`;selected thresholds `{"gyro": 11.976558492182738, "encoder+nonholonomic": 16.2662361962, "landmark": 13.815510558}`. Rule=max(empirical clean training99.5%NIS quantile,Gaussian99.9%chi-square floor). No evaluation labels/GT tune thresholds.

|Scenario|Encoder count RMSE m|Fixed EKF m|PF m|Gated EKF m|Offline oracle m|
|---|---:|---:|---:|---:|---:|
|clean|0.000856|0.032470|0.024034|0.033146|0.032470|
|slip_gyro_bias|6.906841|0.350741|4.312621|0.170984|0.041663|
|slip_accel_bias|6.906841|0.243670|4.546032|0.040927|0.046716|
|slip_landmark_dropout|6.906841|0.267506|4.665504|0.047515|0.046511|
|slip_landmark_outliers|6.906841|0.313297|4.660689|0.043380|0.041972|
|gyro_landmark_dropout|0.000856|0.221040|0.229679|0.221356|0.047121|
|gyro_landmark_outliers|0.000856|0.318874|0.346522|0.252003|0.044787|
|encoder_imu_dropout|1.499667|0.041745|0.037845|0.043333|0.043417|
|encoder_landmark_dropout|2.447037|0.039057|0.038518|0.039057|0.039057|
|imu_landmark_dropout|0.000856|0.040582|0.037868|0.042445|0.041106|
|encoder_imu_failure|1.846817|0.048632|0.280666|0.050360|0.047936|
|triple_failure|1.846817|0.395478|3.641990|5.262945|0.195464|
|cascading|4.699719|0.231654|0.506708|0.340690|0.048480|
|temporary_multi_recovery|1.845776|0.407613|3.965772|6.382252|0.222030|
|severe_combined|2.417272|0.768187|3.140515|2.942048|0.062849|
|long_combined|1.682008|1.182453|1.856330|3.754695|0.240886|
|landmark_noise|0.000856|0.049990|0.030137|0.054253|0.043341|
|encoder_drift|0.137525|0.032537|0.017558|0.033287|0.038865|
|imu_drift|0.000856|0.044446|0.038798|0.044860|0.048223|
|landmark_dropout|0.000856|0.032301|0.030839|0.032395|0.032301|
|encoder_dropout|2.211840|0.034323|0.026057|0.034921|0.034323|
|imu_dropout|0.000856|0.040001|0.036843|0.048811|0.041299|
|clean_long|0.003260|0.023387|0.019638|0.024078|0.023387|
|triple_failure_long|1.906057|0.276249|1.746699|1.599028|0.267483|
|cascading_long|1.973950|0.078168|0.231188|0.214166|0.025899|
|temporary_multi_recovery_long|1.905436|0.276347|1.579672|1.346205|0.255768|

Individual-seed catastrophic runs remain in the master. Multi-seed CSV contains metric-specific effective n,mean,sample SD,median,Student-t4 mean95%CI when n5;deterministic encoder pose results retain n1. Timing observations remain n5.

Recovery: position<0.5m AND |wrapped heading error|<0.2rad for50consecutive50Hz outputs(1s),after final fault end. Count categories are ordered already-within,recovered-later,not-recovered,not-evaluable;latency means only evaluable successes and reports its own n.
- encoder_imu_failure/fixed_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- encoder_imu_failure/PF_fusion: [4, 0, 1, 0];latency=0.0s,n=4;divergence fraction=0.
- encoder_imu_failure/gated_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- encoder_imu_failure/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- triple_failure/fixed_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=1.
- triple_failure/PF_fusion: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- triple_failure/gated_EKF: [0, 1, 4, 0];latency=7.420000000000002s,n=1;divergence fraction=1.
- triple_failure/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- cascading/fixed_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- cascading/PF_fusion: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=0.
- cascading/gated_EKF: [4, 0, 1, 0];latency=0.0s,n=4;divergence fraction=0.2.
- cascading/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- temporary_multi_recovery/fixed_EKF: [4, 1, 0, 0];latency=0.019999999999999928s,n=5;divergence fraction=1.
- temporary_multi_recovery/PF_fusion: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- temporary_multi_recovery/gated_EKF: [0, 1, 4, 0];latency=0.5999999999999996s,n=1;divergence fraction=1.
- temporary_multi_recovery/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.2.
- severe_combined/fixed_EKF: [1, 2, 2, 0];latency=0.5999999999999996s,n=3;divergence fraction=1.
- severe_combined/PF_fusion: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- severe_combined/gated_EKF: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- severe_combined/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.
- long_combined/fixed_EKF: [1, 3, 1, 0];latency=7.905000000000001s,n=4;divergence fraction=1.
- long_combined/PF_fusion: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- long_combined/gated_EKF: [0, 0, 5, 0];latency=Nones,n=0;divergence fraction=1.
- long_combined/oracle_EKF: [5, 0, 0, 0];latency=0.0s,n=5;divergence fraction=0.6.

Detection separate from localization (available innovations only;not automatic causal fault-type identification):
- clean: FPR=0.002033898305084746,FNR=None,mean detected-window latency=Nones;fixed position=0.032470m,gated=0.033146m.
- slip_gyro_bias: FPR=0.0028021015761821367,FNR=0.82875,mean detected-window latency=0.0733333333333334s;fixed position=0.350741m,gated=0.170984m.
- slip_landmark_outliers: FPR=0.00289535891750633,FNR=0.0,mean detected-window latency=0.12000000000000008s;fixed position=0.313297m,gated=0.043380m.
- gyro_landmark_outliers: FPR=0.0034398254841910628,FNR=0.9216084804294107,mean detected-window latency=0.06800000000000002s;fixed position=0.318874m,gated=0.252003m.
- severe_combined: FPR=0.20852221087528908,FNR=0.9138717144107712,mean detected-window latency=0.24000000000000005s;fixed position=0.768187m,gated=2.942048m.
- long_combined: FPR=0.318029863440252,FNR=0.9174861679216134,mean detected-window latency=0.1866666666666668s;fixed position=1.182453m,gated=3.754695m.

Covariance/degeneracy diagnostics are descriptive, not a formal calibration proof:
- clean/fixed_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.27463292135536155,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- clean/gated_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.2632040270686504,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- clean/oracle_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.27463292135536155,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- clean/PF_fusion:final95%position ellipse coverage=None,accepted NIS/dimension=0.07457727107958924,update-time ESS=35.78441424664518,packet degeneracy fraction=0.11724137931034483,resamples=13.6.
- triple_failure/fixed_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.36074787943868264,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- triple_failure/gated_EKF:final95%position ellipse coverage=0.2,accepted NIS/dimension=0.17466389615675465,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- triple_failure/oracle_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.265656807358006,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- triple_failure/PF_fusion:final95%position ellipse coverage=None,accepted NIS/dimension=0.15738329579881885,update-time ESS=12.98992840451474,packet degeneracy fraction=0.7494505494505495,resamples=68.2.
- severe_combined/fixed_EKF:final95%position ellipse coverage=0,accepted NIS/dimension=49.522102987074305,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- severe_combined/gated_EKF:final95%position ellipse coverage=0,accepted NIS/dimension=0.2154818116094449,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- severe_combined/oracle_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.3326555769614771,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- severe_combined/PF_fusion:final95%position ellipse coverage=None,accepted NIS/dimension=0.4721484761757322,update-time ESS=12.549680367451073,packet degeneracy fraction=0.8144157157301748,resamples=71.4.
- long_combined/fixed_EKF:final95%position ellipse coverage=0,accepted NIS/dimension=57.50471609155053,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- long_combined/gated_EKF:final95%position ellipse coverage=0,accepted NIS/dimension=0.13778087289360297,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- long_combined/oracle_EKF:final95%position ellipse coverage=1,accepted NIS/dimension=0.43373189866752393,update-time ESS=None,packet degeneracy fraction=None,resamples=None.
- long_combined/PF_fusion:final95%position ellipse coverage=None,accepted NIS/dimension=1.0448009930004354,update-time ESS=5.22998303856894,packet degeneracy fraction=0.9427124584445792,resamples=325.8.

Observability: each per-run JSON stores receipt-freshness intervals for no landmark reference,only inertial live,encoder+IMU stale,all sources stale. Propagation continues with process covariance; no GT reset. All-sensor outages cannot guarantee localization. Map-relative observations are not GPS.

Candidate research questions: innovation gating false alarms after state drift; safe re-admission under coupled failures; bias/traction observability when sensors agree incorrectly; particle proposal support versus joint-map correction. Oracle outcomes only bound an informed exclusion experiment,not deployable performance. Advisor questions: calibrate temporal covariance and compare adaptive R separately? use held-out maps/trajectories? evaluate recovery hysteresis without truth leakage? No final thesis topic selected.

Limitations:
- Track A uses actual two-unit17beam raw ray-casting scans in common boundary[-12,-12,24,24],maxrange60m. Track B uses synthetic known-ID robot-center landmarks,range10m,FOV270deg. No raw feature extraction, unknown association or raw-LiDAR SLAM.
- Physics uses the protected PhysicalEncoder with actual shaft rotation and timed longitudinal traction loss; integer pulses derive from cumulative shaft phase before fault injection. Pulse noise/bias/RW/outliers corrupt measured integer increments only and never alter actual motion. Encoder delta packets lost during dropout are not retransmitted as cumulative counters.
- Protected Stage10 planar IMU is level,center-mounted. Horizontal gravity projection0; world finite-exposure acceleration is expressed in midpoint sensor axes. Idealized wheel-speed jumps and endpoint-state approximations remain; no3D,force/lateral-slip,temperature or analog failure-transient model.
- Fixed EKF state[x,y,theta,vx,vy,omega,bg,bax,bay,landmarks] and covariance assumptions unchanged from Stage11. Gyro is measurement,acceleration control,encoder forward/yaw measurement plus labeled soft nonholonomic constraint. Bias/process model mismatch and temporally held control correlations can cause overconfidence.
- PF is the unchanged corrected FastSLAM landmark core with a separate encoder+IMU motion front-end and no landmark feedback into that front-end. Local motion increments approximate posterior velocity uncertainty as temporally independent. PF NIS is motion-front-end only, not comparable as the same statistic to joint-EKF landmark-inclusive NIS.
- Robust strategy is hard innovation gating with automatic per-measurement re-admission, not adaptive covariance or trained causal fault-type classification. Thresholds use only clean training seeds201–205 and observable NIS; evaluation seeds101–105 never tune thresholds. Acceleration controls and first initialization of an unknown landmark have no innovation gate.
- FPR/FNR are conditional on available gyro,encoder and existing-landmark innovations. Missing/invalid packets,new-landmark initialization and acceleration-only faults have no NIS detection decision. Latency is sensor-unreliability onset within a fault window; overlapping faults are not causally attributed to individual types. Undetected and unevaluable windows are explicit nulls.
- Encoder offline corruption labels include injected sub-count perturbations before final integer rounding and traction-induced model mismatch. A latent injected fault can be quantized out of a particular packet; fault labels therefore do not guarantee an observable numerical discrepancy. Oracle exclusion is based on this simulated unreliability label, not guaranteed realized measurement error.
- Offline oracle may exclude truly corrupted measurements and model-invalid encoder observations under slip. It alone receives corruption labels; deployment strategies get whitelisted values,covariances,timestamps and availability. Informed exclusion can remove necessary information and is not a guaranteed mathematical upper bound.
- No estimator receives a GT reset after restoration. Position<0.5m AND wrapped heading error<0.2rad must hold for50consecutive50Hz outputs(1s). Already within threshold,recovered later,not recovered andnot evaluable are distinct. Clean reference has no restoration and isnot evaluable for recovery.
- Liveness is receipt freshness:age≤one expected sensor period; first missed packet may retain one output step of grace. No-landmark intervals mean no recent relative-map reference, not loss of GPS(all experiments have no GPS). Raw base active flags describe pre-injection configuration; post-fault availability is derived from actual ray status/returns.
- Fault windows apply at acquisition timestamps to output measurements; physical slip affects overlapping finite encoder exposures. Failure/dropout status is visible through missing measurements; numeric corruption labels remain offline. Independent streams except the explicitly shared dropout/power groups. Raw dropout is packet-level; raw noise/outliers are per ray.
- Five paired seeds support descriptive mean,SD,median and Student-t4 mean CIs, not universal significance. Deterministic encoder pose metrics have effective n1; repeated timings and unrelated stochastic availability retain their real samples. Individual-seed divergences and failures remain visible.
- Gating can reject healthy data after state drift, miss mutually consistent faults, and lock out useful recovery information. Restored sensors do not guarantee estimator recovery. Research questions are candidates, not a selected thesis.

Recorded phase timings at report creation:
```json
{
  "physical_cache": 0.37503300001844764,
  "training": 4.757640499970876,
  "numerical_matrix": 198.7129527000361,
  "visualization": 45.50072770001134
}
```
Profiler/optimization:
```json
{
  "single_probe_s": 1.1190424999804236,
  "profile": "         4440448 function calls (4230914 primitive calls) in 2.245 seconds\n\n   Ordered by: cumulative time\n   List reduced from 265 to 12 due to restriction <12>\n\n   ncalls  tottime  percall  cumtime  percall filename:lineno(function)\n        1    0.097    0.097    2.308    2.308 C:\\Projects\\2d-slam-research\\experiments\\stage_12_engine.py:20(run)\n     1160    0.279    0.000    0.561    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:75(predict_local)\n        1    0.019    0.019    0.493    0.493 C:\\Projects\\2d-slam-research\\experiments\\stage_12_inputs.py:39(build)\n     6698    0.179    0.000    0.435    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:34(update)\n     4640    0.012    0.000    0.353    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:42(gyro)\n187957/2669    0.143    0.000    0.277    0.000 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:119(deepcopy)\n6531/1741    0.030    0.000    0.273    0.000 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:218(_deepcopy_dict)\n20764/4292    0.024    0.000    0.232    0.000 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:192(_deepcopy_list)\n     4640    0.161    0.000    0.217    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:18(predict)\n    16303    0.088    0.000    0.199    0.000 C:\\Projects\\2d-slam-research\\.venv\\Lib\\site-packages\\numpy\\linalg\\_linalg.py:374(solve)\n        1    0.012    0.012    0.175    0.175 C:\\Projects\\2d-slam-research\\simulator\\fusion_observations.py:57(packets)\n   193556    0.114    0.000    0.174    0.000 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\random.py:555(gauss)\n\n\n",
  "workers": 2,
  "BLAS_threads_per_process": 1,
  "optimizations": [
    "Deduplicated matched physical histories",
    "Single cached fault realization shared by all5strategies",
    "Independent process workers with hashed deterministic channels",
    "Buffered per-strategy CSV and gzip sensor/frame/gate outputs",
    "Visualization after numerical phase",
    "Completed artifacts validated and not rerun"
  ],
  "two_cold_parallel_probes_s": 1.4057788999634795,
  "benchmark_scope": "One sequential probe vs two parallel jobs including spawn, not a full-suite speedup estimate."
}
```

Artifacts:
- `results\data\stage_12_master_20261024_200250_700636.json`
- `results\data\stage_12_failure_timeline_manifest_20261024_200250_700636.json`
- `results\data\stage_12_master_20261024_200250_700636.csv`
- `results\data\stage_12_multiseed_statistics_20261024_200250_700636.csv`
- `results\figures\stage12_01_20261024_200250_700636.png`
- `results\figures\stage12_02_20261024_200250_700636.png`
- `results\figures\stage12_03_20261024_200250_700636.png`
- `results\figures\stage12_04_20261024_200250_700636.png`
- `results\figures\stage12_05_20261024_200250_700636.png`
- `results\figures\stage12_06_20261024_200250_700636.png`
- `results\figures\stage12_07_20261024_200250_700636.png`
- `results\figures\stage12_08_20261024_200250_700636.png`
- `results\figures\stage12_09_20261024_200250_700636.png`
- `results\figures\stage12_10_20261024_200250_700636.png`
- `results\figures\stage12_11_20261024_200250_700636.png`
- `results\figures\stage12_12_20261024_200250_700636.png`
- `results\figures\stage12_13_20261024_200250_700636.png`
- `results\figures\stage12_14_20261024_200250_700636.png`
- `results\figures\stage12_15_20261024_200250_700636.png`
- `results\figures\stage12_16_20261024_200250_700636.png`
- `results\figures\stage12_17_20261024_200250_700636.png`
- `results\figures\stage12_18_20261024_200250_700636.png`
- `results\figures\stage12_19_20261024_200250_700636.png`
- `results\figures\stage12_20_20261024_200250_700636.png`
- `results\figures\stage12_21_20261024_200250_700636.png`
- `results\figures\stage12_22_20261024_200250_700636.png`
- `results\figures\stage12_robot_clean_20261024_200250_700636.gif`
- `results\figures\stage12_robot_slip_gyro_bias_20261024_200250_700636.gif`
- `results\figures\stage12_robot_slip_landmark_dropout_20261024_200250_700636.gif`
- `results\figures\stage12_robot_encoder_imu_failure_20261024_200250_700636.gif`
- `results\figures\stage12_robot_triple_failure_20261024_200250_700636.gif`
- `results\figures\stage12_robot_cascading_20261024_200250_700636.gif`

Accepted sensor runs(each5strategy CSVs):
- stage12_0000_20261024_200250_700636: clean,seed101;`results\data\stage12_0000_20261024_200250_700636_sensors.json.gz`
- stage12_0001_20261024_200250_700636: clean,seed102;`results\data\stage12_0001_20261024_200250_700636_sensors.json.gz`
- stage12_0002_20261024_200250_700636: clean,seed103;`results\data\stage12_0002_20261024_200250_700636_sensors.json.gz`
- stage12_0003_20261024_200250_700636: clean,seed104;`results\data\stage12_0003_20261024_200250_700636_sensors.json.gz`
- stage12_0004_20261024_200250_700636: clean,seed105;`results\data\stage12_0004_20261024_200250_700636_sensors.json.gz`
- stage12_0005_20261024_200250_700636: slip_gyro_bias,seed101;`results\data\stage12_0005_20261024_200250_700636_sensors.json.gz`
- stage12_0006_20261024_200250_700636: slip_gyro_bias,seed102;`results\data\stage12_0006_20261024_200250_700636_sensors.json.gz`
- stage12_0007_20261024_200250_700636: slip_gyro_bias,seed103;`results\data\stage12_0007_20261024_200250_700636_sensors.json.gz`
- stage12_0008_20261024_200250_700636: slip_gyro_bias,seed104;`results\data\stage12_0008_20261024_200250_700636_sensors.json.gz`
- stage12_0009_20261024_200250_700636: slip_gyro_bias,seed105;`results\data\stage12_0009_20261024_200250_700636_sensors.json.gz`
- stage12_0010_20261024_200250_700636: slip_accel_bias,seed101;`results\data\stage12_0010_20261024_200250_700636_sensors.json.gz`
- stage12_0011_20261024_200250_700636: slip_accel_bias,seed102;`results\data\stage12_0011_20261024_200250_700636_sensors.json.gz`
- stage12_0012_20261024_200250_700636: slip_accel_bias,seed103;`results\data\stage12_0012_20261024_200250_700636_sensors.json.gz`
- stage12_0013_20261024_200250_700636: slip_accel_bias,seed104;`results\data\stage12_0013_20261024_200250_700636_sensors.json.gz`
- stage12_0014_20261024_200250_700636: slip_accel_bias,seed105;`results\data\stage12_0014_20261024_200250_700636_sensors.json.gz`
- stage12_0015_20261024_200250_700636: slip_landmark_dropout,seed101;`results\data\stage12_0015_20261024_200250_700636_sensors.json.gz`
- stage12_0016_20261024_200250_700636: slip_landmark_dropout,seed102;`results\data\stage12_0016_20261024_200250_700636_sensors.json.gz`
- stage12_0017_20261024_200250_700636: slip_landmark_dropout,seed103;`results\data\stage12_0017_20261024_200250_700636_sensors.json.gz`
- stage12_0018_20261024_200250_700636: slip_landmark_dropout,seed104;`results\data\stage12_0018_20261024_200250_700636_sensors.json.gz`
- stage12_0019_20261024_200250_700636: slip_landmark_dropout,seed105;`results\data\stage12_0019_20261024_200250_700636_sensors.json.gz`
- stage12_0020_20261024_200250_700636: slip_landmark_outliers,seed101;`results\data\stage12_0020_20261024_200250_700636_sensors.json.gz`
- stage12_0021_20261024_200250_700636: slip_landmark_outliers,seed102;`results\data\stage12_0021_20261024_200250_700636_sensors.json.gz`
- stage12_0022_20261024_200250_700636: slip_landmark_outliers,seed103;`results\data\stage12_0022_20261024_200250_700636_sensors.json.gz`
- stage12_0023_20261024_200250_700636: slip_landmark_outliers,seed104;`results\data\stage12_0023_20261024_200250_700636_sensors.json.gz`
- stage12_0024_20261024_200250_700636: slip_landmark_outliers,seed105;`results\data\stage12_0024_20261024_200250_700636_sensors.json.gz`
- stage12_0025_20261024_200250_700636: gyro_landmark_dropout,seed101;`results\data\stage12_0025_20261024_200250_700636_sensors.json.gz`
- stage12_0026_20261024_200250_700636: gyro_landmark_dropout,seed102;`results\data\stage12_0026_20261024_200250_700636_sensors.json.gz`
- stage12_0027_20261024_200250_700636: gyro_landmark_dropout,seed103;`results\data\stage12_0027_20261024_200250_700636_sensors.json.gz`
- stage12_0028_20261024_200250_700636: gyro_landmark_dropout,seed104;`results\data\stage12_0028_20261024_200250_700636_sensors.json.gz`
- stage12_0029_20261024_200250_700636: gyro_landmark_dropout,seed105;`results\data\stage12_0029_20261024_200250_700636_sensors.json.gz`
- stage12_0030_20261024_200250_700636: gyro_landmark_outliers,seed101;`results\data\stage12_0030_20261024_200250_700636_sensors.json.gz`
- stage12_0031_20261024_200250_700636: gyro_landmark_outliers,seed102;`results\data\stage12_0031_20261024_200250_700636_sensors.json.gz`
- stage12_0032_20261024_200250_700636: gyro_landmark_outliers,seed103;`results\data\stage12_0032_20261024_200250_700636_sensors.json.gz`
- stage12_0033_20261024_200250_700636: gyro_landmark_outliers,seed104;`results\data\stage12_0033_20261024_200250_700636_sensors.json.gz`
- stage12_0034_20261024_200250_700636: gyro_landmark_outliers,seed105;`results\data\stage12_0034_20261024_200250_700636_sensors.json.gz`
- stage12_0035_20261024_200250_700636: encoder_imu_dropout,seed101;`results\data\stage12_0035_20261024_200250_700636_sensors.json.gz`
- stage12_0036_20261024_200250_700636: encoder_imu_dropout,seed102;`results\data\stage12_0036_20261024_200250_700636_sensors.json.gz`
- stage12_0037_20261024_200250_700636: encoder_imu_dropout,seed103;`results\data\stage12_0037_20261024_200250_700636_sensors.json.gz`
- stage12_0038_20261024_200250_700636: encoder_imu_dropout,seed104;`results\data\stage12_0038_20261024_200250_700636_sensors.json.gz`
- stage12_0039_20261024_200250_700636: encoder_imu_dropout,seed105;`results\data\stage12_0039_20261024_200250_700636_sensors.json.gz`
- stage12_0040_20261024_200250_700636: encoder_landmark_dropout,seed101;`results\data\stage12_0040_20261024_200250_700636_sensors.json.gz`
- stage12_0041_20261024_200250_700636: encoder_landmark_dropout,seed102;`results\data\stage12_0041_20261024_200250_700636_sensors.json.gz`
- stage12_0042_20261024_200250_700636: encoder_landmark_dropout,seed103;`results\data\stage12_0042_20261024_200250_700636_sensors.json.gz`
- stage12_0043_20261024_200250_700636: encoder_landmark_dropout,seed104;`results\data\stage12_0043_20261024_200250_700636_sensors.json.gz`
- stage12_0044_20261024_200250_700636: encoder_landmark_dropout,seed105;`results\data\stage12_0044_20261024_200250_700636_sensors.json.gz`
- stage12_0045_20261024_200250_700636: imu_landmark_dropout,seed101;`results\data\stage12_0045_20261024_200250_700636_sensors.json.gz`
- stage12_0046_20261024_200250_700636: imu_landmark_dropout,seed102;`results\data\stage12_0046_20261024_200250_700636_sensors.json.gz`
- stage12_0047_20261024_200250_700636: imu_landmark_dropout,seed103;`results\data\stage12_0047_20261024_200250_700636_sensors.json.gz`
- stage12_0048_20261024_200250_700636: imu_landmark_dropout,seed104;`results\data\stage12_0048_20261024_200250_700636_sensors.json.gz`
- stage12_0049_20261024_200250_700636: imu_landmark_dropout,seed105;`results\data\stage12_0049_20261024_200250_700636_sensors.json.gz`
- stage12_0050_20261024_200250_700636: encoder_imu_failure,seed101;`results\data\stage12_0050_20261024_200250_700636_sensors.json.gz`
- stage12_0051_20261024_200250_700636: encoder_imu_failure,seed102;`results\data\stage12_0051_20261024_200250_700636_sensors.json.gz`
- stage12_0052_20261024_200250_700636: encoder_imu_failure,seed103;`results\data\stage12_0052_20261024_200250_700636_sensors.json.gz`
- stage12_0053_20261024_200250_700636: encoder_imu_failure,seed104;`results\data\stage12_0053_20261024_200250_700636_sensors.json.gz`
- stage12_0054_20261024_200250_700636: encoder_imu_failure,seed105;`results\data\stage12_0054_20261024_200250_700636_sensors.json.gz`
- stage12_0055_20261024_200250_700636: triple_failure,seed101;`results\data\stage12_0055_20261024_200250_700636_sensors.json.gz`
- stage12_0056_20261024_200250_700636: triple_failure,seed102;`results\data\stage12_0056_20261024_200250_700636_sensors.json.gz`
- stage12_0057_20261024_200250_700636: triple_failure,seed103;`results\data\stage12_0057_20261024_200250_700636_sensors.json.gz`
- stage12_0058_20261024_200250_700636: triple_failure,seed104;`results\data\stage12_0058_20261024_200250_700636_sensors.json.gz`
- stage12_0059_20261024_200250_700636: triple_failure,seed105;`results\data\stage12_0059_20261024_200250_700636_sensors.json.gz`
- stage12_0060_20261024_200250_700636: cascading,seed101;`results\data\stage12_0060_20261024_200250_700636_sensors.json.gz`
- stage12_0061_20261024_200250_700636: cascading,seed102;`results\data\stage12_0061_20261024_200250_700636_sensors.json.gz`
- stage12_0062_20261024_200250_700636: cascading,seed103;`results\data\stage12_0062_20261024_200250_700636_sensors.json.gz`
- stage12_0063_20261024_200250_700636: cascading,seed104;`results\data\stage12_0063_20261024_200250_700636_sensors.json.gz`
- stage12_0064_20261024_200250_700636: cascading,seed105;`results\data\stage12_0064_20261024_200250_700636_sensors.json.gz`
- stage12_0065_20261024_200250_700636: temporary_multi_recovery,seed101;`results\data\stage12_0065_20261024_200250_700636_sensors.json.gz`
- stage12_0066_20261024_200250_700636: temporary_multi_recovery,seed102;`results\data\stage12_0066_20261024_200250_700636_sensors.json.gz`
- stage12_0067_20261024_200250_700636: temporary_multi_recovery,seed103;`results\data\stage12_0067_20261024_200250_700636_sensors.json.gz`
- stage12_0068_20261024_200250_700636: temporary_multi_recovery,seed104;`results\data\stage12_0068_20261024_200250_700636_sensors.json.gz`
- stage12_0069_20261024_200250_700636: temporary_multi_recovery,seed105;`results\data\stage12_0069_20261024_200250_700636_sensors.json.gz`
- stage12_0070_20261024_200250_700636: severe_combined,seed101;`results\data\stage12_0070_20261024_200250_700636_sensors.json.gz`
- stage12_0071_20261024_200250_700636: severe_combined,seed102;`results\data\stage12_0071_20261024_200250_700636_sensors.json.gz`
- stage12_0072_20261024_200250_700636: severe_combined,seed103;`results\data\stage12_0072_20261024_200250_700636_sensors.json.gz`
- stage12_0073_20261024_200250_700636: severe_combined,seed104;`results\data\stage12_0073_20261024_200250_700636_sensors.json.gz`
- stage12_0074_20261024_200250_700636: severe_combined,seed105;`results\data\stage12_0074_20261024_200250_700636_sensors.json.gz`
- stage12_0075_20261024_200250_700636: long_combined,seed101;`results\data\stage12_0075_20261024_200250_700636_sensors.json.gz`
- stage12_0076_20261024_200250_700636: long_combined,seed102;`results\data\stage12_0076_20261024_200250_700636_sensors.json.gz`
- stage12_0077_20261024_200250_700636: long_combined,seed103;`results\data\stage12_0077_20261024_200250_700636_sensors.json.gz`
- stage12_0078_20261024_200250_700636: long_combined,seed104;`results\data\stage12_0078_20261024_200250_700636_sensors.json.gz`
- stage12_0079_20261024_200250_700636: long_combined,seed105;`results\data\stage12_0079_20261024_200250_700636_sensors.json.gz`
- stage12_0080_20261024_200250_700636: landmark_noise,seed101;`results\data\stage12_0080_20261024_200250_700636_sensors.json.gz`
- stage12_0081_20261024_200250_700636: landmark_noise,seed102;`results\data\stage12_0081_20261024_200250_700636_sensors.json.gz`
- stage12_0082_20261024_200250_700636: landmark_noise,seed103;`results\data\stage12_0082_20261024_200250_700636_sensors.json.gz`
- stage12_0083_20261024_200250_700636: landmark_noise,seed104;`results\data\stage12_0083_20261024_200250_700636_sensors.json.gz`
- stage12_0084_20261024_200250_700636: landmark_noise,seed105;`results\data\stage12_0084_20261024_200250_700636_sensors.json.gz`
- stage12_0085_20261024_200250_700636: encoder_drift,seed101;`results\data\stage12_0085_20261024_200250_700636_sensors.json.gz`
- stage12_0086_20261024_200250_700636: encoder_drift,seed102;`results\data\stage12_0086_20261024_200250_700636_sensors.json.gz`
- stage12_0087_20261024_200250_700636: encoder_drift,seed103;`results\data\stage12_0087_20261024_200250_700636_sensors.json.gz`
- stage12_0088_20261024_200250_700636: encoder_drift,seed104;`results\data\stage12_0088_20261024_200250_700636_sensors.json.gz`
- stage12_0089_20261024_200250_700636: encoder_drift,seed105;`results\data\stage12_0089_20261024_200250_700636_sensors.json.gz`
- stage12_0090_20261024_200250_700636: imu_drift,seed101;`results\data\stage12_0090_20261024_200250_700636_sensors.json.gz`
- stage12_0091_20261024_200250_700636: imu_drift,seed102;`results\data\stage12_0091_20261024_200250_700636_sensors.json.gz`
- stage12_0092_20261024_200250_700636: imu_drift,seed103;`results\data\stage12_0092_20261024_200250_700636_sensors.json.gz`
- stage12_0093_20261024_200250_700636: imu_drift,seed104;`results\data\stage12_0093_20261024_200250_700636_sensors.json.gz`
- stage12_0094_20261024_200250_700636: imu_drift,seed105;`results\data\stage12_0094_20261024_200250_700636_sensors.json.gz`
- stage12_0095_20261024_200250_700636: landmark_dropout,seed101;`results\data\stage12_0095_20261024_200250_700636_sensors.json.gz`
- stage12_0096_20261024_200250_700636: landmark_dropout,seed102;`results\data\stage12_0096_20261024_200250_700636_sensors.json.gz`
- stage12_0097_20261024_200250_700636: landmark_dropout,seed103;`results\data\stage12_0097_20261024_200250_700636_sensors.json.gz`
- stage12_0098_20261024_200250_700636: landmark_dropout,seed104;`results\data\stage12_0098_20261024_200250_700636_sensors.json.gz`
- stage12_0099_20261024_200250_700636: landmark_dropout,seed105;`results\data\stage12_0099_20261024_200250_700636_sensors.json.gz`
- stage12_0100_20261024_200250_700636: encoder_dropout,seed101;`results\data\stage12_0100_20261024_200250_700636_sensors.json.gz`
- stage12_0101_20261024_200250_700636: encoder_dropout,seed102;`results\data\stage12_0101_20261024_200250_700636_sensors.json.gz`
- stage12_0102_20261024_200250_700636: encoder_dropout,seed103;`results\data\stage12_0102_20261024_200250_700636_sensors.json.gz`
- stage12_0103_20261024_200250_700636: encoder_dropout,seed104;`results\data\stage12_0103_20261024_200250_700636_sensors.json.gz`
- stage12_0104_20261024_200250_700636: encoder_dropout,seed105;`results\data\stage12_0104_20261024_200250_700636_sensors.json.gz`
- stage12_0105_20261024_200250_700636: imu_dropout,seed101;`results\data\stage12_0105_20261024_200250_700636_sensors.json.gz`
- stage12_0106_20261024_200250_700636: imu_dropout,seed102;`results\data\stage12_0106_20261024_200250_700636_sensors.json.gz`
- stage12_0107_20261024_200250_700636: imu_dropout,seed103;`results\data\stage12_0107_20261024_200250_700636_sensors.json.gz`
- stage12_0108_20261024_200250_700636: imu_dropout,seed104;`results\data\stage12_0108_20261024_200250_700636_sensors.json.gz`
- stage12_0109_20261024_200250_700636: imu_dropout,seed105;`results\data\stage12_0109_20261024_200250_700636_sensors.json.gz`
- stage12_0110_20261024_200250_700636: clean_long,seed101;`results\data\stage12_0110_20261024_200250_700636_sensors.json.gz`
- stage12_0111_20261024_200250_700636: clean_long,seed102;`results\data\stage12_0111_20261024_200250_700636_sensors.json.gz`
- stage12_0112_20261024_200250_700636: clean_long,seed103;`results\data\stage12_0112_20261024_200250_700636_sensors.json.gz`
- stage12_0113_20261024_200250_700636: clean_long,seed104;`results\data\stage12_0113_20261024_200250_700636_sensors.json.gz`
- stage12_0114_20261024_200250_700636: clean_long,seed105;`results\data\stage12_0114_20261024_200250_700636_sensors.json.gz`
- stage12_0115_20261024_200250_700636: triple_failure_long,seed101;`results\data\stage12_0115_20261024_200250_700636_sensors.json.gz`
- stage12_0116_20261024_200250_700636: triple_failure_long,seed102;`results\data\stage12_0116_20261024_200250_700636_sensors.json.gz`
- stage12_0117_20261024_200250_700636: triple_failure_long,seed103;`results\data\stage12_0117_20261024_200250_700636_sensors.json.gz`
- stage12_0118_20261024_200250_700636: triple_failure_long,seed104;`results\data\stage12_0118_20261024_200250_700636_sensors.json.gz`
- stage12_0119_20261024_200250_700636: triple_failure_long,seed105;`results\data\stage12_0119_20261024_200250_700636_sensors.json.gz`
- stage12_0120_20261024_200250_700636: cascading_long,seed101;`results\data\stage12_0120_20261024_200250_700636_sensors.json.gz`
- stage12_0121_20261024_200250_700636: cascading_long,seed102;`results\data\stage12_0121_20261024_200250_700636_sensors.json.gz`
- stage12_0122_20261024_200250_700636: cascading_long,seed103;`results\data\stage12_0122_20261024_200250_700636_sensors.json.gz`
- stage12_0123_20261024_200250_700636: cascading_long,seed104;`results\data\stage12_0123_20261024_200250_700636_sensors.json.gz`
- stage12_0124_20261024_200250_700636: cascading_long,seed105;`results\data\stage12_0124_20261024_200250_700636_sensors.json.gz`
- stage12_0125_20261024_200250_700636: temporary_multi_recovery_long,seed101;`results\data\stage12_0125_20261024_200250_700636_sensors.json.gz`
- stage12_0126_20261024_200250_700636: temporary_multi_recovery_long,seed102;`results\data\stage12_0126_20261024_200250_700636_sensors.json.gz`
- stage12_0127_20261024_200250_700636: temporary_multi_recovery_long,seed103;`results\data\stage12_0127_20261024_200250_700636_sensors.json.gz`
- stage12_0128_20261024_200250_700636: temporary_multi_recovery_long,seed104;`results\data\stage12_0128_20261024_200250_700636_sensors.json.gz`
- stage12_0129_20261024_200250_700636: temporary_multi_recovery_long,seed105;`results\data\stage12_0129_20261024_200250_700636_sensors.json.gz`


### Stage12 final scientific review — 20261024_200250_700636

130matched sensor realizations,650estimator evaluations,10clean calibration runs(seeds201–205) excluded. Evaluation101–105 frozen before gate results; no retuning. NIS thresholds={'gyro': 11.976558492182738, 'encoder+nonholonomic': 16.2662361962, 'landmark': 13.815510558}. Historical integrityPASS for10040 files/prefixes. Actual correlated dropout mask pairs checked=400. Full sensor-wise detector outcomes and healthy post-restoration rejection rates: `results\data\stage_12_sensorwise_detector_review_20261024_200250_700636.csv`.

Measured mean position RMSE(m),ordered count/fixed/PF/gated/offline-oracle:
- clean: 0.000856, 0.032470, 0.024034, 0.033146, 0.032470
- slip_landmark_outliers: 6.906841, 0.313297, 4.660689, 0.043380, 0.041972
- gyro_landmark_outliers: 0.000856, 0.318874, 0.346522, 0.252003, 0.044787
- encoder_imu_failure: 1.846817, 0.048632, 0.280666, 0.050360, 0.047936
- triple_failure: 1.846817, 0.395478, 3.641990, 5.262945, 0.195464
- cascading: 4.699719, 0.231654, 0.506708, 0.340690, 0.048480
- temporary_multi_recovery: 1.845776, 0.407613, 3.965772, 6.382252, 0.222030
- severe_combined: 2.417272, 0.768187, 3.140515, 2.942048, 0.062849
- long_combined: 1.682008, 1.182453, 1.856330, 3.754695, 0.240886

Gated lower mean than fixed in5/26cases; descriptive,not significance or universal superiority. Worst cases by strategy and individual-seed recoveries are retained in `results\data\stage_12_final_scientific_review_20261024_200250_700636.json` andmaster. No favorable outcome forced.

Healthy post-restoration landmark rejection fractions(mean across seeds):
- clean: None
- triple_failure: 0.8489795918367347
- severe_combined: 0.8159420289855073
- long_combined: 0.9879518072289156

Accepted-update NIS is selected by gating and cannot establish consistency. PF NIS covers only its motion front-end. Detector FPR/FNR exclude missing packets,new-map initialization and acceleration-only faults; sensor-window latency does not identify fault cause. Latent sub-count fault effects may be quantized out. Oracle is offline label-informed exclusion,not deployable or guaranteed upper bound. Recovery requires position<0.5m AND heading<0.2rad for1s; returning packets alone is insufficient.

Final phase times: `{"physical_cache": 0.37503300001844764, "training": 4.757640499970876, "numerical_matrix": 198.7129527000361, "visualization": 45.50072770001134, "documentation": 0.003803799976594746, "validation_attempt": 41.3374657999957}`. Elapsed since suite-ID creation773.180s includes implementation/reporting gaps. Inherited exact estimator settings: `results\data\stage_11_fusion_configuration_manifest_20261024_192616_404353.json` (hash in final review).22PNGs and6GIFs,each[30, 30, 30, 30, 30, 30]frames. Final review `results\data\stage_12_final_scientific_review_20261024_200250_700636.json`. Stage12 accepted within explicit limitations; next roadmapStage13 environment/trajectory studies remains incomplete.


Final visual verification: original22PNG contact sheets and sixGIFs inspected; eachGIF has30decoded frames and actual robot motion verified. SupplementaryFigure23 `results\figures\stage12_23_shared_input_architecture_20261024_200250_700636.png` is the canonical shared-input architecture: all fusion methods receive the same corrupted timestamped packet history,oracle labels only reach the offline oracle;count-only receives its encoder subset. OriginalFigure1 showed selected connections and is preserved. Total23valid PNGs and6GIFs. `results\data\stage_12_visual_verification_20261024_200250_700636.json` records visual verification.


## Stage13 verified results — 20261024_203703_054385

# Stage13 environment/trajectory generalization scientific report — 20261024_203703_054385

Authoritative46page roadmap `documentation\GÖRÜŞME-2 ANA YOL HARİTASI.pdf`,SHA256 `20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b`. SequentialStage13p13;environment/route levels11–12pp34–35. Open/corridor/many-corner/symmetric/loop worlds and short/long/square/loop/random routes covered. User9worlds and12families plus roadmaprandom13th implemented. No genuine loop closure or raw-feature SLAM.

Predeclared240design cells;0physically invalid prototypes explicitly excluded with collision reasons,not SLAM failures. Accepted1200paired sensor realizations×4methods=4800estimator evaluations. Every valid cell seeds101–105. Original216cells plus predeclared24open-world trajectory calibration/slip cells;all117nominal9×13pairings valid. Numeric thresholds frozen fromStage12training201–205;no environment tuning.

Primary matched straight-route comparison(4m/20s,same command history across all9worlds;synthetic point locations and wall occlusion vary):

|Environment|Encoder RMSE m|Fixed EKF m|PF m|Frozen gate m|Visible points mean|
|---|---:|---:|---:|---:|---:|
|open_sparse|0.000034|0.018686|0.013997|0.018068|6.800|
|straight_corridor|0.000034|0.015919|0.012239|0.016286|8.720|
|narrow_corridor|0.000034|0.014662|0.011863|0.014687|8.840|
|L_corridor|0.000034|0.016652|0.008647|0.016260|2.880|
|T_junction|0.000034|0.016566|0.012874|0.016749|4.770|
|multiple_rooms|0.000034|0.019988|0.014919|0.019471|3.270|
|cluttered|0.000034|0.018756|0.012039|0.018053|4.290|
|symmetric|0.000034|0.019893|0.012353|0.019654|6.200|
|complex_loop|0.000034|0.020894|0.010945|0.020596|3.330|

Trajectory comparison in the same open world,durations and curvature differ;rows are means,not significance:

|Family|Duration s|Counts m|Fixed m|PF m|Gate m|
|---|---:|---:|---:|---:|---:|
|straight|20.0|0.000034|0.018686|0.013997|0.018068|
|spin|8.0|0.000000|0.012519|0.004996|0.012422|
|circle|16.0|0.000029|0.016254|0.010456|0.016320|
|square|16.0|0.004100|0.017225|0.011747|0.017624|
|figure_eight|24.0|0.000037|0.018332|0.013193|0.018420|
|S_shape|16.0|0.000040|0.015280|0.010501|0.015684|
|zigzag|19.7|0.003473|0.023821|0.010920|0.034698|
|corridor_traversal|55.4|0.000882|0.029225|0.038259|0.028571|
|repeated_turns|32.0|0.004242|0.018887|0.013723|0.019503|
|long_mixed|112.0|0.002528|0.018535|0.014733|0.018858|
|return_to_start|34.8|0.001358|0.017829|0.015721|0.017625|
|revisit|48.0|0.004290|0.018641|0.015145|0.018832|
|random_walk|38.4|0.003737|0.024037|0.011007|0.025918|

Nested density/visibility(all9worlds executed;selected views in figures):
- open_sparse/sparse: landmarks=4,meanvisible=1.250,geometricvisibility=0.312500,fixedRMSE=0.033751±0.013593m.
- open_sparse/moderate: landmarks=12,meanvisible=6.800,geometricvisibility=0.566667,fixedRMSE=0.018686±0.005994m.
- open_sparse/dense: landmarks=24,meanvisible=14.900,geometricvisibility=0.620833,fixedRMSE=0.014025±0.005076m.
- open_sparse/asymmetric: landmarks=12,meanvisible=4.150,geometricvisibility=0.345833,fixedRMSE=0.018776±0.005237m.
- open_sparse/weak_repetitive: landmarks=12,meanvisible=6.870,geometricvisibility=0.572500,fixedRMSE=0.015666±0.004379m.
- open_sparse/limited_visibility: landmarks=12,meanvisible=0.450,geometricvisibility=0.037500,fixedRMSE=0.025224±0.013685m.
- open_sparse/temporary_missing: landmarks=12,meanvisible=6.800,geometricvisibility=0.566667,fixedRMSE=0.018821±0.004797m.
- narrow_corridor/sparse: landmarks=4,meanvisible=3.110,geometricvisibility=0.777500,fixedRMSE=0.019597±0.007640m.
- narrow_corridor/moderate: landmarks=12,meanvisible=8.840,geometricvisibility=0.736667,fixedRMSE=0.014662±0.003353m.
- narrow_corridor/dense: landmarks=24,meanvisible=18.250,geometricvisibility=0.760417,fixedRMSE=0.012464±0.003385m.
- narrow_corridor/asymmetric: landmarks=12,meanvisible=10.730,geometricvisibility=0.894167,fixedRMSE=0.013765±0.004211m.
- narrow_corridor/weak_repetitive: landmarks=12,meanvisible=6.870,geometricvisibility=0.572500,fixedRMSE=0.015666±0.004379m.
- narrow_corridor/limited_visibility: landmarks=12,meanvisible=2.290,geometricvisibility=0.190833,fixedRMSE=0.016922±0.008993m.
- narrow_corridor/temporary_missing: landmarks=12,meanvisible=8.840,geometricvisibility=0.736667,fixedRMSE=0.015079±0.002080m.
- multiple_rooms/sparse: landmarks=4,meanvisible=1.250,geometricvisibility=0.312500,fixedRMSE=0.033751±0.013593m.
- multiple_rooms/moderate: landmarks=12,meanvisible=3.270,geometricvisibility=0.272500,fixedRMSE=0.019988±0.007009m.
- multiple_rooms/dense: landmarks=24,meanvisible=6.840,geometricvisibility=0.285000,fixedRMSE=0.020007±0.007570m.
- multiple_rooms/asymmetric: landmarks=12,meanvisible=1.590,geometricvisibility=0.132500,fixedRMSE=0.018036±0.004987m.
- multiple_rooms/weak_repetitive: landmarks=12,meanvisible=6.870,geometricvisibility=0.572500,fixedRMSE=0.015666±0.004379m.
- multiple_rooms/limited_visibility: landmarks=12,meanvisible=0.450,geometricvisibility=0.037500,fixedRMSE=0.025224±0.013685m.
- multiple_rooms/temporary_missing: landmarks=12,meanvisible=3.270,geometricvisibility=0.272500,fixedRMSE=0.020501±0.006127m.

Stage12profile transfer across worlds,means(m):
- open_sparse/triple_failure: encoder_counts=0.848169; fixed_EKF=0.201339; PF_fusion=1.305933; gated_EKF=0.998140
- open_sparse/temporary_multi_recovery: encoder_counts=0.848002; fixed_EKF=0.197945; PF_fusion=1.304994; gated_EKF=1.103342
- straight_corridor/triple_failure: encoder_counts=0.623029; fixed_EKF=0.150025; PF_fusion=0.823131; gated_EKF=0.397243
- straight_corridor/temporary_multi_recovery: encoder_counts=0.622923; fixed_EKF=0.154006; PF_fusion=0.801275; gated_EKF=0.391933
- narrow_corridor/triple_failure: encoder_counts=0.463618; fixed_EKF=0.082473; PF_fusion=0.542007; gated_EKF=0.407053
- narrow_corridor/temporary_multi_recovery: encoder_counts=0.463546; fixed_EKF=0.081429; PF_fusion=0.506815; gated_EKF=0.519204
- L_corridor/triple_failure: encoder_counts=0.623029; fixed_EKF=0.158124; PF_fusion=0.830098; gated_EKF=0.405458
- L_corridor/temporary_multi_recovery: encoder_counts=0.622923; fixed_EKF=0.172967; PF_fusion=0.739912; gated_EKF=0.413745
- T_junction/triple_failure: encoder_counts=0.623029; fixed_EKF=0.144905; PF_fusion=0.851991; gated_EKF=0.539958
- T_junction/temporary_multi_recovery: encoder_counts=0.622923; fixed_EKF=0.143463; PF_fusion=0.739359; gated_EKF=0.438106
- multiple_rooms/triple_failure: encoder_counts=0.848169; fixed_EKF=0.200350; PF_fusion=1.220482; gated_EKF=1.207582
- multiple_rooms/temporary_multi_recovery: encoder_counts=0.848002; fixed_EKF=0.197323; PF_fusion=1.094949; gated_EKF=1.252464
- cluttered/triple_failure: encoder_counts=0.848169; fixed_EKF=0.199155; PF_fusion=1.268172; gated_EKF=1.110382
- cluttered/temporary_multi_recovery: encoder_counts=0.848002; fixed_EKF=0.196265; PF_fusion=1.174304; gated_EKF=1.023822
- symmetric/triple_failure: encoder_counts=0.848169; fixed_EKF=0.200384; PF_fusion=1.225392; gated_EKF=1.159544
- symmetric/temporary_multi_recovery: encoder_counts=0.848002; fixed_EKF=0.197022; PF_fusion=1.288615; gated_EKF=1.097573
- complex_loop/triple_failure: encoder_counts=0.848169; fixed_EKF=0.200189; PF_fusion=1.247443; gated_EKF=1.070221
- complex_loop/temporary_multi_recovery: encoder_counts=0.848002; fixed_EKF=0.196871; PF_fusion=1.281275; gated_EKF=1.058290

Trajectory amplification supplement(open world):
- spin/encoder_calibration: encoder_counts=0.005111m; fixed_EKF=0.013101m; PF_fusion=0.014283m; gated_EKF=0.013037m
- spin/symmetric_slip: encoder_counts=0.000000m; fixed_EKF=0.025012m; PF_fusion=0.011240m; gated_EKF=0.034364m
- circle/encoder_calibration: encoder_counts=0.103332m; fixed_EKF=0.017637m; PF_fusion=0.064924m; gated_EKF=0.017709m
- circle/symmetric_slip: encoder_counts=0.284519m; fixed_EKF=0.053990m; PF_fusion=0.140638m; gated_EKF=0.054722m
- square/encoder_calibration: encoder_counts=0.157664m; fixed_EKF=0.023212m; PF_fusion=0.152484m; gated_EKF=0.024015m
- square/symmetric_slip: encoder_counts=0.330107m; fixed_EKF=0.061936m; PF_fusion=0.185067m; gated_EKF=0.059693m
- figure_eight/encoder_calibration: encoder_counts=0.286607m; fixed_EKF=0.023010m; PF_fusion=0.168865m; gated_EKF=0.023466m
- figure_eight/symmetric_slip: encoder_counts=0.862684m; fixed_EKF=0.065752m; PF_fusion=0.537164m; gated_EKF=0.068125m
- S_shape/encoder_calibration: encoder_counts=0.189115m; fixed_EKF=0.019083m; PF_fusion=0.082519m; gated_EKF=0.020181m
- S_shape/symmetric_slip: encoder_counts=0.238662m; fixed_EKF=0.039345m; PF_fusion=0.159596m; gated_EKF=0.040172m
- zigzag/encoder_calibration: encoder_counts=0.390191m; fixed_EKF=0.024004m; PF_fusion=0.169643m; gated_EKF=0.032999m
- zigzag/symmetric_slip: encoder_counts=0.284899m; fixed_EKF=0.044555m; PF_fusion=0.225183m; gated_EKF=0.052443m
- corridor_traversal/encoder_calibration: encoder_counts=7.401363m; fixed_EKF=0.043485m; PF_fusion=5.180156m; gated_EKF=0.043651m
- corridor_traversal/symmetric_slip: encoder_counts=0.663739m; fixed_EKF=0.083065m; PF_fusion=0.437204m; gated_EKF=0.086244m
- repeated_turns/encoder_calibration: encoder_counts=0.365541m; fixed_EKF=0.024856m; PF_fusion=0.288552m; gated_EKF=0.025927m
- repeated_turns/symmetric_slip: encoder_counts=0.634424m; fixed_EKF=0.046785m; PF_fusion=0.470854m; gated_EKF=0.045958m
- long_mixed/encoder_calibration: encoder_counts=0.822285m; fixed_EKF=0.024086m; PF_fusion=0.627783m; gated_EKF=0.024940m
- long_mixed/symmetric_slip: encoder_counts=0.601667m; fixed_EKF=0.029687m; PF_fusion=0.426385m; gated_EKF=0.030080m
- return_to_start/encoder_calibration: encoder_counts=1.205261m; fixed_EKF=0.024192m; PF_fusion=0.884495m; gated_EKF=0.024313m
- return_to_start/symmetric_slip: encoder_counts=0.624929m; fixed_EKF=0.075098m; PF_fusion=0.463744m; gated_EKF=0.080033m
- revisit/encoder_calibration: encoder_counts=0.366733m; fixed_EKF=0.024803m; PF_fusion=0.317070m; gated_EKF=0.025582m
- revisit/symmetric_slip: encoder_counts=0.430065m; fixed_EKF=0.039423m; PF_fusion=0.409204m; gated_EKF=0.038644m
- random_walk/encoder_calibration: encoder_counts=0.353769m; fixed_EKF=0.023952m; PF_fusion=0.155455m; gated_EKF=0.025970m
- random_walk/symmetric_slip: encoder_counts=0.213655m; fixed_EKF=0.031834m; PF_fusion=0.275879m; gated_EKF=0.036470m

Recovery uses position<0.5m AND heading<0.2rad over50outputs;post-restoration healthy landmark rejection fractions are inpost_restoration_gating.csv. Missing valid innovations yieldnull fractions,not zero. Four categories remain separate;master retains individual-seed divergences/numerical failures.

Revisit/return routes: ordinary known-ID landmark corrections may change return errors. No place-recognition or loop-closure event detector exists. End-position distance from known start is reported only if actual GT ends within0.05m of start;this does not prove loop-closure detection.

Research candidates: transfer of innovation-gate calibration across visibility/geometry;post-outage rejection of healthy known-ID observations;finite-particle support under bias;uncertainty consistency with temporally held controls. Advisor questions:hold-out maps/trajectories and real sensors? causal observability test vs known-map proxy? recovery hysteresis or adaptive covariance on separate training only? No final thesis topic selected.

Limitations:
- Track A is actual ray-casting with two17beam180deg units at±0.08m inside the declared robot disc(radius0.12m),maxrange20m. Track B uses separate synthetic known-ID range/bearing points with actual wall occlusion. No raw feature extraction,unknown association,place recognition or loop-closure detection.
- All117 nominal9world×13family pairings are predeclared. Additional density/visibility conditions,straight-route slip/calibration/severe-fault transfer and112s Stage12 outage transfer are explicit. A supplementary complete13family calibration/slip sweep in the open world answers trajectory amplification; collision-invalid prototypes are excluded physically,never labeled SLAM failure.
- Offline planning/scaling uses the world only to create collision-free command variants; deployment estimators never receive geometry,planned controls,true landmark coordinates or future poses. Initial pose(2,2,0)and actual initial velocity are known controlled priors. No GT reset after restoration.
- Continuous collision certificates use actual wheel-ground motion,a0.12m swept disc,and half-subarc travel bounds on1-Lipschitz wall distance. Simulator has no collision response. Estimated poses are not collision-constrained and may cross walls when inaccurate; only actual physical trajectories are certified.
- Straight,spin and return-to-start command histories are matched across environments. Other families scale radius/side length or use feasible world-specific traversal/random routes; duration,distance and curvature differences confound pooled environment averages. Primary environment comparisons use identical straight commands; report exact variants and durations.
- Roadmap random family is added to the user12families. Long mixed routes combine closed square/circle/spin/out-and-back cycles,not arbitrary long-range exploration. Corridor/multi-room route coverage does not prove exhaustive building exploration.
- Landmark counts4/12/24 are nested; common-ID/time/seed Gaussian draws are invariant to density/visibility. Asymmetric/weak distributions change geometry and IDs. Weak/repetitive or symmetric layouts with supplied IDs are not unknown-association ambiguity experiments.
- Visibility uses minrange0.05m,maxrange10m,FOV270deg and wall line-of-sight; limited profile uses3m/90deg. Temporary missing profile removes landmark packets5–10s,not raw beams. Stage13 introduces explicit synthetic landmark occlusion,so it does not reproduce earlier unoccluded Stage12 histories.
- Information eigenvalue/rank metrics are offline known-map pose-Jacobian proxies in SI(m,rad),not proof of joint SLAM observability or hardware uncertainty. Visibility is geometric before packet corruption; delivered observations are recorded separately.
- The protected Stage11/12 EKF and PF models remain unchanged. Fixed white-noise/process/bias assumptions,finite-exposure endpoint approximation,held-control temporal correlations and approximate cascaded PF increments limit consistency. PF map RMSE uses best-weight-particle map; unseen landmarks are excluded and map coverage is reported.
- Frozen Stage12 gates come from clean training seeds201–205; evaluation101–105 never retune by environment. Hard NIS gating is not adaptive covariance,does not gate accelerometer controls/new landmark initialization,and can reject healthy restored data. Accepted-only NIS is selection-biased; PF NIS covers its motion front-end rather than joint landmark updates.
- Measurement liveness is age≤one expected period. No landmark reference means no recent map-relative observations,not loss of GPS(all cases have no GPS). Recovery requires position<0.5m AND heading<0.2rad for50consecutive50Hz outputs. Re-admitted packets alone are not recovery.
- Physical slip is longitudinal kinematics,not tire/contact/lateral dynamics. Calibration changes decoder left radius only,not open-loop controller geometry. Pulse delta packets lost during dropout are not recovered later. Fault labels remain offline; sub-count injected perturbations can quantize out.
- Raw injected outliers may exceed nominal maxrange; they remain visibly corrupted diagnostic telemetry,not invented true wall returns. Robot self-occlusion,3D pitch/roll,temperature,vibration and real landmark extraction are outside the model.
- Five seeds support descriptive means,SD,medians and Student-t4 mean CIs,not universal significance. Deterministic count-pose and geometric metrics retain effective n1. Individual-seed divergences,recovery failures and physically excluded pairings remain visible. No final thesis topic selected.

Measured phases at report creation:
```json
{
  "physics_geometry_visibility_preparation": 65.46984490001341,
  "numerical_matrix": 5064.583970399981,
  "trajectory_fault_supplement_preparation": 38.395745099987835,
  "trajectory_fault_supplement_numeric": 229.58048040000722,
  "visualization": 122.4479571999982
}
```
Profiler and optimization:
```json
{
  "single_probe_s": 1.0422570999944583,
  "profile": "         3404847 function calls (3265685 primitive calls) in 1.903 seconds\n\n   Ordered by: cumulative time\n   List reduced from 230 to 12 due to restriction <12>\n\n   ncalls  tottime  percall  cumtime  percall filename:lineno(function)\n        1    0.106    0.106    1.952    1.952 C:\\Projects\\2d-slam-research\\experiments\\stage_13_engine.py:21(run)\n     1000    0.234    0.000    0.477    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:75(predict_local)\n     4937    0.147    0.000    0.342    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:34(update)\n        1    0.018    0.018    0.278    0.278 C:\\Projects\\2d-slam-research\\experiments\\stage_13_inputs.py:100(build)\n      100    0.105    0.001    0.276    0.003 C:\\Projects\\2d-slam-research\\algorithms\\fastslam.py:43(update)\n     3000    0.008    0.000    0.254    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:42(gyro)\n     1869    0.019    0.000    0.180    0.000 C:\\Projects\\2d-slam-research\\algorithms\\robust_sensor_fusion.py:10(update)\n    13752    0.082    0.000    0.178    0.000 C:\\Projects\\2d-slam-research\\.venv\\Lib\\site-packages\\numpy\\linalg\\_linalg.py:374(solve)\n120500/100    0.079    0.000    0.164    0.002 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:119(deepcopy)\n14300/100    0.014    0.000    0.164    0.002 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:192(_deepcopy_list)\n 4000/200    0.018    0.000    0.163    0.001 C:\\Users\\Hilal Nur TURAN\\AppData\\Local\\Programs\\Python\\Python313\\Lib\\copy.py:218(_deepcopy_dict)\n     3000    0.115    0.000    0.152    0.000 C:\\Projects\\2d-slam-research\\algorithms\\sensor_fusion.py:18(predict)\n\n\n",
  "workers": 2,
  "BLAS_threads": 1,
  "optimizations": [
    "Cached feasible physical routes",
    "Cached ideal wall occlusion/raw rays with bounded8-entry caches",
    "ID/time keyed common noise across landmark densities",
    "All4estimators share same realization",
    "Buffered CSV/gzip output",
    "Parallel independent seed tasks",
    "Plots/GIFs after numerical runs",
    "Completed hashes checked, no completed-run repeats"
  ],
  "two_cold_parallel_probes_s": 1.369087999977637,
  "benchmark_scope": "One sequential vs two parallel probes including spawn, not full-suite speedup."
}
```

Artifacts:
- `results\data\stage_13_master_20261024_203703_054385.json`
- `results\data\stage_13_environment_geometry_manifest_20261024_203703_054385.json`
- `results\data\stage_13_trajectory_configuration_manifest_20261024_203703_054385.json`
- `results\data\stage_13_landmark_distribution_manifest_20261024_203703_054385.json`
- `results\data\stage_13_sensor_failure_configuration_manifest_20261024_203703_054385.json`
- `results\data\stage_13_master_20261024_203703_054385.csv`
- `results\data\stage_13_multiseed_statistics_20261024_203703_054385.csv`
- `results\data\stage_13_post_restoration_gating_20261024_203703_054385.csv`
- `results\figures\stage13_01_20261024_203703_054385.png`
- `results\figures\stage13_02_20261024_203703_054385.png`
- `results\figures\stage13_03_20261024_203703_054385.png`
- `results\figures\stage13_04_20261024_203703_054385.png`
- `results\figures\stage13_05_20261024_203703_054385.png`
- `results\figures\stage13_06_20261024_203703_054385.png`
- `results\figures\stage13_07_20261024_203703_054385.png`
- `results\figures\stage13_08_20261024_203703_054385.png`
- `results\figures\stage13_09_20261024_203703_054385.png`
- `results\figures\stage13_10_20261024_203703_054385.png`
- `results\figures\stage13_11_20261024_203703_054385.png`
- `results\figures\stage13_12_20261024_203703_054385.png`
- `results\figures\stage13_13_20261024_203703_054385.png`
- `results\figures\stage13_14_20261024_203703_054385.png`
- `results\figures\stage13_15_20261024_203703_054385.png`
- `results\figures\stage13_16_20261024_203703_054385.png`
- `results\figures\stage13_17_20261024_203703_054385.png`
- `results\figures\stage13_18_20261024_203703_054385.png`
- `results\figures\stage13_19_20261024_203703_054385.png`
- `results\figures\stage13_20_20261024_203703_054385.png`
- `results\figures\stage13_21_20261024_203703_054385.png`
- `results\figures\stage13_22_20261024_203703_054385.png`
- `results\figures\stage13_23_20261024_203703_054385.png`
- `results\figures\stage13_24_20261024_203703_054385.png`
- `results\figures\stage13_robot_open_sparse_corridor_traversal_clean_20261024_203703_054385.gif`
- `results\figures\stage13_robot_narrow_corridor_corridor_traversal_clean_20261024_203703_054385.gif`
- `results\figures\stage13_robot_L_corridor_corridor_traversal_clean_20261024_203703_054385.gif`
- `results\figures\stage13_robot_multiple_rooms_corridor_traversal_clean_20261024_203703_054385.gif`
- `results\figures\stage13_robot_symmetric_corridor_traversal_clean_20261024_203703_054385.gif`
- `results\figures\stage13_robot_open_sparse_long_mixed_temporary_multi_recovery_20261024_203703_054385.gif`

All accepted sensor run IDs(each4strategy CSVs):
- stage13_0000_20261024_203703_054385: open_sparse/straight/moderate/clean,seed101;`results\data\stage13_0000_20261024_203703_054385_sensors.json.gz`
- stage13_0001_20261024_203703_054385: open_sparse/straight/moderate/clean,seed102;`results\data\stage13_0001_20261024_203703_054385_sensors.json.gz`
- stage13_0002_20261024_203703_054385: open_sparse/straight/moderate/clean,seed103;`results\data\stage13_0002_20261024_203703_054385_sensors.json.gz`
- stage13_0003_20261024_203703_054385: open_sparse/straight/moderate/clean,seed104;`results\data\stage13_0003_20261024_203703_054385_sensors.json.gz`
- stage13_0004_20261024_203703_054385: open_sparse/straight/moderate/clean,seed105;`results\data\stage13_0004_20261024_203703_054385_sensors.json.gz`
- stage13_0005_20261024_203703_054385: open_sparse/spin/moderate/clean,seed101;`results\data\stage13_0005_20261024_203703_054385_sensors.json.gz`
- stage13_0006_20261024_203703_054385: open_sparse/spin/moderate/clean,seed102;`results\data\stage13_0006_20261024_203703_054385_sensors.json.gz`
- stage13_0007_20261024_203703_054385: open_sparse/spin/moderate/clean,seed103;`results\data\stage13_0007_20261024_203703_054385_sensors.json.gz`
- stage13_0008_20261024_203703_054385: open_sparse/spin/moderate/clean,seed104;`results\data\stage13_0008_20261024_203703_054385_sensors.json.gz`
- stage13_0009_20261024_203703_054385: open_sparse/spin/moderate/clean,seed105;`results\data\stage13_0009_20261024_203703_054385_sensors.json.gz`
- stage13_0010_20261024_203703_054385: open_sparse/circle/moderate/clean,seed101;`results\data\stage13_0010_20261024_203703_054385_sensors.json.gz`
- stage13_0011_20261024_203703_054385: open_sparse/circle/moderate/clean,seed102;`results\data\stage13_0011_20261024_203703_054385_sensors.json.gz`
- stage13_0012_20261024_203703_054385: open_sparse/circle/moderate/clean,seed103;`results\data\stage13_0012_20261024_203703_054385_sensors.json.gz`
- stage13_0013_20261024_203703_054385: open_sparse/circle/moderate/clean,seed104;`results\data\stage13_0013_20261024_203703_054385_sensors.json.gz`
- stage13_0014_20261024_203703_054385: open_sparse/circle/moderate/clean,seed105;`results\data\stage13_0014_20261024_203703_054385_sensors.json.gz`
- stage13_0015_20261024_203703_054385: open_sparse/square/moderate/clean,seed101;`results\data\stage13_0015_20261024_203703_054385_sensors.json.gz`
- stage13_0016_20261024_203703_054385: open_sparse/square/moderate/clean,seed102;`results\data\stage13_0016_20261024_203703_054385_sensors.json.gz`
- stage13_0017_20261024_203703_054385: open_sparse/square/moderate/clean,seed103;`results\data\stage13_0017_20261024_203703_054385_sensors.json.gz`
- stage13_0018_20261024_203703_054385: open_sparse/square/moderate/clean,seed104;`results\data\stage13_0018_20261024_203703_054385_sensors.json.gz`
- stage13_0019_20261024_203703_054385: open_sparse/square/moderate/clean,seed105;`results\data\stage13_0019_20261024_203703_054385_sensors.json.gz`
- stage13_0020_20261024_203703_054385: open_sparse/figure_eight/moderate/clean,seed101;`results\data\stage13_0020_20261024_203703_054385_sensors.json.gz`
- stage13_0021_20261024_203703_054385: open_sparse/figure_eight/moderate/clean,seed102;`results\data\stage13_0021_20261024_203703_054385_sensors.json.gz`
- stage13_0022_20261024_203703_054385: open_sparse/figure_eight/moderate/clean,seed103;`results\data\stage13_0022_20261024_203703_054385_sensors.json.gz`
- stage13_0023_20261024_203703_054385: open_sparse/figure_eight/moderate/clean,seed104;`results\data\stage13_0023_20261024_203703_054385_sensors.json.gz`
- stage13_0024_20261024_203703_054385: open_sparse/figure_eight/moderate/clean,seed105;`results\data\stage13_0024_20261024_203703_054385_sensors.json.gz`
- stage13_0025_20261024_203703_054385: open_sparse/S_shape/moderate/clean,seed101;`results\data\stage13_0025_20261024_203703_054385_sensors.json.gz`
- stage13_0026_20261024_203703_054385: open_sparse/S_shape/moderate/clean,seed102;`results\data\stage13_0026_20261024_203703_054385_sensors.json.gz`
- stage13_0027_20261024_203703_054385: open_sparse/S_shape/moderate/clean,seed103;`results\data\stage13_0027_20261024_203703_054385_sensors.json.gz`
- stage13_0028_20261024_203703_054385: open_sparse/S_shape/moderate/clean,seed104;`results\data\stage13_0028_20261024_203703_054385_sensors.json.gz`
- stage13_0029_20261024_203703_054385: open_sparse/S_shape/moderate/clean,seed105;`results\data\stage13_0029_20261024_203703_054385_sensors.json.gz`
- stage13_0030_20261024_203703_054385: open_sparse/zigzag/moderate/clean,seed101;`results\data\stage13_0030_20261024_203703_054385_sensors.json.gz`
- stage13_0031_20261024_203703_054385: open_sparse/zigzag/moderate/clean,seed102;`results\data\stage13_0031_20261024_203703_054385_sensors.json.gz`
- stage13_0032_20261024_203703_054385: open_sparse/zigzag/moderate/clean,seed103;`results\data\stage13_0032_20261024_203703_054385_sensors.json.gz`
- stage13_0033_20261024_203703_054385: open_sparse/zigzag/moderate/clean,seed104;`results\data\stage13_0033_20261024_203703_054385_sensors.json.gz`
- stage13_0034_20261024_203703_054385: open_sparse/zigzag/moderate/clean,seed105;`results\data\stage13_0034_20261024_203703_054385_sensors.json.gz`
- stage13_0035_20261024_203703_054385: open_sparse/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0035_20261024_203703_054385_sensors.json.gz`
- stage13_0036_20261024_203703_054385: open_sparse/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0036_20261024_203703_054385_sensors.json.gz`
- stage13_0037_20261024_203703_054385: open_sparse/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0037_20261024_203703_054385_sensors.json.gz`
- stage13_0038_20261024_203703_054385: open_sparse/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0038_20261024_203703_054385_sensors.json.gz`
- stage13_0039_20261024_203703_054385: open_sparse/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0039_20261024_203703_054385_sensors.json.gz`
- stage13_0040_20261024_203703_054385: open_sparse/repeated_turns/moderate/clean,seed101;`results\data\stage13_0040_20261024_203703_054385_sensors.json.gz`
- stage13_0041_20261024_203703_054385: open_sparse/repeated_turns/moderate/clean,seed102;`results\data\stage13_0041_20261024_203703_054385_sensors.json.gz`
- stage13_0042_20261024_203703_054385: open_sparse/repeated_turns/moderate/clean,seed103;`results\data\stage13_0042_20261024_203703_054385_sensors.json.gz`
- stage13_0043_20261024_203703_054385: open_sparse/repeated_turns/moderate/clean,seed104;`results\data\stage13_0043_20261024_203703_054385_sensors.json.gz`
- stage13_0044_20261024_203703_054385: open_sparse/repeated_turns/moderate/clean,seed105;`results\data\stage13_0044_20261024_203703_054385_sensors.json.gz`
- stage13_0045_20261024_203703_054385: open_sparse/long_mixed/moderate/clean,seed101;`results\data\stage13_0045_20261024_203703_054385_sensors.json.gz`
- stage13_0046_20261024_203703_054385: open_sparse/long_mixed/moderate/clean,seed102;`results\data\stage13_0046_20261024_203703_054385_sensors.json.gz`
- stage13_0047_20261024_203703_054385: open_sparse/long_mixed/moderate/clean,seed103;`results\data\stage13_0047_20261024_203703_054385_sensors.json.gz`
- stage13_0048_20261024_203703_054385: open_sparse/long_mixed/moderate/clean,seed104;`results\data\stage13_0048_20261024_203703_054385_sensors.json.gz`
- stage13_0049_20261024_203703_054385: open_sparse/long_mixed/moderate/clean,seed105;`results\data\stage13_0049_20261024_203703_054385_sensors.json.gz`
- stage13_0050_20261024_203703_054385: open_sparse/return_to_start/moderate/clean,seed101;`results\data\stage13_0050_20261024_203703_054385_sensors.json.gz`
- stage13_0051_20261024_203703_054385: open_sparse/return_to_start/moderate/clean,seed102;`results\data\stage13_0051_20261024_203703_054385_sensors.json.gz`
- stage13_0052_20261024_203703_054385: open_sparse/return_to_start/moderate/clean,seed103;`results\data\stage13_0052_20261024_203703_054385_sensors.json.gz`
- stage13_0053_20261024_203703_054385: open_sparse/return_to_start/moderate/clean,seed104;`results\data\stage13_0053_20261024_203703_054385_sensors.json.gz`
- stage13_0054_20261024_203703_054385: open_sparse/return_to_start/moderate/clean,seed105;`results\data\stage13_0054_20261024_203703_054385_sensors.json.gz`
- stage13_0055_20261024_203703_054385: open_sparse/revisit/moderate/clean,seed101;`results\data\stage13_0055_20261024_203703_054385_sensors.json.gz`
- stage13_0056_20261024_203703_054385: open_sparse/revisit/moderate/clean,seed102;`results\data\stage13_0056_20261024_203703_054385_sensors.json.gz`
- stage13_0057_20261024_203703_054385: open_sparse/revisit/moderate/clean,seed103;`results\data\stage13_0057_20261024_203703_054385_sensors.json.gz`
- stage13_0058_20261024_203703_054385: open_sparse/revisit/moderate/clean,seed104;`results\data\stage13_0058_20261024_203703_054385_sensors.json.gz`
- stage13_0059_20261024_203703_054385: open_sparse/revisit/moderate/clean,seed105;`results\data\stage13_0059_20261024_203703_054385_sensors.json.gz`
- stage13_0060_20261024_203703_054385: open_sparse/random_walk/moderate/clean,seed101;`results\data\stage13_0060_20261024_203703_054385_sensors.json.gz`
- stage13_0061_20261024_203703_054385: open_sparse/random_walk/moderate/clean,seed102;`results\data\stage13_0061_20261024_203703_054385_sensors.json.gz`
- stage13_0062_20261024_203703_054385: open_sparse/random_walk/moderate/clean,seed103;`results\data\stage13_0062_20261024_203703_054385_sensors.json.gz`
- stage13_0063_20261024_203703_054385: open_sparse/random_walk/moderate/clean,seed104;`results\data\stage13_0063_20261024_203703_054385_sensors.json.gz`
- stage13_0064_20261024_203703_054385: open_sparse/random_walk/moderate/clean,seed105;`results\data\stage13_0064_20261024_203703_054385_sensors.json.gz`
- stage13_0065_20261024_203703_054385: open_sparse/straight/sparse/clean,seed101;`results\data\stage13_0065_20261024_203703_054385_sensors.json.gz`
- stage13_0066_20261024_203703_054385: open_sparse/straight/sparse/clean,seed102;`results\data\stage13_0066_20261024_203703_054385_sensors.json.gz`
- stage13_0067_20261024_203703_054385: open_sparse/straight/sparse/clean,seed103;`results\data\stage13_0067_20261024_203703_054385_sensors.json.gz`
- stage13_0068_20261024_203703_054385: open_sparse/straight/sparse/clean,seed104;`results\data\stage13_0068_20261024_203703_054385_sensors.json.gz`
- stage13_0069_20261024_203703_054385: open_sparse/straight/sparse/clean,seed105;`results\data\stage13_0069_20261024_203703_054385_sensors.json.gz`
- stage13_0070_20261024_203703_054385: open_sparse/straight/dense/clean,seed101;`results\data\stage13_0070_20261024_203703_054385_sensors.json.gz`
- stage13_0071_20261024_203703_054385: open_sparse/straight/dense/clean,seed102;`results\data\stage13_0071_20261024_203703_054385_sensors.json.gz`
- stage13_0072_20261024_203703_054385: open_sparse/straight/dense/clean,seed103;`results\data\stage13_0072_20261024_203703_054385_sensors.json.gz`
- stage13_0073_20261024_203703_054385: open_sparse/straight/dense/clean,seed104;`results\data\stage13_0073_20261024_203703_054385_sensors.json.gz`
- stage13_0074_20261024_203703_054385: open_sparse/straight/dense/clean,seed105;`results\data\stage13_0074_20261024_203703_054385_sensors.json.gz`
- stage13_0075_20261024_203703_054385: open_sparse/straight/asymmetric/clean,seed101;`results\data\stage13_0075_20261024_203703_054385_sensors.json.gz`
- stage13_0076_20261024_203703_054385: open_sparse/straight/asymmetric/clean,seed102;`results\data\stage13_0076_20261024_203703_054385_sensors.json.gz`
- stage13_0077_20261024_203703_054385: open_sparse/straight/asymmetric/clean,seed103;`results\data\stage13_0077_20261024_203703_054385_sensors.json.gz`
- stage13_0078_20261024_203703_054385: open_sparse/straight/asymmetric/clean,seed104;`results\data\stage13_0078_20261024_203703_054385_sensors.json.gz`
- stage13_0079_20261024_203703_054385: open_sparse/straight/asymmetric/clean,seed105;`results\data\stage13_0079_20261024_203703_054385_sensors.json.gz`
- stage13_0080_20261024_203703_054385: open_sparse/straight/weak_repetitive/clean,seed101;`results\data\stage13_0080_20261024_203703_054385_sensors.json.gz`
- stage13_0081_20261024_203703_054385: open_sparse/straight/weak_repetitive/clean,seed102;`results\data\stage13_0081_20261024_203703_054385_sensors.json.gz`
- stage13_0082_20261024_203703_054385: open_sparse/straight/weak_repetitive/clean,seed103;`results\data\stage13_0082_20261024_203703_054385_sensors.json.gz`
- stage13_0083_20261024_203703_054385: open_sparse/straight/weak_repetitive/clean,seed104;`results\data\stage13_0083_20261024_203703_054385_sensors.json.gz`
- stage13_0084_20261024_203703_054385: open_sparse/straight/weak_repetitive/clean,seed105;`results\data\stage13_0084_20261024_203703_054385_sensors.json.gz`
- stage13_0085_20261024_203703_054385: open_sparse/straight/limited_visibility/clean,seed101;`results\data\stage13_0085_20261024_203703_054385_sensors.json.gz`
- stage13_0086_20261024_203703_054385: open_sparse/straight/limited_visibility/clean,seed102;`results\data\stage13_0086_20261024_203703_054385_sensors.json.gz`
- stage13_0087_20261024_203703_054385: open_sparse/straight/limited_visibility/clean,seed103;`results\data\stage13_0087_20261024_203703_054385_sensors.json.gz`
- stage13_0088_20261024_203703_054385: open_sparse/straight/limited_visibility/clean,seed104;`results\data\stage13_0088_20261024_203703_054385_sensors.json.gz`
- stage13_0089_20261024_203703_054385: open_sparse/straight/limited_visibility/clean,seed105;`results\data\stage13_0089_20261024_203703_054385_sensors.json.gz`
- stage13_0090_20261024_203703_054385: open_sparse/straight/temporary_missing/clean,seed101;`results\data\stage13_0090_20261024_203703_054385_sensors.json.gz`
- stage13_0091_20261024_203703_054385: open_sparse/straight/temporary_missing/clean,seed102;`results\data\stage13_0091_20261024_203703_054385_sensors.json.gz`
- stage13_0092_20261024_203703_054385: open_sparse/straight/temporary_missing/clean,seed103;`results\data\stage13_0092_20261024_203703_054385_sensors.json.gz`
- stage13_0093_20261024_203703_054385: open_sparse/straight/temporary_missing/clean,seed104;`results\data\stage13_0093_20261024_203703_054385_sensors.json.gz`
- stage13_0094_20261024_203703_054385: open_sparse/straight/temporary_missing/clean,seed105;`results\data\stage13_0094_20261024_203703_054385_sensors.json.gz`
- stage13_0095_20261024_203703_054385: open_sparse/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0095_20261024_203703_054385_sensors.json.gz`
- stage13_0096_20261024_203703_054385: open_sparse/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0096_20261024_203703_054385_sensors.json.gz`
- stage13_0097_20261024_203703_054385: open_sparse/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0097_20261024_203703_054385_sensors.json.gz`
- stage13_0098_20261024_203703_054385: open_sparse/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0098_20261024_203703_054385_sensors.json.gz`
- stage13_0099_20261024_203703_054385: open_sparse/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0099_20261024_203703_054385_sensors.json.gz`
- stage13_0100_20261024_203703_054385: open_sparse/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0100_20261024_203703_054385_sensors.json.gz`
- stage13_0101_20261024_203703_054385: open_sparse/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0101_20261024_203703_054385_sensors.json.gz`
- stage13_0102_20261024_203703_054385: open_sparse/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0102_20261024_203703_054385_sensors.json.gz`
- stage13_0103_20261024_203703_054385: open_sparse/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0103_20261024_203703_054385_sensors.json.gz`
- stage13_0104_20261024_203703_054385: open_sparse/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0104_20261024_203703_054385_sensors.json.gz`
- stage13_0105_20261024_203703_054385: open_sparse/straight/moderate/severe_combined,seed101;`results\data\stage13_0105_20261024_203703_054385_sensors.json.gz`
- stage13_0106_20261024_203703_054385: open_sparse/straight/moderate/severe_combined,seed102;`results\data\stage13_0106_20261024_203703_054385_sensors.json.gz`
- stage13_0107_20261024_203703_054385: open_sparse/straight/moderate/severe_combined,seed103;`results\data\stage13_0107_20261024_203703_054385_sensors.json.gz`
- stage13_0108_20261024_203703_054385: open_sparse/straight/moderate/severe_combined,seed104;`results\data\stage13_0108_20261024_203703_054385_sensors.json.gz`
- stage13_0109_20261024_203703_054385: open_sparse/straight/moderate/severe_combined,seed105;`results\data\stage13_0109_20261024_203703_054385_sensors.json.gz`
- stage13_0110_20261024_203703_054385: open_sparse/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0110_20261024_203703_054385_sensors.json.gz`
- stage13_0111_20261024_203703_054385: open_sparse/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0111_20261024_203703_054385_sensors.json.gz`
- stage13_0112_20261024_203703_054385: open_sparse/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0112_20261024_203703_054385_sensors.json.gz`
- stage13_0113_20261024_203703_054385: open_sparse/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0113_20261024_203703_054385_sensors.json.gz`
- stage13_0114_20261024_203703_054385: open_sparse/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0114_20261024_203703_054385_sensors.json.gz`
- stage13_0115_20261024_203703_054385: open_sparse/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0115_20261024_203703_054385_sensors.json.gz`
- stage13_0116_20261024_203703_054385: open_sparse/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0116_20261024_203703_054385_sensors.json.gz`
- stage13_0117_20261024_203703_054385: open_sparse/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0117_20261024_203703_054385_sensors.json.gz`
- stage13_0118_20261024_203703_054385: open_sparse/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0118_20261024_203703_054385_sensors.json.gz`
- stage13_0119_20261024_203703_054385: open_sparse/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0119_20261024_203703_054385_sensors.json.gz`
- stage13_0120_20261024_203703_054385: straight_corridor/straight/moderate/clean,seed101;`results\data\stage13_0120_20261024_203703_054385_sensors.json.gz`
- stage13_0121_20261024_203703_054385: straight_corridor/straight/moderate/clean,seed102;`results\data\stage13_0121_20261024_203703_054385_sensors.json.gz`
- stage13_0122_20261024_203703_054385: straight_corridor/straight/moderate/clean,seed103;`results\data\stage13_0122_20261024_203703_054385_sensors.json.gz`
- stage13_0123_20261024_203703_054385: straight_corridor/straight/moderate/clean,seed104;`results\data\stage13_0123_20261024_203703_054385_sensors.json.gz`
- stage13_0124_20261024_203703_054385: straight_corridor/straight/moderate/clean,seed105;`results\data\stage13_0124_20261024_203703_054385_sensors.json.gz`
- stage13_0125_20261024_203703_054385: straight_corridor/spin/moderate/clean,seed101;`results\data\stage13_0125_20261024_203703_054385_sensors.json.gz`
- stage13_0126_20261024_203703_054385: straight_corridor/spin/moderate/clean,seed102;`results\data\stage13_0126_20261024_203703_054385_sensors.json.gz`
- stage13_0127_20261024_203703_054385: straight_corridor/spin/moderate/clean,seed103;`results\data\stage13_0127_20261024_203703_054385_sensors.json.gz`
- stage13_0128_20261024_203703_054385: straight_corridor/spin/moderate/clean,seed104;`results\data\stage13_0128_20261024_203703_054385_sensors.json.gz`
- stage13_0129_20261024_203703_054385: straight_corridor/spin/moderate/clean,seed105;`results\data\stage13_0129_20261024_203703_054385_sensors.json.gz`
- stage13_0130_20261024_203703_054385: straight_corridor/circle/moderate/clean,seed101;`results\data\stage13_0130_20261024_203703_054385_sensors.json.gz`
- stage13_0131_20261024_203703_054385: straight_corridor/circle/moderate/clean,seed102;`results\data\stage13_0131_20261024_203703_054385_sensors.json.gz`
- stage13_0132_20261024_203703_054385: straight_corridor/circle/moderate/clean,seed103;`results\data\stage13_0132_20261024_203703_054385_sensors.json.gz`
- stage13_0133_20261024_203703_054385: straight_corridor/circle/moderate/clean,seed104;`results\data\stage13_0133_20261024_203703_054385_sensors.json.gz`
- stage13_0134_20261024_203703_054385: straight_corridor/circle/moderate/clean,seed105;`results\data\stage13_0134_20261024_203703_054385_sensors.json.gz`
- stage13_0135_20261024_203703_054385: straight_corridor/square/moderate/clean,seed101;`results\data\stage13_0135_20261024_203703_054385_sensors.json.gz`
- stage13_0136_20261024_203703_054385: straight_corridor/square/moderate/clean,seed102;`results\data\stage13_0136_20261024_203703_054385_sensors.json.gz`
- stage13_0137_20261024_203703_054385: straight_corridor/square/moderate/clean,seed103;`results\data\stage13_0137_20261024_203703_054385_sensors.json.gz`
- stage13_0138_20261024_203703_054385: straight_corridor/square/moderate/clean,seed104;`results\data\stage13_0138_20261024_203703_054385_sensors.json.gz`
- stage13_0139_20261024_203703_054385: straight_corridor/square/moderate/clean,seed105;`results\data\stage13_0139_20261024_203703_054385_sensors.json.gz`
- stage13_0140_20261024_203703_054385: straight_corridor/figure_eight/moderate/clean,seed101;`results\data\stage13_0140_20261024_203703_054385_sensors.json.gz`
- stage13_0141_20261024_203703_054385: straight_corridor/figure_eight/moderate/clean,seed102;`results\data\stage13_0141_20261024_203703_054385_sensors.json.gz`
- stage13_0142_20261024_203703_054385: straight_corridor/figure_eight/moderate/clean,seed103;`results\data\stage13_0142_20261024_203703_054385_sensors.json.gz`
- stage13_0143_20261024_203703_054385: straight_corridor/figure_eight/moderate/clean,seed104;`results\data\stage13_0143_20261024_203703_054385_sensors.json.gz`
- stage13_0144_20261024_203703_054385: straight_corridor/figure_eight/moderate/clean,seed105;`results\data\stage13_0144_20261024_203703_054385_sensors.json.gz`
- stage13_0145_20261024_203703_054385: straight_corridor/S_shape/moderate/clean,seed101;`results\data\stage13_0145_20261024_203703_054385_sensors.json.gz`
- stage13_0146_20261024_203703_054385: straight_corridor/S_shape/moderate/clean,seed102;`results\data\stage13_0146_20261024_203703_054385_sensors.json.gz`
- stage13_0147_20261024_203703_054385: straight_corridor/S_shape/moderate/clean,seed103;`results\data\stage13_0147_20261024_203703_054385_sensors.json.gz`
- stage13_0148_20261024_203703_054385: straight_corridor/S_shape/moderate/clean,seed104;`results\data\stage13_0148_20261024_203703_054385_sensors.json.gz`
- stage13_0149_20261024_203703_054385: straight_corridor/S_shape/moderate/clean,seed105;`results\data\stage13_0149_20261024_203703_054385_sensors.json.gz`
- stage13_0150_20261024_203703_054385: straight_corridor/zigzag/moderate/clean,seed101;`results\data\stage13_0150_20261024_203703_054385_sensors.json.gz`
- stage13_0151_20261024_203703_054385: straight_corridor/zigzag/moderate/clean,seed102;`results\data\stage13_0151_20261024_203703_054385_sensors.json.gz`
- stage13_0152_20261024_203703_054385: straight_corridor/zigzag/moderate/clean,seed103;`results\data\stage13_0152_20261024_203703_054385_sensors.json.gz`
- stage13_0153_20261024_203703_054385: straight_corridor/zigzag/moderate/clean,seed104;`results\data\stage13_0153_20261024_203703_054385_sensors.json.gz`
- stage13_0154_20261024_203703_054385: straight_corridor/zigzag/moderate/clean,seed105;`results\data\stage13_0154_20261024_203703_054385_sensors.json.gz`
- stage13_0155_20261024_203703_054385: straight_corridor/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0155_20261024_203703_054385_sensors.json.gz`
- stage13_0156_20261024_203703_054385: straight_corridor/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0156_20261024_203703_054385_sensors.json.gz`
- stage13_0157_20261024_203703_054385: straight_corridor/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0157_20261024_203703_054385_sensors.json.gz`
- stage13_0158_20261024_203703_054385: straight_corridor/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0158_20261024_203703_054385_sensors.json.gz`
- stage13_0159_20261024_203703_054385: straight_corridor/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0159_20261024_203703_054385_sensors.json.gz`
- stage13_0160_20261024_203703_054385: straight_corridor/repeated_turns/moderate/clean,seed101;`results\data\stage13_0160_20261024_203703_054385_sensors.json.gz`
- stage13_0161_20261024_203703_054385: straight_corridor/repeated_turns/moderate/clean,seed102;`results\data\stage13_0161_20261024_203703_054385_sensors.json.gz`
- stage13_0162_20261024_203703_054385: straight_corridor/repeated_turns/moderate/clean,seed103;`results\data\stage13_0162_20261024_203703_054385_sensors.json.gz`
- stage13_0163_20261024_203703_054385: straight_corridor/repeated_turns/moderate/clean,seed104;`results\data\stage13_0163_20261024_203703_054385_sensors.json.gz`
- stage13_0164_20261024_203703_054385: straight_corridor/repeated_turns/moderate/clean,seed105;`results\data\stage13_0164_20261024_203703_054385_sensors.json.gz`
- stage13_0165_20261024_203703_054385: straight_corridor/long_mixed/moderate/clean,seed101;`results\data\stage13_0165_20261024_203703_054385_sensors.json.gz`
- stage13_0166_20261024_203703_054385: straight_corridor/long_mixed/moderate/clean,seed102;`results\data\stage13_0166_20261024_203703_054385_sensors.json.gz`
- stage13_0167_20261024_203703_054385: straight_corridor/long_mixed/moderate/clean,seed103;`results\data\stage13_0167_20261024_203703_054385_sensors.json.gz`
- stage13_0168_20261024_203703_054385: straight_corridor/long_mixed/moderate/clean,seed104;`results\data\stage13_0168_20261024_203703_054385_sensors.json.gz`
- stage13_0169_20261024_203703_054385: straight_corridor/long_mixed/moderate/clean,seed105;`results\data\stage13_0169_20261024_203703_054385_sensors.json.gz`
- stage13_0170_20261024_203703_054385: straight_corridor/return_to_start/moderate/clean,seed101;`results\data\stage13_0170_20261024_203703_054385_sensors.json.gz`
- stage13_0171_20261024_203703_054385: straight_corridor/return_to_start/moderate/clean,seed102;`results\data\stage13_0171_20261024_203703_054385_sensors.json.gz`
- stage13_0172_20261024_203703_054385: straight_corridor/return_to_start/moderate/clean,seed103;`results\data\stage13_0172_20261024_203703_054385_sensors.json.gz`
- stage13_0173_20261024_203703_054385: straight_corridor/return_to_start/moderate/clean,seed104;`results\data\stage13_0173_20261024_203703_054385_sensors.json.gz`
- stage13_0174_20261024_203703_054385: straight_corridor/return_to_start/moderate/clean,seed105;`results\data\stage13_0174_20261024_203703_054385_sensors.json.gz`
- stage13_0175_20261024_203703_054385: straight_corridor/revisit/moderate/clean,seed101;`results\data\stage13_0175_20261024_203703_054385_sensors.json.gz`
- stage13_0176_20261024_203703_054385: straight_corridor/revisit/moderate/clean,seed102;`results\data\stage13_0176_20261024_203703_054385_sensors.json.gz`
- stage13_0177_20261024_203703_054385: straight_corridor/revisit/moderate/clean,seed103;`results\data\stage13_0177_20261024_203703_054385_sensors.json.gz`
- stage13_0178_20261024_203703_054385: straight_corridor/revisit/moderate/clean,seed104;`results\data\stage13_0178_20261024_203703_054385_sensors.json.gz`
- stage13_0179_20261024_203703_054385: straight_corridor/revisit/moderate/clean,seed105;`results\data\stage13_0179_20261024_203703_054385_sensors.json.gz`
- stage13_0180_20261024_203703_054385: straight_corridor/random_walk/moderate/clean,seed101;`results\data\stage13_0180_20261024_203703_054385_sensors.json.gz`
- stage13_0181_20261024_203703_054385: straight_corridor/random_walk/moderate/clean,seed102;`results\data\stage13_0181_20261024_203703_054385_sensors.json.gz`
- stage13_0182_20261024_203703_054385: straight_corridor/random_walk/moderate/clean,seed103;`results\data\stage13_0182_20261024_203703_054385_sensors.json.gz`
- stage13_0183_20261024_203703_054385: straight_corridor/random_walk/moderate/clean,seed104;`results\data\stage13_0183_20261024_203703_054385_sensors.json.gz`
- stage13_0184_20261024_203703_054385: straight_corridor/random_walk/moderate/clean,seed105;`results\data\stage13_0184_20261024_203703_054385_sensors.json.gz`
- stage13_0185_20261024_203703_054385: straight_corridor/straight/sparse/clean,seed101;`results\data\stage13_0185_20261024_203703_054385_sensors.json.gz`
- stage13_0186_20261024_203703_054385: straight_corridor/straight/sparse/clean,seed102;`results\data\stage13_0186_20261024_203703_054385_sensors.json.gz`
- stage13_0187_20261024_203703_054385: straight_corridor/straight/sparse/clean,seed103;`results\data\stage13_0187_20261024_203703_054385_sensors.json.gz`
- stage13_0188_20261024_203703_054385: straight_corridor/straight/sparse/clean,seed104;`results\data\stage13_0188_20261024_203703_054385_sensors.json.gz`
- stage13_0189_20261024_203703_054385: straight_corridor/straight/sparse/clean,seed105;`results\data\stage13_0189_20261024_203703_054385_sensors.json.gz`
- stage13_0190_20261024_203703_054385: straight_corridor/straight/dense/clean,seed101;`results\data\stage13_0190_20261024_203703_054385_sensors.json.gz`
- stage13_0191_20261024_203703_054385: straight_corridor/straight/dense/clean,seed102;`results\data\stage13_0191_20261024_203703_054385_sensors.json.gz`
- stage13_0192_20261024_203703_054385: straight_corridor/straight/dense/clean,seed103;`results\data\stage13_0192_20261024_203703_054385_sensors.json.gz`
- stage13_0193_20261024_203703_054385: straight_corridor/straight/dense/clean,seed104;`results\data\stage13_0193_20261024_203703_054385_sensors.json.gz`
- stage13_0194_20261024_203703_054385: straight_corridor/straight/dense/clean,seed105;`results\data\stage13_0194_20261024_203703_054385_sensors.json.gz`
- stage13_0195_20261024_203703_054385: straight_corridor/straight/asymmetric/clean,seed101;`results\data\stage13_0195_20261024_203703_054385_sensors.json.gz`
- stage13_0196_20261024_203703_054385: straight_corridor/straight/asymmetric/clean,seed102;`results\data\stage13_0196_20261024_203703_054385_sensors.json.gz`
- stage13_0197_20261024_203703_054385: straight_corridor/straight/asymmetric/clean,seed103;`results\data\stage13_0197_20261024_203703_054385_sensors.json.gz`
- stage13_0198_20261024_203703_054385: straight_corridor/straight/asymmetric/clean,seed104;`results\data\stage13_0198_20261024_203703_054385_sensors.json.gz`
- stage13_0199_20261024_203703_054385: straight_corridor/straight/asymmetric/clean,seed105;`results\data\stage13_0199_20261024_203703_054385_sensors.json.gz`
- stage13_0200_20261024_203703_054385: straight_corridor/straight/weak_repetitive/clean,seed101;`results\data\stage13_0200_20261024_203703_054385_sensors.json.gz`
- stage13_0201_20261024_203703_054385: straight_corridor/straight/weak_repetitive/clean,seed102;`results\data\stage13_0201_20261024_203703_054385_sensors.json.gz`
- stage13_0202_20261024_203703_054385: straight_corridor/straight/weak_repetitive/clean,seed103;`results\data\stage13_0202_20261024_203703_054385_sensors.json.gz`
- stage13_0203_20261024_203703_054385: straight_corridor/straight/weak_repetitive/clean,seed104;`results\data\stage13_0203_20261024_203703_054385_sensors.json.gz`
- stage13_0204_20261024_203703_054385: straight_corridor/straight/weak_repetitive/clean,seed105;`results\data\stage13_0204_20261024_203703_054385_sensors.json.gz`
- stage13_0205_20261024_203703_054385: straight_corridor/straight/limited_visibility/clean,seed101;`results\data\stage13_0205_20261024_203703_054385_sensors.json.gz`
- stage13_0206_20261024_203703_054385: straight_corridor/straight/limited_visibility/clean,seed102;`results\data\stage13_0206_20261024_203703_054385_sensors.json.gz`
- stage13_0207_20261024_203703_054385: straight_corridor/straight/limited_visibility/clean,seed103;`results\data\stage13_0207_20261024_203703_054385_sensors.json.gz`
- stage13_0208_20261024_203703_054385: straight_corridor/straight/limited_visibility/clean,seed104;`results\data\stage13_0208_20261024_203703_054385_sensors.json.gz`
- stage13_0209_20261024_203703_054385: straight_corridor/straight/limited_visibility/clean,seed105;`results\data\stage13_0209_20261024_203703_054385_sensors.json.gz`
- stage13_0210_20261024_203703_054385: straight_corridor/straight/temporary_missing/clean,seed101;`results\data\stage13_0210_20261024_203703_054385_sensors.json.gz`
- stage13_0211_20261024_203703_054385: straight_corridor/straight/temporary_missing/clean,seed102;`results\data\stage13_0211_20261024_203703_054385_sensors.json.gz`
- stage13_0212_20261024_203703_054385: straight_corridor/straight/temporary_missing/clean,seed103;`results\data\stage13_0212_20261024_203703_054385_sensors.json.gz`
- stage13_0213_20261024_203703_054385: straight_corridor/straight/temporary_missing/clean,seed104;`results\data\stage13_0213_20261024_203703_054385_sensors.json.gz`
- stage13_0214_20261024_203703_054385: straight_corridor/straight/temporary_missing/clean,seed105;`results\data\stage13_0214_20261024_203703_054385_sensors.json.gz`
- stage13_0215_20261024_203703_054385: straight_corridor/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0215_20261024_203703_054385_sensors.json.gz`
- stage13_0216_20261024_203703_054385: straight_corridor/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0216_20261024_203703_054385_sensors.json.gz`
- stage13_0217_20261024_203703_054385: straight_corridor/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0217_20261024_203703_054385_sensors.json.gz`
- stage13_0218_20261024_203703_054385: straight_corridor/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0218_20261024_203703_054385_sensors.json.gz`
- stage13_0219_20261024_203703_054385: straight_corridor/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0219_20261024_203703_054385_sensors.json.gz`
- stage13_0220_20261024_203703_054385: straight_corridor/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0220_20261024_203703_054385_sensors.json.gz`
- stage13_0221_20261024_203703_054385: straight_corridor/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0221_20261024_203703_054385_sensors.json.gz`
- stage13_0222_20261024_203703_054385: straight_corridor/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0222_20261024_203703_054385_sensors.json.gz`
- stage13_0223_20261024_203703_054385: straight_corridor/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0223_20261024_203703_054385_sensors.json.gz`
- stage13_0224_20261024_203703_054385: straight_corridor/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0224_20261024_203703_054385_sensors.json.gz`
- stage13_0225_20261024_203703_054385: straight_corridor/straight/moderate/severe_combined,seed101;`results\data\stage13_0225_20261024_203703_054385_sensors.json.gz`
- stage13_0226_20261024_203703_054385: straight_corridor/straight/moderate/severe_combined,seed102;`results\data\stage13_0226_20261024_203703_054385_sensors.json.gz`
- stage13_0227_20261024_203703_054385: straight_corridor/straight/moderate/severe_combined,seed103;`results\data\stage13_0227_20261024_203703_054385_sensors.json.gz`
- stage13_0228_20261024_203703_054385: straight_corridor/straight/moderate/severe_combined,seed104;`results\data\stage13_0228_20261024_203703_054385_sensors.json.gz`
- stage13_0229_20261024_203703_054385: straight_corridor/straight/moderate/severe_combined,seed105;`results\data\stage13_0229_20261024_203703_054385_sensors.json.gz`
- stage13_0230_20261024_203703_054385: straight_corridor/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0230_20261024_203703_054385_sensors.json.gz`
- stage13_0231_20261024_203703_054385: straight_corridor/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0231_20261024_203703_054385_sensors.json.gz`
- stage13_0232_20261024_203703_054385: straight_corridor/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0232_20261024_203703_054385_sensors.json.gz`
- stage13_0233_20261024_203703_054385: straight_corridor/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0233_20261024_203703_054385_sensors.json.gz`
- stage13_0234_20261024_203703_054385: straight_corridor/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0234_20261024_203703_054385_sensors.json.gz`
- stage13_0235_20261024_203703_054385: straight_corridor/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0235_20261024_203703_054385_sensors.json.gz`
- stage13_0236_20261024_203703_054385: straight_corridor/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0236_20261024_203703_054385_sensors.json.gz`
- stage13_0237_20261024_203703_054385: straight_corridor/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0237_20261024_203703_054385_sensors.json.gz`
- stage13_0238_20261024_203703_054385: straight_corridor/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0238_20261024_203703_054385_sensors.json.gz`
- stage13_0239_20261024_203703_054385: straight_corridor/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0239_20261024_203703_054385_sensors.json.gz`
- stage13_0240_20261024_203703_054385: narrow_corridor/straight/moderate/clean,seed101;`results\data\stage13_0240_20261024_203703_054385_sensors.json.gz`
- stage13_0241_20261024_203703_054385: narrow_corridor/straight/moderate/clean,seed102;`results\data\stage13_0241_20261024_203703_054385_sensors.json.gz`
- stage13_0242_20261024_203703_054385: narrow_corridor/straight/moderate/clean,seed103;`results\data\stage13_0242_20261024_203703_054385_sensors.json.gz`
- stage13_0243_20261024_203703_054385: narrow_corridor/straight/moderate/clean,seed104;`results\data\stage13_0243_20261024_203703_054385_sensors.json.gz`
- stage13_0244_20261024_203703_054385: narrow_corridor/straight/moderate/clean,seed105;`results\data\stage13_0244_20261024_203703_054385_sensors.json.gz`
- stage13_0245_20261024_203703_054385: narrow_corridor/spin/moderate/clean,seed101;`results\data\stage13_0245_20261024_203703_054385_sensors.json.gz`
- stage13_0246_20261024_203703_054385: narrow_corridor/spin/moderate/clean,seed102;`results\data\stage13_0246_20261024_203703_054385_sensors.json.gz`
- stage13_0247_20261024_203703_054385: narrow_corridor/spin/moderate/clean,seed103;`results\data\stage13_0247_20261024_203703_054385_sensors.json.gz`
- stage13_0248_20261024_203703_054385: narrow_corridor/spin/moderate/clean,seed104;`results\data\stage13_0248_20261024_203703_054385_sensors.json.gz`
- stage13_0249_20261024_203703_054385: narrow_corridor/spin/moderate/clean,seed105;`results\data\stage13_0249_20261024_203703_054385_sensors.json.gz`
- stage13_0250_20261024_203703_054385: narrow_corridor/circle/moderate/clean,seed101;`results\data\stage13_0250_20261024_203703_054385_sensors.json.gz`
- stage13_0251_20261024_203703_054385: narrow_corridor/circle/moderate/clean,seed102;`results\data\stage13_0251_20261024_203703_054385_sensors.json.gz`
- stage13_0252_20261024_203703_054385: narrow_corridor/circle/moderate/clean,seed103;`results\data\stage13_0252_20261024_203703_054385_sensors.json.gz`
- stage13_0253_20261024_203703_054385: narrow_corridor/circle/moderate/clean,seed104;`results\data\stage13_0253_20261024_203703_054385_sensors.json.gz`
- stage13_0254_20261024_203703_054385: narrow_corridor/circle/moderate/clean,seed105;`results\data\stage13_0254_20261024_203703_054385_sensors.json.gz`
- stage13_0255_20261024_203703_054385: narrow_corridor/square/moderate/clean,seed101;`results\data\stage13_0255_20261024_203703_054385_sensors.json.gz`
- stage13_0256_20261024_203703_054385: narrow_corridor/square/moderate/clean,seed102;`results\data\stage13_0256_20261024_203703_054385_sensors.json.gz`
- stage13_0257_20261024_203703_054385: narrow_corridor/square/moderate/clean,seed103;`results\data\stage13_0257_20261024_203703_054385_sensors.json.gz`
- stage13_0258_20261024_203703_054385: narrow_corridor/square/moderate/clean,seed104;`results\data\stage13_0258_20261024_203703_054385_sensors.json.gz`
- stage13_0259_20261024_203703_054385: narrow_corridor/square/moderate/clean,seed105;`results\data\stage13_0259_20261024_203703_054385_sensors.json.gz`
- stage13_0260_20261024_203703_054385: narrow_corridor/figure_eight/moderate/clean,seed101;`results\data\stage13_0260_20261024_203703_054385_sensors.json.gz`
- stage13_0261_20261024_203703_054385: narrow_corridor/figure_eight/moderate/clean,seed102;`results\data\stage13_0261_20261024_203703_054385_sensors.json.gz`
- stage13_0262_20261024_203703_054385: narrow_corridor/figure_eight/moderate/clean,seed103;`results\data\stage13_0262_20261024_203703_054385_sensors.json.gz`
- stage13_0263_20261024_203703_054385: narrow_corridor/figure_eight/moderate/clean,seed104;`results\data\stage13_0263_20261024_203703_054385_sensors.json.gz`
- stage13_0264_20261024_203703_054385: narrow_corridor/figure_eight/moderate/clean,seed105;`results\data\stage13_0264_20261024_203703_054385_sensors.json.gz`
- stage13_0265_20261024_203703_054385: narrow_corridor/S_shape/moderate/clean,seed101;`results\data\stage13_0265_20261024_203703_054385_sensors.json.gz`
- stage13_0266_20261024_203703_054385: narrow_corridor/S_shape/moderate/clean,seed102;`results\data\stage13_0266_20261024_203703_054385_sensors.json.gz`
- stage13_0267_20261024_203703_054385: narrow_corridor/S_shape/moderate/clean,seed103;`results\data\stage13_0267_20261024_203703_054385_sensors.json.gz`
- stage13_0268_20261024_203703_054385: narrow_corridor/S_shape/moderate/clean,seed104;`results\data\stage13_0268_20261024_203703_054385_sensors.json.gz`
- stage13_0269_20261024_203703_054385: narrow_corridor/S_shape/moderate/clean,seed105;`results\data\stage13_0269_20261024_203703_054385_sensors.json.gz`
- stage13_0270_20261024_203703_054385: narrow_corridor/zigzag/moderate/clean,seed101;`results\data\stage13_0270_20261024_203703_054385_sensors.json.gz`
- stage13_0271_20261024_203703_054385: narrow_corridor/zigzag/moderate/clean,seed102;`results\data\stage13_0271_20261024_203703_054385_sensors.json.gz`
- stage13_0272_20261024_203703_054385: narrow_corridor/zigzag/moderate/clean,seed103;`results\data\stage13_0272_20261024_203703_054385_sensors.json.gz`
- stage13_0273_20261024_203703_054385: narrow_corridor/zigzag/moderate/clean,seed104;`results\data\stage13_0273_20261024_203703_054385_sensors.json.gz`
- stage13_0274_20261024_203703_054385: narrow_corridor/zigzag/moderate/clean,seed105;`results\data\stage13_0274_20261024_203703_054385_sensors.json.gz`
- stage13_0275_20261024_203703_054385: narrow_corridor/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0275_20261024_203703_054385_sensors.json.gz`
- stage13_0276_20261024_203703_054385: narrow_corridor/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0276_20261024_203703_054385_sensors.json.gz`
- stage13_0277_20261024_203703_054385: narrow_corridor/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0277_20261024_203703_054385_sensors.json.gz`
- stage13_0278_20261024_203703_054385: narrow_corridor/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0278_20261024_203703_054385_sensors.json.gz`
- stage13_0279_20261024_203703_054385: narrow_corridor/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0279_20261024_203703_054385_sensors.json.gz`
- stage13_0280_20261024_203703_054385: narrow_corridor/repeated_turns/moderate/clean,seed101;`results\data\stage13_0280_20261024_203703_054385_sensors.json.gz`
- stage13_0281_20261024_203703_054385: narrow_corridor/repeated_turns/moderate/clean,seed102;`results\data\stage13_0281_20261024_203703_054385_sensors.json.gz`
- stage13_0282_20261024_203703_054385: narrow_corridor/repeated_turns/moderate/clean,seed103;`results\data\stage13_0282_20261024_203703_054385_sensors.json.gz`
- stage13_0283_20261024_203703_054385: narrow_corridor/repeated_turns/moderate/clean,seed104;`results\data\stage13_0283_20261024_203703_054385_sensors.json.gz`
- stage13_0284_20261024_203703_054385: narrow_corridor/repeated_turns/moderate/clean,seed105;`results\data\stage13_0284_20261024_203703_054385_sensors.json.gz`
- stage13_0285_20261024_203703_054385: narrow_corridor/long_mixed/moderate/clean,seed101;`results\data\stage13_0285_20261024_203703_054385_sensors.json.gz`
- stage13_0286_20261024_203703_054385: narrow_corridor/long_mixed/moderate/clean,seed102;`results\data\stage13_0286_20261024_203703_054385_sensors.json.gz`
- stage13_0287_20261024_203703_054385: narrow_corridor/long_mixed/moderate/clean,seed103;`results\data\stage13_0287_20261024_203703_054385_sensors.json.gz`
- stage13_0288_20261024_203703_054385: narrow_corridor/long_mixed/moderate/clean,seed104;`results\data\stage13_0288_20261024_203703_054385_sensors.json.gz`
- stage13_0289_20261024_203703_054385: narrow_corridor/long_mixed/moderate/clean,seed105;`results\data\stage13_0289_20261024_203703_054385_sensors.json.gz`
- stage13_0290_20261024_203703_054385: narrow_corridor/return_to_start/moderate/clean,seed101;`results\data\stage13_0290_20261024_203703_054385_sensors.json.gz`
- stage13_0291_20261024_203703_054385: narrow_corridor/return_to_start/moderate/clean,seed102;`results\data\stage13_0291_20261024_203703_054385_sensors.json.gz`
- stage13_0292_20261024_203703_054385: narrow_corridor/return_to_start/moderate/clean,seed103;`results\data\stage13_0292_20261024_203703_054385_sensors.json.gz`
- stage13_0293_20261024_203703_054385: narrow_corridor/return_to_start/moderate/clean,seed104;`results\data\stage13_0293_20261024_203703_054385_sensors.json.gz`
- stage13_0294_20261024_203703_054385: narrow_corridor/return_to_start/moderate/clean,seed105;`results\data\stage13_0294_20261024_203703_054385_sensors.json.gz`
- stage13_0295_20261024_203703_054385: narrow_corridor/revisit/moderate/clean,seed101;`results\data\stage13_0295_20261024_203703_054385_sensors.json.gz`
- stage13_0296_20261024_203703_054385: narrow_corridor/revisit/moderate/clean,seed102;`results\data\stage13_0296_20261024_203703_054385_sensors.json.gz`
- stage13_0297_20261024_203703_054385: narrow_corridor/revisit/moderate/clean,seed103;`results\data\stage13_0297_20261024_203703_054385_sensors.json.gz`
- stage13_0298_20261024_203703_054385: narrow_corridor/revisit/moderate/clean,seed104;`results\data\stage13_0298_20261024_203703_054385_sensors.json.gz`
- stage13_0299_20261024_203703_054385: narrow_corridor/revisit/moderate/clean,seed105;`results\data\stage13_0299_20261024_203703_054385_sensors.json.gz`
- stage13_0300_20261024_203703_054385: narrow_corridor/random_walk/moderate/clean,seed101;`results\data\stage13_0300_20261024_203703_054385_sensors.json.gz`
- stage13_0301_20261024_203703_054385: narrow_corridor/random_walk/moderate/clean,seed102;`results\data\stage13_0301_20261024_203703_054385_sensors.json.gz`
- stage13_0302_20261024_203703_054385: narrow_corridor/random_walk/moderate/clean,seed103;`results\data\stage13_0302_20261024_203703_054385_sensors.json.gz`
- stage13_0303_20261024_203703_054385: narrow_corridor/random_walk/moderate/clean,seed104;`results\data\stage13_0303_20261024_203703_054385_sensors.json.gz`
- stage13_0304_20261024_203703_054385: narrow_corridor/random_walk/moderate/clean,seed105;`results\data\stage13_0304_20261024_203703_054385_sensors.json.gz`
- stage13_0305_20261024_203703_054385: narrow_corridor/straight/sparse/clean,seed101;`results\data\stage13_0305_20261024_203703_054385_sensors.json.gz`
- stage13_0306_20261024_203703_054385: narrow_corridor/straight/sparse/clean,seed102;`results\data\stage13_0306_20261024_203703_054385_sensors.json.gz`
- stage13_0307_20261024_203703_054385: narrow_corridor/straight/sparse/clean,seed103;`results\data\stage13_0307_20261024_203703_054385_sensors.json.gz`
- stage13_0308_20261024_203703_054385: narrow_corridor/straight/sparse/clean,seed104;`results\data\stage13_0308_20261024_203703_054385_sensors.json.gz`
- stage13_0309_20261024_203703_054385: narrow_corridor/straight/sparse/clean,seed105;`results\data\stage13_0309_20261024_203703_054385_sensors.json.gz`
- stage13_0310_20261024_203703_054385: narrow_corridor/straight/dense/clean,seed101;`results\data\stage13_0310_20261024_203703_054385_sensors.json.gz`
- stage13_0311_20261024_203703_054385: narrow_corridor/straight/dense/clean,seed102;`results\data\stage13_0311_20261024_203703_054385_sensors.json.gz`
- stage13_0312_20261024_203703_054385: narrow_corridor/straight/dense/clean,seed103;`results\data\stage13_0312_20261024_203703_054385_sensors.json.gz`
- stage13_0313_20261024_203703_054385: narrow_corridor/straight/dense/clean,seed104;`results\data\stage13_0313_20261024_203703_054385_sensors.json.gz`
- stage13_0314_20261024_203703_054385: narrow_corridor/straight/dense/clean,seed105;`results\data\stage13_0314_20261024_203703_054385_sensors.json.gz`
- stage13_0315_20261024_203703_054385: narrow_corridor/straight/asymmetric/clean,seed101;`results\data\stage13_0315_20261024_203703_054385_sensors.json.gz`
- stage13_0316_20261024_203703_054385: narrow_corridor/straight/asymmetric/clean,seed102;`results\data\stage13_0316_20261024_203703_054385_sensors.json.gz`
- stage13_0317_20261024_203703_054385: narrow_corridor/straight/asymmetric/clean,seed103;`results\data\stage13_0317_20261024_203703_054385_sensors.json.gz`
- stage13_0318_20261024_203703_054385: narrow_corridor/straight/asymmetric/clean,seed104;`results\data\stage13_0318_20261024_203703_054385_sensors.json.gz`
- stage13_0319_20261024_203703_054385: narrow_corridor/straight/asymmetric/clean,seed105;`results\data\stage13_0319_20261024_203703_054385_sensors.json.gz`
- stage13_0320_20261024_203703_054385: narrow_corridor/straight/weak_repetitive/clean,seed101;`results\data\stage13_0320_20261024_203703_054385_sensors.json.gz`
- stage13_0321_20261024_203703_054385: narrow_corridor/straight/weak_repetitive/clean,seed102;`results\data\stage13_0321_20261024_203703_054385_sensors.json.gz`
- stage13_0322_20261024_203703_054385: narrow_corridor/straight/weak_repetitive/clean,seed103;`results\data\stage13_0322_20261024_203703_054385_sensors.json.gz`
- stage13_0323_20261024_203703_054385: narrow_corridor/straight/weak_repetitive/clean,seed104;`results\data\stage13_0323_20261024_203703_054385_sensors.json.gz`
- stage13_0324_20261024_203703_054385: narrow_corridor/straight/weak_repetitive/clean,seed105;`results\data\stage13_0324_20261024_203703_054385_sensors.json.gz`
- stage13_0325_20261024_203703_054385: narrow_corridor/straight/limited_visibility/clean,seed101;`results\data\stage13_0325_20261024_203703_054385_sensors.json.gz`
- stage13_0326_20261024_203703_054385: narrow_corridor/straight/limited_visibility/clean,seed102;`results\data\stage13_0326_20261024_203703_054385_sensors.json.gz`
- stage13_0327_20261024_203703_054385: narrow_corridor/straight/limited_visibility/clean,seed103;`results\data\stage13_0327_20261024_203703_054385_sensors.json.gz`
- stage13_0328_20261024_203703_054385: narrow_corridor/straight/limited_visibility/clean,seed104;`results\data\stage13_0328_20261024_203703_054385_sensors.json.gz`
- stage13_0329_20261024_203703_054385: narrow_corridor/straight/limited_visibility/clean,seed105;`results\data\stage13_0329_20261024_203703_054385_sensors.json.gz`
- stage13_0330_20261024_203703_054385: narrow_corridor/straight/temporary_missing/clean,seed101;`results\data\stage13_0330_20261024_203703_054385_sensors.json.gz`
- stage13_0331_20261024_203703_054385: narrow_corridor/straight/temporary_missing/clean,seed102;`results\data\stage13_0331_20261024_203703_054385_sensors.json.gz`
- stage13_0332_20261024_203703_054385: narrow_corridor/straight/temporary_missing/clean,seed103;`results\data\stage13_0332_20261024_203703_054385_sensors.json.gz`
- stage13_0333_20261024_203703_054385: narrow_corridor/straight/temporary_missing/clean,seed104;`results\data\stage13_0333_20261024_203703_054385_sensors.json.gz`
- stage13_0334_20261024_203703_054385: narrow_corridor/straight/temporary_missing/clean,seed105;`results\data\stage13_0334_20261024_203703_054385_sensors.json.gz`
- stage13_0335_20261024_203703_054385: narrow_corridor/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0335_20261024_203703_054385_sensors.json.gz`
- stage13_0336_20261024_203703_054385: narrow_corridor/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0336_20261024_203703_054385_sensors.json.gz`
- stage13_0337_20261024_203703_054385: narrow_corridor/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0337_20261024_203703_054385_sensors.json.gz`
- stage13_0338_20261024_203703_054385: narrow_corridor/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0338_20261024_203703_054385_sensors.json.gz`
- stage13_0339_20261024_203703_054385: narrow_corridor/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0339_20261024_203703_054385_sensors.json.gz`
- stage13_0340_20261024_203703_054385: narrow_corridor/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0340_20261024_203703_054385_sensors.json.gz`
- stage13_0341_20261024_203703_054385: narrow_corridor/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0341_20261024_203703_054385_sensors.json.gz`
- stage13_0342_20261024_203703_054385: narrow_corridor/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0342_20261024_203703_054385_sensors.json.gz`
- stage13_0343_20261024_203703_054385: narrow_corridor/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0343_20261024_203703_054385_sensors.json.gz`
- stage13_0344_20261024_203703_054385: narrow_corridor/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0344_20261024_203703_054385_sensors.json.gz`
- stage13_0345_20261024_203703_054385: narrow_corridor/straight/moderate/severe_combined,seed101;`results\data\stage13_0345_20261024_203703_054385_sensors.json.gz`
- stage13_0346_20261024_203703_054385: narrow_corridor/straight/moderate/severe_combined,seed102;`results\data\stage13_0346_20261024_203703_054385_sensors.json.gz`
- stage13_0347_20261024_203703_054385: narrow_corridor/straight/moderate/severe_combined,seed103;`results\data\stage13_0347_20261024_203703_054385_sensors.json.gz`
- stage13_0348_20261024_203703_054385: narrow_corridor/straight/moderate/severe_combined,seed104;`results\data\stage13_0348_20261024_203703_054385_sensors.json.gz`
- stage13_0349_20261024_203703_054385: narrow_corridor/straight/moderate/severe_combined,seed105;`results\data\stage13_0349_20261024_203703_054385_sensors.json.gz`
- stage13_0350_20261024_203703_054385: narrow_corridor/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0350_20261024_203703_054385_sensors.json.gz`
- stage13_0351_20261024_203703_054385: narrow_corridor/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0351_20261024_203703_054385_sensors.json.gz`
- stage13_0352_20261024_203703_054385: narrow_corridor/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0352_20261024_203703_054385_sensors.json.gz`
- stage13_0353_20261024_203703_054385: narrow_corridor/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0353_20261024_203703_054385_sensors.json.gz`
- stage13_0354_20261024_203703_054385: narrow_corridor/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0354_20261024_203703_054385_sensors.json.gz`
- stage13_0355_20261024_203703_054385: narrow_corridor/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0355_20261024_203703_054385_sensors.json.gz`
- stage13_0356_20261024_203703_054385: narrow_corridor/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0356_20261024_203703_054385_sensors.json.gz`
- stage13_0357_20261024_203703_054385: narrow_corridor/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0357_20261024_203703_054385_sensors.json.gz`
- stage13_0358_20261024_203703_054385: narrow_corridor/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0358_20261024_203703_054385_sensors.json.gz`
- stage13_0359_20261024_203703_054385: narrow_corridor/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0359_20261024_203703_054385_sensors.json.gz`
- stage13_0360_20261024_203703_054385: L_corridor/straight/moderate/clean,seed101;`results\data\stage13_0360_20261024_203703_054385_sensors.json.gz`
- stage13_0361_20261024_203703_054385: L_corridor/straight/moderate/clean,seed102;`results\data\stage13_0361_20261024_203703_054385_sensors.json.gz`
- stage13_0362_20261024_203703_054385: L_corridor/straight/moderate/clean,seed103;`results\data\stage13_0362_20261024_203703_054385_sensors.json.gz`
- stage13_0363_20261024_203703_054385: L_corridor/straight/moderate/clean,seed104;`results\data\stage13_0363_20261024_203703_054385_sensors.json.gz`
- stage13_0364_20261024_203703_054385: L_corridor/straight/moderate/clean,seed105;`results\data\stage13_0364_20261024_203703_054385_sensors.json.gz`
- stage13_0365_20261024_203703_054385: L_corridor/spin/moderate/clean,seed101;`results\data\stage13_0365_20261024_203703_054385_sensors.json.gz`
- stage13_0366_20261024_203703_054385: L_corridor/spin/moderate/clean,seed102;`results\data\stage13_0366_20261024_203703_054385_sensors.json.gz`
- stage13_0367_20261024_203703_054385: L_corridor/spin/moderate/clean,seed103;`results\data\stage13_0367_20261024_203703_054385_sensors.json.gz`
- stage13_0368_20261024_203703_054385: L_corridor/spin/moderate/clean,seed104;`results\data\stage13_0368_20261024_203703_054385_sensors.json.gz`
- stage13_0369_20261024_203703_054385: L_corridor/spin/moderate/clean,seed105;`results\data\stage13_0369_20261024_203703_054385_sensors.json.gz`
- stage13_0370_20261024_203703_054385: L_corridor/circle/moderate/clean,seed101;`results\data\stage13_0370_20261024_203703_054385_sensors.json.gz`
- stage13_0371_20261024_203703_054385: L_corridor/circle/moderate/clean,seed102;`results\data\stage13_0371_20261024_203703_054385_sensors.json.gz`
- stage13_0372_20261024_203703_054385: L_corridor/circle/moderate/clean,seed103;`results\data\stage13_0372_20261024_203703_054385_sensors.json.gz`
- stage13_0373_20261024_203703_054385: L_corridor/circle/moderate/clean,seed104;`results\data\stage13_0373_20261024_203703_054385_sensors.json.gz`
- stage13_0374_20261024_203703_054385: L_corridor/circle/moderate/clean,seed105;`results\data\stage13_0374_20261024_203703_054385_sensors.json.gz`
- stage13_0375_20261024_203703_054385: L_corridor/square/moderate/clean,seed101;`results\data\stage13_0375_20261024_203703_054385_sensors.json.gz`
- stage13_0376_20261024_203703_054385: L_corridor/square/moderate/clean,seed102;`results\data\stage13_0376_20261024_203703_054385_sensors.json.gz`
- stage13_0377_20261024_203703_054385: L_corridor/square/moderate/clean,seed103;`results\data\stage13_0377_20261024_203703_054385_sensors.json.gz`
- stage13_0378_20261024_203703_054385: L_corridor/square/moderate/clean,seed104;`results\data\stage13_0378_20261024_203703_054385_sensors.json.gz`
- stage13_0379_20261024_203703_054385: L_corridor/square/moderate/clean,seed105;`results\data\stage13_0379_20261024_203703_054385_sensors.json.gz`
- stage13_0380_20261024_203703_054385: L_corridor/figure_eight/moderate/clean,seed101;`results\data\stage13_0380_20261024_203703_054385_sensors.json.gz`
- stage13_0381_20261024_203703_054385: L_corridor/figure_eight/moderate/clean,seed102;`results\data\stage13_0381_20261024_203703_054385_sensors.json.gz`
- stage13_0382_20261024_203703_054385: L_corridor/figure_eight/moderate/clean,seed103;`results\data\stage13_0382_20261024_203703_054385_sensors.json.gz`
- stage13_0383_20261024_203703_054385: L_corridor/figure_eight/moderate/clean,seed104;`results\data\stage13_0383_20261024_203703_054385_sensors.json.gz`
- stage13_0384_20261024_203703_054385: L_corridor/figure_eight/moderate/clean,seed105;`results\data\stage13_0384_20261024_203703_054385_sensors.json.gz`
- stage13_0385_20261024_203703_054385: L_corridor/S_shape/moderate/clean,seed101;`results\data\stage13_0385_20261024_203703_054385_sensors.json.gz`
- stage13_0386_20261024_203703_054385: L_corridor/S_shape/moderate/clean,seed102;`results\data\stage13_0386_20261024_203703_054385_sensors.json.gz`
- stage13_0387_20261024_203703_054385: L_corridor/S_shape/moderate/clean,seed103;`results\data\stage13_0387_20261024_203703_054385_sensors.json.gz`
- stage13_0388_20261024_203703_054385: L_corridor/S_shape/moderate/clean,seed104;`results\data\stage13_0388_20261024_203703_054385_sensors.json.gz`
- stage13_0389_20261024_203703_054385: L_corridor/S_shape/moderate/clean,seed105;`results\data\stage13_0389_20261024_203703_054385_sensors.json.gz`
- stage13_0390_20261024_203703_054385: L_corridor/zigzag/moderate/clean,seed101;`results\data\stage13_0390_20261024_203703_054385_sensors.json.gz`
- stage13_0391_20261024_203703_054385: L_corridor/zigzag/moderate/clean,seed102;`results\data\stage13_0391_20261024_203703_054385_sensors.json.gz`
- stage13_0392_20261024_203703_054385: L_corridor/zigzag/moderate/clean,seed103;`results\data\stage13_0392_20261024_203703_054385_sensors.json.gz`
- stage13_0393_20261024_203703_054385: L_corridor/zigzag/moderate/clean,seed104;`results\data\stage13_0393_20261024_203703_054385_sensors.json.gz`
- stage13_0394_20261024_203703_054385: L_corridor/zigzag/moderate/clean,seed105;`results\data\stage13_0394_20261024_203703_054385_sensors.json.gz`
- stage13_0395_20261024_203703_054385: L_corridor/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0395_20261024_203703_054385_sensors.json.gz`
- stage13_0396_20261024_203703_054385: L_corridor/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0396_20261024_203703_054385_sensors.json.gz`
- stage13_0397_20261024_203703_054385: L_corridor/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0397_20261024_203703_054385_sensors.json.gz`
- stage13_0398_20261024_203703_054385: L_corridor/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0398_20261024_203703_054385_sensors.json.gz`
- stage13_0399_20261024_203703_054385: L_corridor/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0399_20261024_203703_054385_sensors.json.gz`
- stage13_0400_20261024_203703_054385: L_corridor/repeated_turns/moderate/clean,seed101;`results\data\stage13_0400_20261024_203703_054385_sensors.json.gz`
- stage13_0401_20261024_203703_054385: L_corridor/repeated_turns/moderate/clean,seed102;`results\data\stage13_0401_20261024_203703_054385_sensors.json.gz`
- stage13_0402_20261024_203703_054385: L_corridor/repeated_turns/moderate/clean,seed103;`results\data\stage13_0402_20261024_203703_054385_sensors.json.gz`
- stage13_0403_20261024_203703_054385: L_corridor/repeated_turns/moderate/clean,seed104;`results\data\stage13_0403_20261024_203703_054385_sensors.json.gz`
- stage13_0404_20261024_203703_054385: L_corridor/repeated_turns/moderate/clean,seed105;`results\data\stage13_0404_20261024_203703_054385_sensors.json.gz`
- stage13_0405_20261024_203703_054385: L_corridor/long_mixed/moderate/clean,seed101;`results\data\stage13_0405_20261024_203703_054385_sensors.json.gz`
- stage13_0406_20261024_203703_054385: L_corridor/long_mixed/moderate/clean,seed102;`results\data\stage13_0406_20261024_203703_054385_sensors.json.gz`
- stage13_0407_20261024_203703_054385: L_corridor/long_mixed/moderate/clean,seed103;`results\data\stage13_0407_20261024_203703_054385_sensors.json.gz`
- stage13_0408_20261024_203703_054385: L_corridor/long_mixed/moderate/clean,seed104;`results\data\stage13_0408_20261024_203703_054385_sensors.json.gz`
- stage13_0409_20261024_203703_054385: L_corridor/long_mixed/moderate/clean,seed105;`results\data\stage13_0409_20261024_203703_054385_sensors.json.gz`
- stage13_0410_20261024_203703_054385: L_corridor/return_to_start/moderate/clean,seed101;`results\data\stage13_0410_20261024_203703_054385_sensors.json.gz`
- stage13_0411_20261024_203703_054385: L_corridor/return_to_start/moderate/clean,seed102;`results\data\stage13_0411_20261024_203703_054385_sensors.json.gz`
- stage13_0412_20261024_203703_054385: L_corridor/return_to_start/moderate/clean,seed103;`results\data\stage13_0412_20261024_203703_054385_sensors.json.gz`
- stage13_0413_20261024_203703_054385: L_corridor/return_to_start/moderate/clean,seed104;`results\data\stage13_0413_20261024_203703_054385_sensors.json.gz`
- stage13_0414_20261024_203703_054385: L_corridor/return_to_start/moderate/clean,seed105;`results\data\stage13_0414_20261024_203703_054385_sensors.json.gz`
- stage13_0415_20261024_203703_054385: L_corridor/revisit/moderate/clean,seed101;`results\data\stage13_0415_20261024_203703_054385_sensors.json.gz`
- stage13_0416_20261024_203703_054385: L_corridor/revisit/moderate/clean,seed102;`results\data\stage13_0416_20261024_203703_054385_sensors.json.gz`
- stage13_0417_20261024_203703_054385: L_corridor/revisit/moderate/clean,seed103;`results\data\stage13_0417_20261024_203703_054385_sensors.json.gz`
- stage13_0418_20261024_203703_054385: L_corridor/revisit/moderate/clean,seed104;`results\data\stage13_0418_20261024_203703_054385_sensors.json.gz`
- stage13_0419_20261024_203703_054385: L_corridor/revisit/moderate/clean,seed105;`results\data\stage13_0419_20261024_203703_054385_sensors.json.gz`
- stage13_0420_20261024_203703_054385: L_corridor/random_walk/moderate/clean,seed101;`results\data\stage13_0420_20261024_203703_054385_sensors.json.gz`
- stage13_0421_20261024_203703_054385: L_corridor/random_walk/moderate/clean,seed102;`results\data\stage13_0421_20261024_203703_054385_sensors.json.gz`
- stage13_0422_20261024_203703_054385: L_corridor/random_walk/moderate/clean,seed103;`results\data\stage13_0422_20261024_203703_054385_sensors.json.gz`
- stage13_0423_20261024_203703_054385: L_corridor/random_walk/moderate/clean,seed104;`results\data\stage13_0423_20261024_203703_054385_sensors.json.gz`
- stage13_0424_20261024_203703_054385: L_corridor/random_walk/moderate/clean,seed105;`results\data\stage13_0424_20261024_203703_054385_sensors.json.gz`
- stage13_0425_20261024_203703_054385: L_corridor/straight/sparse/clean,seed101;`results\data\stage13_0425_20261024_203703_054385_sensors.json.gz`
- stage13_0426_20261024_203703_054385: L_corridor/straight/sparse/clean,seed102;`results\data\stage13_0426_20261024_203703_054385_sensors.json.gz`
- stage13_0427_20261024_203703_054385: L_corridor/straight/sparse/clean,seed103;`results\data\stage13_0427_20261024_203703_054385_sensors.json.gz`
- stage13_0428_20261024_203703_054385: L_corridor/straight/sparse/clean,seed104;`results\data\stage13_0428_20261024_203703_054385_sensors.json.gz`
- stage13_0429_20261024_203703_054385: L_corridor/straight/sparse/clean,seed105;`results\data\stage13_0429_20261024_203703_054385_sensors.json.gz`
- stage13_0430_20261024_203703_054385: L_corridor/straight/dense/clean,seed101;`results\data\stage13_0430_20261024_203703_054385_sensors.json.gz`
- stage13_0431_20261024_203703_054385: L_corridor/straight/dense/clean,seed102;`results\data\stage13_0431_20261024_203703_054385_sensors.json.gz`
- stage13_0432_20261024_203703_054385: L_corridor/straight/dense/clean,seed103;`results\data\stage13_0432_20261024_203703_054385_sensors.json.gz`
- stage13_0433_20261024_203703_054385: L_corridor/straight/dense/clean,seed104;`results\data\stage13_0433_20261024_203703_054385_sensors.json.gz`
- stage13_0434_20261024_203703_054385: L_corridor/straight/dense/clean,seed105;`results\data\stage13_0434_20261024_203703_054385_sensors.json.gz`
- stage13_0435_20261024_203703_054385: L_corridor/straight/asymmetric/clean,seed101;`results\data\stage13_0435_20261024_203703_054385_sensors.json.gz`
- stage13_0436_20261024_203703_054385: L_corridor/straight/asymmetric/clean,seed102;`results\data\stage13_0436_20261024_203703_054385_sensors.json.gz`
- stage13_0437_20261024_203703_054385: L_corridor/straight/asymmetric/clean,seed103;`results\data\stage13_0437_20261024_203703_054385_sensors.json.gz`
- stage13_0438_20261024_203703_054385: L_corridor/straight/asymmetric/clean,seed104;`results\data\stage13_0438_20261024_203703_054385_sensors.json.gz`
- stage13_0439_20261024_203703_054385: L_corridor/straight/asymmetric/clean,seed105;`results\data\stage13_0439_20261024_203703_054385_sensors.json.gz`
- stage13_0440_20261024_203703_054385: L_corridor/straight/weak_repetitive/clean,seed101;`results\data\stage13_0440_20261024_203703_054385_sensors.json.gz`
- stage13_0441_20261024_203703_054385: L_corridor/straight/weak_repetitive/clean,seed102;`results\data\stage13_0441_20261024_203703_054385_sensors.json.gz`
- stage13_0442_20261024_203703_054385: L_corridor/straight/weak_repetitive/clean,seed103;`results\data\stage13_0442_20261024_203703_054385_sensors.json.gz`
- stage13_0443_20261024_203703_054385: L_corridor/straight/weak_repetitive/clean,seed104;`results\data\stage13_0443_20261024_203703_054385_sensors.json.gz`
- stage13_0444_20261024_203703_054385: L_corridor/straight/weak_repetitive/clean,seed105;`results\data\stage13_0444_20261024_203703_054385_sensors.json.gz`
- stage13_0445_20261024_203703_054385: L_corridor/straight/limited_visibility/clean,seed101;`results\data\stage13_0445_20261024_203703_054385_sensors.json.gz`
- stage13_0446_20261024_203703_054385: L_corridor/straight/limited_visibility/clean,seed102;`results\data\stage13_0446_20261024_203703_054385_sensors.json.gz`
- stage13_0447_20261024_203703_054385: L_corridor/straight/limited_visibility/clean,seed103;`results\data\stage13_0447_20261024_203703_054385_sensors.json.gz`
- stage13_0448_20261024_203703_054385: L_corridor/straight/limited_visibility/clean,seed104;`results\data\stage13_0448_20261024_203703_054385_sensors.json.gz`
- stage13_0449_20261024_203703_054385: L_corridor/straight/limited_visibility/clean,seed105;`results\data\stage13_0449_20261024_203703_054385_sensors.json.gz`
- stage13_0450_20261024_203703_054385: L_corridor/straight/temporary_missing/clean,seed101;`results\data\stage13_0450_20261024_203703_054385_sensors.json.gz`
- stage13_0451_20261024_203703_054385: L_corridor/straight/temporary_missing/clean,seed102;`results\data\stage13_0451_20261024_203703_054385_sensors.json.gz`
- stage13_0452_20261024_203703_054385: L_corridor/straight/temporary_missing/clean,seed103;`results\data\stage13_0452_20261024_203703_054385_sensors.json.gz`
- stage13_0453_20261024_203703_054385: L_corridor/straight/temporary_missing/clean,seed104;`results\data\stage13_0453_20261024_203703_054385_sensors.json.gz`
- stage13_0454_20261024_203703_054385: L_corridor/straight/temporary_missing/clean,seed105;`results\data\stage13_0454_20261024_203703_054385_sensors.json.gz`
- stage13_0455_20261024_203703_054385: L_corridor/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0455_20261024_203703_054385_sensors.json.gz`
- stage13_0456_20261024_203703_054385: L_corridor/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0456_20261024_203703_054385_sensors.json.gz`
- stage13_0457_20261024_203703_054385: L_corridor/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0457_20261024_203703_054385_sensors.json.gz`
- stage13_0458_20261024_203703_054385: L_corridor/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0458_20261024_203703_054385_sensors.json.gz`
- stage13_0459_20261024_203703_054385: L_corridor/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0459_20261024_203703_054385_sensors.json.gz`
- stage13_0460_20261024_203703_054385: L_corridor/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0460_20261024_203703_054385_sensors.json.gz`
- stage13_0461_20261024_203703_054385: L_corridor/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0461_20261024_203703_054385_sensors.json.gz`
- stage13_0462_20261024_203703_054385: L_corridor/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0462_20261024_203703_054385_sensors.json.gz`
- stage13_0463_20261024_203703_054385: L_corridor/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0463_20261024_203703_054385_sensors.json.gz`
- stage13_0464_20261024_203703_054385: L_corridor/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0464_20261024_203703_054385_sensors.json.gz`
- stage13_0465_20261024_203703_054385: L_corridor/straight/moderate/severe_combined,seed101;`results\data\stage13_0465_20261024_203703_054385_sensors.json.gz`
- stage13_0466_20261024_203703_054385: L_corridor/straight/moderate/severe_combined,seed102;`results\data\stage13_0466_20261024_203703_054385_sensors.json.gz`
- stage13_0467_20261024_203703_054385: L_corridor/straight/moderate/severe_combined,seed103;`results\data\stage13_0467_20261024_203703_054385_sensors.json.gz`
- stage13_0468_20261024_203703_054385: L_corridor/straight/moderate/severe_combined,seed104;`results\data\stage13_0468_20261024_203703_054385_sensors.json.gz`
- stage13_0469_20261024_203703_054385: L_corridor/straight/moderate/severe_combined,seed105;`results\data\stage13_0469_20261024_203703_054385_sensors.json.gz`
- stage13_0470_20261024_203703_054385: L_corridor/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0470_20261024_203703_054385_sensors.json.gz`
- stage13_0471_20261024_203703_054385: L_corridor/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0471_20261024_203703_054385_sensors.json.gz`
- stage13_0472_20261024_203703_054385: L_corridor/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0472_20261024_203703_054385_sensors.json.gz`
- stage13_0473_20261024_203703_054385: L_corridor/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0473_20261024_203703_054385_sensors.json.gz`
- stage13_0474_20261024_203703_054385: L_corridor/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0474_20261024_203703_054385_sensors.json.gz`
- stage13_0475_20261024_203703_054385: L_corridor/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0475_20261024_203703_054385_sensors.json.gz`
- stage13_0476_20261024_203703_054385: L_corridor/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0476_20261024_203703_054385_sensors.json.gz`
- stage13_0477_20261024_203703_054385: L_corridor/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0477_20261024_203703_054385_sensors.json.gz`
- stage13_0478_20261024_203703_054385: L_corridor/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0478_20261024_203703_054385_sensors.json.gz`
- stage13_0479_20261024_203703_054385: L_corridor/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0479_20261024_203703_054385_sensors.json.gz`
- stage13_0480_20261024_203703_054385: T_junction/straight/moderate/clean,seed101;`results\data\stage13_0480_20261024_203703_054385_sensors.json.gz`
- stage13_0481_20261024_203703_054385: T_junction/straight/moderate/clean,seed102;`results\data\stage13_0481_20261024_203703_054385_sensors.json.gz`
- stage13_0482_20261024_203703_054385: T_junction/straight/moderate/clean,seed103;`results\data\stage13_0482_20261024_203703_054385_sensors.json.gz`
- stage13_0483_20261024_203703_054385: T_junction/straight/moderate/clean,seed104;`results\data\stage13_0483_20261024_203703_054385_sensors.json.gz`
- stage13_0484_20261024_203703_054385: T_junction/straight/moderate/clean,seed105;`results\data\stage13_0484_20261024_203703_054385_sensors.json.gz`
- stage13_0485_20261024_203703_054385: T_junction/spin/moderate/clean,seed101;`results\data\stage13_0485_20261024_203703_054385_sensors.json.gz`
- stage13_0486_20261024_203703_054385: T_junction/spin/moderate/clean,seed102;`results\data\stage13_0486_20261024_203703_054385_sensors.json.gz`
- stage13_0487_20261024_203703_054385: T_junction/spin/moderate/clean,seed103;`results\data\stage13_0487_20261024_203703_054385_sensors.json.gz`
- stage13_0488_20261024_203703_054385: T_junction/spin/moderate/clean,seed104;`results\data\stage13_0488_20261024_203703_054385_sensors.json.gz`
- stage13_0489_20261024_203703_054385: T_junction/spin/moderate/clean,seed105;`results\data\stage13_0489_20261024_203703_054385_sensors.json.gz`
- stage13_0490_20261024_203703_054385: T_junction/circle/moderate/clean,seed101;`results\data\stage13_0490_20261024_203703_054385_sensors.json.gz`
- stage13_0491_20261024_203703_054385: T_junction/circle/moderate/clean,seed102;`results\data\stage13_0491_20261024_203703_054385_sensors.json.gz`
- stage13_0492_20261024_203703_054385: T_junction/circle/moderate/clean,seed103;`results\data\stage13_0492_20261024_203703_054385_sensors.json.gz`
- stage13_0493_20261024_203703_054385: T_junction/circle/moderate/clean,seed104;`results\data\stage13_0493_20261024_203703_054385_sensors.json.gz`
- stage13_0494_20261024_203703_054385: T_junction/circle/moderate/clean,seed105;`results\data\stage13_0494_20261024_203703_054385_sensors.json.gz`
- stage13_0495_20261024_203703_054385: T_junction/square/moderate/clean,seed101;`results\data\stage13_0495_20261024_203703_054385_sensors.json.gz`
- stage13_0496_20261024_203703_054385: T_junction/square/moderate/clean,seed102;`results\data\stage13_0496_20261024_203703_054385_sensors.json.gz`
- stage13_0497_20261024_203703_054385: T_junction/square/moderate/clean,seed103;`results\data\stage13_0497_20261024_203703_054385_sensors.json.gz`
- stage13_0498_20261024_203703_054385: T_junction/square/moderate/clean,seed104;`results\data\stage13_0498_20261024_203703_054385_sensors.json.gz`
- stage13_0499_20261024_203703_054385: T_junction/square/moderate/clean,seed105;`results\data\stage13_0499_20261024_203703_054385_sensors.json.gz`
- stage13_0500_20261024_203703_054385: T_junction/figure_eight/moderate/clean,seed101;`results\data\stage13_0500_20261024_203703_054385_sensors.json.gz`
- stage13_0501_20261024_203703_054385: T_junction/figure_eight/moderate/clean,seed102;`results\data\stage13_0501_20261024_203703_054385_sensors.json.gz`
- stage13_0502_20261024_203703_054385: T_junction/figure_eight/moderate/clean,seed103;`results\data\stage13_0502_20261024_203703_054385_sensors.json.gz`
- stage13_0503_20261024_203703_054385: T_junction/figure_eight/moderate/clean,seed104;`results\data\stage13_0503_20261024_203703_054385_sensors.json.gz`
- stage13_0504_20261024_203703_054385: T_junction/figure_eight/moderate/clean,seed105;`results\data\stage13_0504_20261024_203703_054385_sensors.json.gz`
- stage13_0505_20261024_203703_054385: T_junction/S_shape/moderate/clean,seed101;`results\data\stage13_0505_20261024_203703_054385_sensors.json.gz`
- stage13_0506_20261024_203703_054385: T_junction/S_shape/moderate/clean,seed102;`results\data\stage13_0506_20261024_203703_054385_sensors.json.gz`
- stage13_0507_20261024_203703_054385: T_junction/S_shape/moderate/clean,seed103;`results\data\stage13_0507_20261024_203703_054385_sensors.json.gz`
- stage13_0508_20261024_203703_054385: T_junction/S_shape/moderate/clean,seed104;`results\data\stage13_0508_20261024_203703_054385_sensors.json.gz`
- stage13_0509_20261024_203703_054385: T_junction/S_shape/moderate/clean,seed105;`results\data\stage13_0509_20261024_203703_054385_sensors.json.gz`
- stage13_0510_20261024_203703_054385: T_junction/zigzag/moderate/clean,seed101;`results\data\stage13_0510_20261024_203703_054385_sensors.json.gz`
- stage13_0511_20261024_203703_054385: T_junction/zigzag/moderate/clean,seed102;`results\data\stage13_0511_20261024_203703_054385_sensors.json.gz`
- stage13_0512_20261024_203703_054385: T_junction/zigzag/moderate/clean,seed103;`results\data\stage13_0512_20261024_203703_054385_sensors.json.gz`
- stage13_0513_20261024_203703_054385: T_junction/zigzag/moderate/clean,seed104;`results\data\stage13_0513_20261024_203703_054385_sensors.json.gz`
- stage13_0514_20261024_203703_054385: T_junction/zigzag/moderate/clean,seed105;`results\data\stage13_0514_20261024_203703_054385_sensors.json.gz`
- stage13_0515_20261024_203703_054385: T_junction/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0515_20261024_203703_054385_sensors.json.gz`
- stage13_0516_20261024_203703_054385: T_junction/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0516_20261024_203703_054385_sensors.json.gz`
- stage13_0517_20261024_203703_054385: T_junction/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0517_20261024_203703_054385_sensors.json.gz`
- stage13_0518_20261024_203703_054385: T_junction/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0518_20261024_203703_054385_sensors.json.gz`
- stage13_0519_20261024_203703_054385: T_junction/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0519_20261024_203703_054385_sensors.json.gz`
- stage13_0520_20261024_203703_054385: T_junction/repeated_turns/moderate/clean,seed101;`results\data\stage13_0520_20261024_203703_054385_sensors.json.gz`
- stage13_0521_20261024_203703_054385: T_junction/repeated_turns/moderate/clean,seed102;`results\data\stage13_0521_20261024_203703_054385_sensors.json.gz`
- stage13_0522_20261024_203703_054385: T_junction/repeated_turns/moderate/clean,seed103;`results\data\stage13_0522_20261024_203703_054385_sensors.json.gz`
- stage13_0523_20261024_203703_054385: T_junction/repeated_turns/moderate/clean,seed104;`results\data\stage13_0523_20261024_203703_054385_sensors.json.gz`
- stage13_0524_20261024_203703_054385: T_junction/repeated_turns/moderate/clean,seed105;`results\data\stage13_0524_20261024_203703_054385_sensors.json.gz`
- stage13_0525_20261024_203703_054385: T_junction/long_mixed/moderate/clean,seed101;`results\data\stage13_0525_20261024_203703_054385_sensors.json.gz`
- stage13_0526_20261024_203703_054385: T_junction/long_mixed/moderate/clean,seed102;`results\data\stage13_0526_20261024_203703_054385_sensors.json.gz`
- stage13_0527_20261024_203703_054385: T_junction/long_mixed/moderate/clean,seed103;`results\data\stage13_0527_20261024_203703_054385_sensors.json.gz`
- stage13_0528_20261024_203703_054385: T_junction/long_mixed/moderate/clean,seed104;`results\data\stage13_0528_20261024_203703_054385_sensors.json.gz`
- stage13_0529_20261024_203703_054385: T_junction/long_mixed/moderate/clean,seed105;`results\data\stage13_0529_20261024_203703_054385_sensors.json.gz`
- stage13_0530_20261024_203703_054385: T_junction/return_to_start/moderate/clean,seed101;`results\data\stage13_0530_20261024_203703_054385_sensors.json.gz`
- stage13_0531_20261024_203703_054385: T_junction/return_to_start/moderate/clean,seed102;`results\data\stage13_0531_20261024_203703_054385_sensors.json.gz`
- stage13_0532_20261024_203703_054385: T_junction/return_to_start/moderate/clean,seed103;`results\data\stage13_0532_20261024_203703_054385_sensors.json.gz`
- stage13_0533_20261024_203703_054385: T_junction/return_to_start/moderate/clean,seed104;`results\data\stage13_0533_20261024_203703_054385_sensors.json.gz`
- stage13_0534_20261024_203703_054385: T_junction/return_to_start/moderate/clean,seed105;`results\data\stage13_0534_20261024_203703_054385_sensors.json.gz`
- stage13_0535_20261024_203703_054385: T_junction/revisit/moderate/clean,seed101;`results\data\stage13_0535_20261024_203703_054385_sensors.json.gz`
- stage13_0536_20261024_203703_054385: T_junction/revisit/moderate/clean,seed102;`results\data\stage13_0536_20261024_203703_054385_sensors.json.gz`
- stage13_0537_20261024_203703_054385: T_junction/revisit/moderate/clean,seed103;`results\data\stage13_0537_20261024_203703_054385_sensors.json.gz`
- stage13_0538_20261024_203703_054385: T_junction/revisit/moderate/clean,seed104;`results\data\stage13_0538_20261024_203703_054385_sensors.json.gz`
- stage13_0539_20261024_203703_054385: T_junction/revisit/moderate/clean,seed105;`results\data\stage13_0539_20261024_203703_054385_sensors.json.gz`
- stage13_0540_20261024_203703_054385: T_junction/random_walk/moderate/clean,seed101;`results\data\stage13_0540_20261024_203703_054385_sensors.json.gz`
- stage13_0541_20261024_203703_054385: T_junction/random_walk/moderate/clean,seed102;`results\data\stage13_0541_20261024_203703_054385_sensors.json.gz`
- stage13_0542_20261024_203703_054385: T_junction/random_walk/moderate/clean,seed103;`results\data\stage13_0542_20261024_203703_054385_sensors.json.gz`
- stage13_0543_20261024_203703_054385: T_junction/random_walk/moderate/clean,seed104;`results\data\stage13_0543_20261024_203703_054385_sensors.json.gz`
- stage13_0544_20261024_203703_054385: T_junction/random_walk/moderate/clean,seed105;`results\data\stage13_0544_20261024_203703_054385_sensors.json.gz`
- stage13_0545_20261024_203703_054385: T_junction/straight/sparse/clean,seed101;`results\data\stage13_0545_20261024_203703_054385_sensors.json.gz`
- stage13_0546_20261024_203703_054385: T_junction/straight/sparse/clean,seed102;`results\data\stage13_0546_20261024_203703_054385_sensors.json.gz`
- stage13_0547_20261024_203703_054385: T_junction/straight/sparse/clean,seed103;`results\data\stage13_0547_20261024_203703_054385_sensors.json.gz`
- stage13_0548_20261024_203703_054385: T_junction/straight/sparse/clean,seed104;`results\data\stage13_0548_20261024_203703_054385_sensors.json.gz`
- stage13_0549_20261024_203703_054385: T_junction/straight/sparse/clean,seed105;`results\data\stage13_0549_20261024_203703_054385_sensors.json.gz`
- stage13_0550_20261024_203703_054385: T_junction/straight/dense/clean,seed101;`results\data\stage13_0550_20261024_203703_054385_sensors.json.gz`
- stage13_0551_20261024_203703_054385: T_junction/straight/dense/clean,seed102;`results\data\stage13_0551_20261024_203703_054385_sensors.json.gz`
- stage13_0552_20261024_203703_054385: T_junction/straight/dense/clean,seed103;`results\data\stage13_0552_20261024_203703_054385_sensors.json.gz`
- stage13_0553_20261024_203703_054385: T_junction/straight/dense/clean,seed104;`results\data\stage13_0553_20261024_203703_054385_sensors.json.gz`
- stage13_0554_20261024_203703_054385: T_junction/straight/dense/clean,seed105;`results\data\stage13_0554_20261024_203703_054385_sensors.json.gz`
- stage13_0555_20261024_203703_054385: T_junction/straight/asymmetric/clean,seed101;`results\data\stage13_0555_20261024_203703_054385_sensors.json.gz`
- stage13_0556_20261024_203703_054385: T_junction/straight/asymmetric/clean,seed102;`results\data\stage13_0556_20261024_203703_054385_sensors.json.gz`
- stage13_0557_20261024_203703_054385: T_junction/straight/asymmetric/clean,seed103;`results\data\stage13_0557_20261024_203703_054385_sensors.json.gz`
- stage13_0558_20261024_203703_054385: T_junction/straight/asymmetric/clean,seed104;`results\data\stage13_0558_20261024_203703_054385_sensors.json.gz`
- stage13_0559_20261024_203703_054385: T_junction/straight/asymmetric/clean,seed105;`results\data\stage13_0559_20261024_203703_054385_sensors.json.gz`
- stage13_0560_20261024_203703_054385: T_junction/straight/weak_repetitive/clean,seed101;`results\data\stage13_0560_20261024_203703_054385_sensors.json.gz`
- stage13_0561_20261024_203703_054385: T_junction/straight/weak_repetitive/clean,seed102;`results\data\stage13_0561_20261024_203703_054385_sensors.json.gz`
- stage13_0562_20261024_203703_054385: T_junction/straight/weak_repetitive/clean,seed103;`results\data\stage13_0562_20261024_203703_054385_sensors.json.gz`
- stage13_0563_20261024_203703_054385: T_junction/straight/weak_repetitive/clean,seed104;`results\data\stage13_0563_20261024_203703_054385_sensors.json.gz`
- stage13_0564_20261024_203703_054385: T_junction/straight/weak_repetitive/clean,seed105;`results\data\stage13_0564_20261024_203703_054385_sensors.json.gz`
- stage13_0565_20261024_203703_054385: T_junction/straight/limited_visibility/clean,seed101;`results\data\stage13_0565_20261024_203703_054385_sensors.json.gz`
- stage13_0566_20261024_203703_054385: T_junction/straight/limited_visibility/clean,seed102;`results\data\stage13_0566_20261024_203703_054385_sensors.json.gz`
- stage13_0567_20261024_203703_054385: T_junction/straight/limited_visibility/clean,seed103;`results\data\stage13_0567_20261024_203703_054385_sensors.json.gz`
- stage13_0568_20261024_203703_054385: T_junction/straight/limited_visibility/clean,seed104;`results\data\stage13_0568_20261024_203703_054385_sensors.json.gz`
- stage13_0569_20261024_203703_054385: T_junction/straight/limited_visibility/clean,seed105;`results\data\stage13_0569_20261024_203703_054385_sensors.json.gz`
- stage13_0570_20261024_203703_054385: T_junction/straight/temporary_missing/clean,seed101;`results\data\stage13_0570_20261024_203703_054385_sensors.json.gz`
- stage13_0571_20261024_203703_054385: T_junction/straight/temporary_missing/clean,seed102;`results\data\stage13_0571_20261024_203703_054385_sensors.json.gz`
- stage13_0572_20261024_203703_054385: T_junction/straight/temporary_missing/clean,seed103;`results\data\stage13_0572_20261024_203703_054385_sensors.json.gz`
- stage13_0573_20261024_203703_054385: T_junction/straight/temporary_missing/clean,seed104;`results\data\stage13_0573_20261024_203703_054385_sensors.json.gz`
- stage13_0574_20261024_203703_054385: T_junction/straight/temporary_missing/clean,seed105;`results\data\stage13_0574_20261024_203703_054385_sensors.json.gz`
- stage13_0575_20261024_203703_054385: T_junction/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0575_20261024_203703_054385_sensors.json.gz`
- stage13_0576_20261024_203703_054385: T_junction/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0576_20261024_203703_054385_sensors.json.gz`
- stage13_0577_20261024_203703_054385: T_junction/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0577_20261024_203703_054385_sensors.json.gz`
- stage13_0578_20261024_203703_054385: T_junction/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0578_20261024_203703_054385_sensors.json.gz`
- stage13_0579_20261024_203703_054385: T_junction/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0579_20261024_203703_054385_sensors.json.gz`
- stage13_0580_20261024_203703_054385: T_junction/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0580_20261024_203703_054385_sensors.json.gz`
- stage13_0581_20261024_203703_054385: T_junction/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0581_20261024_203703_054385_sensors.json.gz`
- stage13_0582_20261024_203703_054385: T_junction/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0582_20261024_203703_054385_sensors.json.gz`
- stage13_0583_20261024_203703_054385: T_junction/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0583_20261024_203703_054385_sensors.json.gz`
- stage13_0584_20261024_203703_054385: T_junction/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0584_20261024_203703_054385_sensors.json.gz`
- stage13_0585_20261024_203703_054385: T_junction/straight/moderate/severe_combined,seed101;`results\data\stage13_0585_20261024_203703_054385_sensors.json.gz`
- stage13_0586_20261024_203703_054385: T_junction/straight/moderate/severe_combined,seed102;`results\data\stage13_0586_20261024_203703_054385_sensors.json.gz`
- stage13_0587_20261024_203703_054385: T_junction/straight/moderate/severe_combined,seed103;`results\data\stage13_0587_20261024_203703_054385_sensors.json.gz`
- stage13_0588_20261024_203703_054385: T_junction/straight/moderate/severe_combined,seed104;`results\data\stage13_0588_20261024_203703_054385_sensors.json.gz`
- stage13_0589_20261024_203703_054385: T_junction/straight/moderate/severe_combined,seed105;`results\data\stage13_0589_20261024_203703_054385_sensors.json.gz`
- stage13_0590_20261024_203703_054385: T_junction/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0590_20261024_203703_054385_sensors.json.gz`
- stage13_0591_20261024_203703_054385: T_junction/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0591_20261024_203703_054385_sensors.json.gz`
- stage13_0592_20261024_203703_054385: T_junction/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0592_20261024_203703_054385_sensors.json.gz`
- stage13_0593_20261024_203703_054385: T_junction/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0593_20261024_203703_054385_sensors.json.gz`
- stage13_0594_20261024_203703_054385: T_junction/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0594_20261024_203703_054385_sensors.json.gz`
- stage13_0595_20261024_203703_054385: T_junction/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0595_20261024_203703_054385_sensors.json.gz`
- stage13_0596_20261024_203703_054385: T_junction/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0596_20261024_203703_054385_sensors.json.gz`
- stage13_0597_20261024_203703_054385: T_junction/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0597_20261024_203703_054385_sensors.json.gz`
- stage13_0598_20261024_203703_054385: T_junction/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0598_20261024_203703_054385_sensors.json.gz`
- stage13_0599_20261024_203703_054385: T_junction/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0599_20261024_203703_054385_sensors.json.gz`
- stage13_0600_20261024_203703_054385: multiple_rooms/straight/moderate/clean,seed101;`results\data\stage13_0600_20261024_203703_054385_sensors.json.gz`
- stage13_0601_20261024_203703_054385: multiple_rooms/straight/moderate/clean,seed102;`results\data\stage13_0601_20261024_203703_054385_sensors.json.gz`
- stage13_0602_20261024_203703_054385: multiple_rooms/straight/moderate/clean,seed103;`results\data\stage13_0602_20261024_203703_054385_sensors.json.gz`
- stage13_0603_20261024_203703_054385: multiple_rooms/straight/moderate/clean,seed104;`results\data\stage13_0603_20261024_203703_054385_sensors.json.gz`
- stage13_0604_20261024_203703_054385: multiple_rooms/straight/moderate/clean,seed105;`results\data\stage13_0604_20261024_203703_054385_sensors.json.gz`
- stage13_0605_20261024_203703_054385: multiple_rooms/spin/moderate/clean,seed101;`results\data\stage13_0605_20261024_203703_054385_sensors.json.gz`
- stage13_0606_20261024_203703_054385: multiple_rooms/spin/moderate/clean,seed102;`results\data\stage13_0606_20261024_203703_054385_sensors.json.gz`
- stage13_0607_20261024_203703_054385: multiple_rooms/spin/moderate/clean,seed103;`results\data\stage13_0607_20261024_203703_054385_sensors.json.gz`
- stage13_0608_20261024_203703_054385: multiple_rooms/spin/moderate/clean,seed104;`results\data\stage13_0608_20261024_203703_054385_sensors.json.gz`
- stage13_0609_20261024_203703_054385: multiple_rooms/spin/moderate/clean,seed105;`results\data\stage13_0609_20261024_203703_054385_sensors.json.gz`
- stage13_0610_20261024_203703_054385: multiple_rooms/circle/moderate/clean,seed101;`results\data\stage13_0610_20261024_203703_054385_sensors.json.gz`
- stage13_0611_20261024_203703_054385: multiple_rooms/circle/moderate/clean,seed102;`results\data\stage13_0611_20261024_203703_054385_sensors.json.gz`
- stage13_0612_20261024_203703_054385: multiple_rooms/circle/moderate/clean,seed103;`results\data\stage13_0612_20261024_203703_054385_sensors.json.gz`
- stage13_0613_20261024_203703_054385: multiple_rooms/circle/moderate/clean,seed104;`results\data\stage13_0613_20261024_203703_054385_sensors.json.gz`
- stage13_0614_20261024_203703_054385: multiple_rooms/circle/moderate/clean,seed105;`results\data\stage13_0614_20261024_203703_054385_sensors.json.gz`
- stage13_0615_20261024_203703_054385: multiple_rooms/square/moderate/clean,seed101;`results\data\stage13_0615_20261024_203703_054385_sensors.json.gz`
- stage13_0616_20261024_203703_054385: multiple_rooms/square/moderate/clean,seed102;`results\data\stage13_0616_20261024_203703_054385_sensors.json.gz`
- stage13_0617_20261024_203703_054385: multiple_rooms/square/moderate/clean,seed103;`results\data\stage13_0617_20261024_203703_054385_sensors.json.gz`
- stage13_0618_20261024_203703_054385: multiple_rooms/square/moderate/clean,seed104;`results\data\stage13_0618_20261024_203703_054385_sensors.json.gz`
- stage13_0619_20261024_203703_054385: multiple_rooms/square/moderate/clean,seed105;`results\data\stage13_0619_20261024_203703_054385_sensors.json.gz`
- stage13_0620_20261024_203703_054385: multiple_rooms/figure_eight/moderate/clean,seed101;`results\data\stage13_0620_20261024_203703_054385_sensors.json.gz`
- stage13_0621_20261024_203703_054385: multiple_rooms/figure_eight/moderate/clean,seed102;`results\data\stage13_0621_20261024_203703_054385_sensors.json.gz`
- stage13_0622_20261024_203703_054385: multiple_rooms/figure_eight/moderate/clean,seed103;`results\data\stage13_0622_20261024_203703_054385_sensors.json.gz`
- stage13_0623_20261024_203703_054385: multiple_rooms/figure_eight/moderate/clean,seed104;`results\data\stage13_0623_20261024_203703_054385_sensors.json.gz`
- stage13_0624_20261024_203703_054385: multiple_rooms/figure_eight/moderate/clean,seed105;`results\data\stage13_0624_20261024_203703_054385_sensors.json.gz`
- stage13_0625_20261024_203703_054385: multiple_rooms/S_shape/moderate/clean,seed101;`results\data\stage13_0625_20261024_203703_054385_sensors.json.gz`
- stage13_0626_20261024_203703_054385: multiple_rooms/S_shape/moderate/clean,seed102;`results\data\stage13_0626_20261024_203703_054385_sensors.json.gz`
- stage13_0627_20261024_203703_054385: multiple_rooms/S_shape/moderate/clean,seed103;`results\data\stage13_0627_20261024_203703_054385_sensors.json.gz`
- stage13_0628_20261024_203703_054385: multiple_rooms/S_shape/moderate/clean,seed104;`results\data\stage13_0628_20261024_203703_054385_sensors.json.gz`
- stage13_0629_20261024_203703_054385: multiple_rooms/S_shape/moderate/clean,seed105;`results\data\stage13_0629_20261024_203703_054385_sensors.json.gz`
- stage13_0630_20261024_203703_054385: multiple_rooms/zigzag/moderate/clean,seed101;`results\data\stage13_0630_20261024_203703_054385_sensors.json.gz`
- stage13_0631_20261024_203703_054385: multiple_rooms/zigzag/moderate/clean,seed102;`results\data\stage13_0631_20261024_203703_054385_sensors.json.gz`
- stage13_0632_20261024_203703_054385: multiple_rooms/zigzag/moderate/clean,seed103;`results\data\stage13_0632_20261024_203703_054385_sensors.json.gz`
- stage13_0633_20261024_203703_054385: multiple_rooms/zigzag/moderate/clean,seed104;`results\data\stage13_0633_20261024_203703_054385_sensors.json.gz`
- stage13_0634_20261024_203703_054385: multiple_rooms/zigzag/moderate/clean,seed105;`results\data\stage13_0634_20261024_203703_054385_sensors.json.gz`
- stage13_0635_20261024_203703_054385: multiple_rooms/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0635_20261024_203703_054385_sensors.json.gz`
- stage13_0636_20261024_203703_054385: multiple_rooms/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0636_20261024_203703_054385_sensors.json.gz`
- stage13_0637_20261024_203703_054385: multiple_rooms/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0637_20261024_203703_054385_sensors.json.gz`
- stage13_0638_20261024_203703_054385: multiple_rooms/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0638_20261024_203703_054385_sensors.json.gz`
- stage13_0639_20261024_203703_054385: multiple_rooms/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0639_20261024_203703_054385_sensors.json.gz`
- stage13_0640_20261024_203703_054385: multiple_rooms/repeated_turns/moderate/clean,seed101;`results\data\stage13_0640_20261024_203703_054385_sensors.json.gz`
- stage13_0641_20261024_203703_054385: multiple_rooms/repeated_turns/moderate/clean,seed102;`results\data\stage13_0641_20261024_203703_054385_sensors.json.gz`
- stage13_0642_20261024_203703_054385: multiple_rooms/repeated_turns/moderate/clean,seed103;`results\data\stage13_0642_20261024_203703_054385_sensors.json.gz`
- stage13_0643_20261024_203703_054385: multiple_rooms/repeated_turns/moderate/clean,seed104;`results\data\stage13_0643_20261024_203703_054385_sensors.json.gz`
- stage13_0644_20261024_203703_054385: multiple_rooms/repeated_turns/moderate/clean,seed105;`results\data\stage13_0644_20261024_203703_054385_sensors.json.gz`
- stage13_0645_20261024_203703_054385: multiple_rooms/long_mixed/moderate/clean,seed101;`results\data\stage13_0645_20261024_203703_054385_sensors.json.gz`
- stage13_0646_20261024_203703_054385: multiple_rooms/long_mixed/moderate/clean,seed102;`results\data\stage13_0646_20261024_203703_054385_sensors.json.gz`
- stage13_0647_20261024_203703_054385: multiple_rooms/long_mixed/moderate/clean,seed103;`results\data\stage13_0647_20261024_203703_054385_sensors.json.gz`
- stage13_0648_20261024_203703_054385: multiple_rooms/long_mixed/moderate/clean,seed104;`results\data\stage13_0648_20261024_203703_054385_sensors.json.gz`
- stage13_0649_20261024_203703_054385: multiple_rooms/long_mixed/moderate/clean,seed105;`results\data\stage13_0649_20261024_203703_054385_sensors.json.gz`
- stage13_0650_20261024_203703_054385: multiple_rooms/return_to_start/moderate/clean,seed101;`results\data\stage13_0650_20261024_203703_054385_sensors.json.gz`
- stage13_0651_20261024_203703_054385: multiple_rooms/return_to_start/moderate/clean,seed102;`results\data\stage13_0651_20261024_203703_054385_sensors.json.gz`
- stage13_0652_20261024_203703_054385: multiple_rooms/return_to_start/moderate/clean,seed103;`results\data\stage13_0652_20261024_203703_054385_sensors.json.gz`
- stage13_0653_20261024_203703_054385: multiple_rooms/return_to_start/moderate/clean,seed104;`results\data\stage13_0653_20261024_203703_054385_sensors.json.gz`
- stage13_0654_20261024_203703_054385: multiple_rooms/return_to_start/moderate/clean,seed105;`results\data\stage13_0654_20261024_203703_054385_sensors.json.gz`
- stage13_0655_20261024_203703_054385: multiple_rooms/revisit/moderate/clean,seed101;`results\data\stage13_0655_20261024_203703_054385_sensors.json.gz`
- stage13_0656_20261024_203703_054385: multiple_rooms/revisit/moderate/clean,seed102;`results\data\stage13_0656_20261024_203703_054385_sensors.json.gz`
- stage13_0657_20261024_203703_054385: multiple_rooms/revisit/moderate/clean,seed103;`results\data\stage13_0657_20261024_203703_054385_sensors.json.gz`
- stage13_0658_20261024_203703_054385: multiple_rooms/revisit/moderate/clean,seed104;`results\data\stage13_0658_20261024_203703_054385_sensors.json.gz`
- stage13_0659_20261024_203703_054385: multiple_rooms/revisit/moderate/clean,seed105;`results\data\stage13_0659_20261024_203703_054385_sensors.json.gz`
- stage13_0660_20261024_203703_054385: multiple_rooms/random_walk/moderate/clean,seed101;`results\data\stage13_0660_20261024_203703_054385_sensors.json.gz`
- stage13_0661_20261024_203703_054385: multiple_rooms/random_walk/moderate/clean,seed102;`results\data\stage13_0661_20261024_203703_054385_sensors.json.gz`
- stage13_0662_20261024_203703_054385: multiple_rooms/random_walk/moderate/clean,seed103;`results\data\stage13_0662_20261024_203703_054385_sensors.json.gz`
- stage13_0663_20261024_203703_054385: multiple_rooms/random_walk/moderate/clean,seed104;`results\data\stage13_0663_20261024_203703_054385_sensors.json.gz`
- stage13_0664_20261024_203703_054385: multiple_rooms/random_walk/moderate/clean,seed105;`results\data\stage13_0664_20261024_203703_054385_sensors.json.gz`
- stage13_0665_20261024_203703_054385: multiple_rooms/straight/sparse/clean,seed101;`results\data\stage13_0665_20261024_203703_054385_sensors.json.gz`
- stage13_0666_20261024_203703_054385: multiple_rooms/straight/sparse/clean,seed102;`results\data\stage13_0666_20261024_203703_054385_sensors.json.gz`
- stage13_0667_20261024_203703_054385: multiple_rooms/straight/sparse/clean,seed103;`results\data\stage13_0667_20261024_203703_054385_sensors.json.gz`
- stage13_0668_20261024_203703_054385: multiple_rooms/straight/sparse/clean,seed104;`results\data\stage13_0668_20261024_203703_054385_sensors.json.gz`
- stage13_0669_20261024_203703_054385: multiple_rooms/straight/sparse/clean,seed105;`results\data\stage13_0669_20261024_203703_054385_sensors.json.gz`
- stage13_0670_20261024_203703_054385: multiple_rooms/straight/dense/clean,seed101;`results\data\stage13_0670_20261024_203703_054385_sensors.json.gz`
- stage13_0671_20261024_203703_054385: multiple_rooms/straight/dense/clean,seed102;`results\data\stage13_0671_20261024_203703_054385_sensors.json.gz`
- stage13_0672_20261024_203703_054385: multiple_rooms/straight/dense/clean,seed103;`results\data\stage13_0672_20261024_203703_054385_sensors.json.gz`
- stage13_0673_20261024_203703_054385: multiple_rooms/straight/dense/clean,seed104;`results\data\stage13_0673_20261024_203703_054385_sensors.json.gz`
- stage13_0674_20261024_203703_054385: multiple_rooms/straight/dense/clean,seed105;`results\data\stage13_0674_20261024_203703_054385_sensors.json.gz`
- stage13_0675_20261024_203703_054385: multiple_rooms/straight/asymmetric/clean,seed101;`results\data\stage13_0675_20261024_203703_054385_sensors.json.gz`
- stage13_0676_20261024_203703_054385: multiple_rooms/straight/asymmetric/clean,seed102;`results\data\stage13_0676_20261024_203703_054385_sensors.json.gz`
- stage13_0677_20261024_203703_054385: multiple_rooms/straight/asymmetric/clean,seed103;`results\data\stage13_0677_20261024_203703_054385_sensors.json.gz`
- stage13_0678_20261024_203703_054385: multiple_rooms/straight/asymmetric/clean,seed104;`results\data\stage13_0678_20261024_203703_054385_sensors.json.gz`
- stage13_0679_20261024_203703_054385: multiple_rooms/straight/asymmetric/clean,seed105;`results\data\stage13_0679_20261024_203703_054385_sensors.json.gz`
- stage13_0680_20261024_203703_054385: multiple_rooms/straight/weak_repetitive/clean,seed101;`results\data\stage13_0680_20261024_203703_054385_sensors.json.gz`
- stage13_0681_20261024_203703_054385: multiple_rooms/straight/weak_repetitive/clean,seed102;`results\data\stage13_0681_20261024_203703_054385_sensors.json.gz`
- stage13_0682_20261024_203703_054385: multiple_rooms/straight/weak_repetitive/clean,seed103;`results\data\stage13_0682_20261024_203703_054385_sensors.json.gz`
- stage13_0683_20261024_203703_054385: multiple_rooms/straight/weak_repetitive/clean,seed104;`results\data\stage13_0683_20261024_203703_054385_sensors.json.gz`
- stage13_0684_20261024_203703_054385: multiple_rooms/straight/weak_repetitive/clean,seed105;`results\data\stage13_0684_20261024_203703_054385_sensors.json.gz`
- stage13_0685_20261024_203703_054385: multiple_rooms/straight/limited_visibility/clean,seed101;`results\data\stage13_0685_20261024_203703_054385_sensors.json.gz`
- stage13_0686_20261024_203703_054385: multiple_rooms/straight/limited_visibility/clean,seed102;`results\data\stage13_0686_20261024_203703_054385_sensors.json.gz`
- stage13_0687_20261024_203703_054385: multiple_rooms/straight/limited_visibility/clean,seed103;`results\data\stage13_0687_20261024_203703_054385_sensors.json.gz`
- stage13_0688_20261024_203703_054385: multiple_rooms/straight/limited_visibility/clean,seed104;`results\data\stage13_0688_20261024_203703_054385_sensors.json.gz`
- stage13_0689_20261024_203703_054385: multiple_rooms/straight/limited_visibility/clean,seed105;`results\data\stage13_0689_20261024_203703_054385_sensors.json.gz`
- stage13_0690_20261024_203703_054385: multiple_rooms/straight/temporary_missing/clean,seed101;`results\data\stage13_0690_20261024_203703_054385_sensors.json.gz`
- stage13_0691_20261024_203703_054385: multiple_rooms/straight/temporary_missing/clean,seed102;`results\data\stage13_0691_20261024_203703_054385_sensors.json.gz`
- stage13_0692_20261024_203703_054385: multiple_rooms/straight/temporary_missing/clean,seed103;`results\data\stage13_0692_20261024_203703_054385_sensors.json.gz`
- stage13_0693_20261024_203703_054385: multiple_rooms/straight/temporary_missing/clean,seed104;`results\data\stage13_0693_20261024_203703_054385_sensors.json.gz`
- stage13_0694_20261024_203703_054385: multiple_rooms/straight/temporary_missing/clean,seed105;`results\data\stage13_0694_20261024_203703_054385_sensors.json.gz`
- stage13_0695_20261024_203703_054385: multiple_rooms/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0695_20261024_203703_054385_sensors.json.gz`
- stage13_0696_20261024_203703_054385: multiple_rooms/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0696_20261024_203703_054385_sensors.json.gz`
- stage13_0697_20261024_203703_054385: multiple_rooms/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0697_20261024_203703_054385_sensors.json.gz`
- stage13_0698_20261024_203703_054385: multiple_rooms/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0698_20261024_203703_054385_sensors.json.gz`
- stage13_0699_20261024_203703_054385: multiple_rooms/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0699_20261024_203703_054385_sensors.json.gz`
- stage13_0700_20261024_203703_054385: multiple_rooms/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0700_20261024_203703_054385_sensors.json.gz`
- stage13_0701_20261024_203703_054385: multiple_rooms/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0701_20261024_203703_054385_sensors.json.gz`
- stage13_0702_20261024_203703_054385: multiple_rooms/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0702_20261024_203703_054385_sensors.json.gz`
- stage13_0703_20261024_203703_054385: multiple_rooms/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0703_20261024_203703_054385_sensors.json.gz`
- stage13_0704_20261024_203703_054385: multiple_rooms/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0704_20261024_203703_054385_sensors.json.gz`
- stage13_0705_20261024_203703_054385: multiple_rooms/straight/moderate/severe_combined,seed101;`results\data\stage13_0705_20261024_203703_054385_sensors.json.gz`
- stage13_0706_20261024_203703_054385: multiple_rooms/straight/moderate/severe_combined,seed102;`results\data\stage13_0706_20261024_203703_054385_sensors.json.gz`
- stage13_0707_20261024_203703_054385: multiple_rooms/straight/moderate/severe_combined,seed103;`results\data\stage13_0707_20261024_203703_054385_sensors.json.gz`
- stage13_0708_20261024_203703_054385: multiple_rooms/straight/moderate/severe_combined,seed104;`results\data\stage13_0708_20261024_203703_054385_sensors.json.gz`
- stage13_0709_20261024_203703_054385: multiple_rooms/straight/moderate/severe_combined,seed105;`results\data\stage13_0709_20261024_203703_054385_sensors.json.gz`
- stage13_0710_20261024_203703_054385: multiple_rooms/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0710_20261024_203703_054385_sensors.json.gz`
- stage13_0711_20261024_203703_054385: multiple_rooms/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0711_20261024_203703_054385_sensors.json.gz`
- stage13_0712_20261024_203703_054385: multiple_rooms/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0712_20261024_203703_054385_sensors.json.gz`
- stage13_0713_20261024_203703_054385: multiple_rooms/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0713_20261024_203703_054385_sensors.json.gz`
- stage13_0714_20261024_203703_054385: multiple_rooms/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0714_20261024_203703_054385_sensors.json.gz`
- stage13_0715_20261024_203703_054385: multiple_rooms/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0715_20261024_203703_054385_sensors.json.gz`
- stage13_0716_20261024_203703_054385: multiple_rooms/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0716_20261024_203703_054385_sensors.json.gz`
- stage13_0717_20261024_203703_054385: multiple_rooms/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0717_20261024_203703_054385_sensors.json.gz`
- stage13_0718_20261024_203703_054385: multiple_rooms/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0718_20261024_203703_054385_sensors.json.gz`
- stage13_0719_20261024_203703_054385: multiple_rooms/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0719_20261024_203703_054385_sensors.json.gz`
- stage13_0720_20261024_203703_054385: cluttered/straight/moderate/clean,seed101;`results\data\stage13_0720_20261024_203703_054385_sensors.json.gz`
- stage13_0721_20261024_203703_054385: cluttered/straight/moderate/clean,seed102;`results\data\stage13_0721_20261024_203703_054385_sensors.json.gz`
- stage13_0722_20261024_203703_054385: cluttered/straight/moderate/clean,seed103;`results\data\stage13_0722_20261024_203703_054385_sensors.json.gz`
- stage13_0723_20261024_203703_054385: cluttered/straight/moderate/clean,seed104;`results\data\stage13_0723_20261024_203703_054385_sensors.json.gz`
- stage13_0724_20261024_203703_054385: cluttered/straight/moderate/clean,seed105;`results\data\stage13_0724_20261024_203703_054385_sensors.json.gz`
- stage13_0725_20261024_203703_054385: cluttered/spin/moderate/clean,seed101;`results\data\stage13_0725_20261024_203703_054385_sensors.json.gz`
- stage13_0726_20261024_203703_054385: cluttered/spin/moderate/clean,seed102;`results\data\stage13_0726_20261024_203703_054385_sensors.json.gz`
- stage13_0727_20261024_203703_054385: cluttered/spin/moderate/clean,seed103;`results\data\stage13_0727_20261024_203703_054385_sensors.json.gz`
- stage13_0728_20261024_203703_054385: cluttered/spin/moderate/clean,seed104;`results\data\stage13_0728_20261024_203703_054385_sensors.json.gz`
- stage13_0729_20261024_203703_054385: cluttered/spin/moderate/clean,seed105;`results\data\stage13_0729_20261024_203703_054385_sensors.json.gz`
- stage13_0730_20261024_203703_054385: cluttered/circle/moderate/clean,seed101;`results\data\stage13_0730_20261024_203703_054385_sensors.json.gz`
- stage13_0731_20261024_203703_054385: cluttered/circle/moderate/clean,seed102;`results\data\stage13_0731_20261024_203703_054385_sensors.json.gz`
- stage13_0732_20261024_203703_054385: cluttered/circle/moderate/clean,seed103;`results\data\stage13_0732_20261024_203703_054385_sensors.json.gz`
- stage13_0733_20261024_203703_054385: cluttered/circle/moderate/clean,seed104;`results\data\stage13_0733_20261024_203703_054385_sensors.json.gz`
- stage13_0734_20261024_203703_054385: cluttered/circle/moderate/clean,seed105;`results\data\stage13_0734_20261024_203703_054385_sensors.json.gz`
- stage13_0735_20261024_203703_054385: cluttered/square/moderate/clean,seed101;`results\data\stage13_0735_20261024_203703_054385_sensors.json.gz`
- stage13_0736_20261024_203703_054385: cluttered/square/moderate/clean,seed102;`results\data\stage13_0736_20261024_203703_054385_sensors.json.gz`
- stage13_0737_20261024_203703_054385: cluttered/square/moderate/clean,seed103;`results\data\stage13_0737_20261024_203703_054385_sensors.json.gz`
- stage13_0738_20261024_203703_054385: cluttered/square/moderate/clean,seed104;`results\data\stage13_0738_20261024_203703_054385_sensors.json.gz`
- stage13_0739_20261024_203703_054385: cluttered/square/moderate/clean,seed105;`results\data\stage13_0739_20261024_203703_054385_sensors.json.gz`
- stage13_0740_20261024_203703_054385: cluttered/figure_eight/moderate/clean,seed101;`results\data\stage13_0740_20261024_203703_054385_sensors.json.gz`
- stage13_0741_20261024_203703_054385: cluttered/figure_eight/moderate/clean,seed102;`results\data\stage13_0741_20261024_203703_054385_sensors.json.gz`
- stage13_0742_20261024_203703_054385: cluttered/figure_eight/moderate/clean,seed103;`results\data\stage13_0742_20261024_203703_054385_sensors.json.gz`
- stage13_0743_20261024_203703_054385: cluttered/figure_eight/moderate/clean,seed104;`results\data\stage13_0743_20261024_203703_054385_sensors.json.gz`
- stage13_0744_20261024_203703_054385: cluttered/figure_eight/moderate/clean,seed105;`results\data\stage13_0744_20261024_203703_054385_sensors.json.gz`
- stage13_0745_20261024_203703_054385: cluttered/S_shape/moderate/clean,seed101;`results\data\stage13_0745_20261024_203703_054385_sensors.json.gz`
- stage13_0746_20261024_203703_054385: cluttered/S_shape/moderate/clean,seed102;`results\data\stage13_0746_20261024_203703_054385_sensors.json.gz`
- stage13_0747_20261024_203703_054385: cluttered/S_shape/moderate/clean,seed103;`results\data\stage13_0747_20261024_203703_054385_sensors.json.gz`
- stage13_0748_20261024_203703_054385: cluttered/S_shape/moderate/clean,seed104;`results\data\stage13_0748_20261024_203703_054385_sensors.json.gz`
- stage13_0749_20261024_203703_054385: cluttered/S_shape/moderate/clean,seed105;`results\data\stage13_0749_20261024_203703_054385_sensors.json.gz`
- stage13_0750_20261024_203703_054385: cluttered/zigzag/moderate/clean,seed101;`results\data\stage13_0750_20261024_203703_054385_sensors.json.gz`
- stage13_0751_20261024_203703_054385: cluttered/zigzag/moderate/clean,seed102;`results\data\stage13_0751_20261024_203703_054385_sensors.json.gz`
- stage13_0752_20261024_203703_054385: cluttered/zigzag/moderate/clean,seed103;`results\data\stage13_0752_20261024_203703_054385_sensors.json.gz`
- stage13_0753_20261024_203703_054385: cluttered/zigzag/moderate/clean,seed104;`results\data\stage13_0753_20261024_203703_054385_sensors.json.gz`
- stage13_0754_20261024_203703_054385: cluttered/zigzag/moderate/clean,seed105;`results\data\stage13_0754_20261024_203703_054385_sensors.json.gz`
- stage13_0755_20261024_203703_054385: cluttered/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0755_20261024_203703_054385_sensors.json.gz`
- stage13_0756_20261024_203703_054385: cluttered/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0756_20261024_203703_054385_sensors.json.gz`
- stage13_0757_20261024_203703_054385: cluttered/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0757_20261024_203703_054385_sensors.json.gz`
- stage13_0758_20261024_203703_054385: cluttered/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0758_20261024_203703_054385_sensors.json.gz`
- stage13_0759_20261024_203703_054385: cluttered/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0759_20261024_203703_054385_sensors.json.gz`
- stage13_0760_20261024_203703_054385: cluttered/repeated_turns/moderate/clean,seed101;`results\data\stage13_0760_20261024_203703_054385_sensors.json.gz`
- stage13_0761_20261024_203703_054385: cluttered/repeated_turns/moderate/clean,seed102;`results\data\stage13_0761_20261024_203703_054385_sensors.json.gz`
- stage13_0762_20261024_203703_054385: cluttered/repeated_turns/moderate/clean,seed103;`results\data\stage13_0762_20261024_203703_054385_sensors.json.gz`
- stage13_0763_20261024_203703_054385: cluttered/repeated_turns/moderate/clean,seed104;`results\data\stage13_0763_20261024_203703_054385_sensors.json.gz`
- stage13_0764_20261024_203703_054385: cluttered/repeated_turns/moderate/clean,seed105;`results\data\stage13_0764_20261024_203703_054385_sensors.json.gz`
- stage13_0765_20261024_203703_054385: cluttered/long_mixed/moderate/clean,seed101;`results\data\stage13_0765_20261024_203703_054385_sensors.json.gz`
- stage13_0766_20261024_203703_054385: cluttered/long_mixed/moderate/clean,seed102;`results\data\stage13_0766_20261024_203703_054385_sensors.json.gz`
- stage13_0767_20261024_203703_054385: cluttered/long_mixed/moderate/clean,seed103;`results\data\stage13_0767_20261024_203703_054385_sensors.json.gz`
- stage13_0768_20261024_203703_054385: cluttered/long_mixed/moderate/clean,seed104;`results\data\stage13_0768_20261024_203703_054385_sensors.json.gz`
- stage13_0769_20261024_203703_054385: cluttered/long_mixed/moderate/clean,seed105;`results\data\stage13_0769_20261024_203703_054385_sensors.json.gz`
- stage13_0770_20261024_203703_054385: cluttered/return_to_start/moderate/clean,seed101;`results\data\stage13_0770_20261024_203703_054385_sensors.json.gz`
- stage13_0771_20261024_203703_054385: cluttered/return_to_start/moderate/clean,seed102;`results\data\stage13_0771_20261024_203703_054385_sensors.json.gz`
- stage13_0772_20261024_203703_054385: cluttered/return_to_start/moderate/clean,seed103;`results\data\stage13_0772_20261024_203703_054385_sensors.json.gz`
- stage13_0773_20261024_203703_054385: cluttered/return_to_start/moderate/clean,seed104;`results\data\stage13_0773_20261024_203703_054385_sensors.json.gz`
- stage13_0774_20261024_203703_054385: cluttered/return_to_start/moderate/clean,seed105;`results\data\stage13_0774_20261024_203703_054385_sensors.json.gz`
- stage13_0775_20261024_203703_054385: cluttered/revisit/moderate/clean,seed101;`results\data\stage13_0775_20261024_203703_054385_sensors.json.gz`
- stage13_0776_20261024_203703_054385: cluttered/revisit/moderate/clean,seed102;`results\data\stage13_0776_20261024_203703_054385_sensors.json.gz`
- stage13_0777_20261024_203703_054385: cluttered/revisit/moderate/clean,seed103;`results\data\stage13_0777_20261024_203703_054385_sensors.json.gz`
- stage13_0778_20261024_203703_054385: cluttered/revisit/moderate/clean,seed104;`results\data\stage13_0778_20261024_203703_054385_sensors.json.gz`
- stage13_0779_20261024_203703_054385: cluttered/revisit/moderate/clean,seed105;`results\data\stage13_0779_20261024_203703_054385_sensors.json.gz`
- stage13_0780_20261024_203703_054385: cluttered/random_walk/moderate/clean,seed101;`results\data\stage13_0780_20261024_203703_054385_sensors.json.gz`
- stage13_0781_20261024_203703_054385: cluttered/random_walk/moderate/clean,seed102;`results\data\stage13_0781_20261024_203703_054385_sensors.json.gz`
- stage13_0782_20261024_203703_054385: cluttered/random_walk/moderate/clean,seed103;`results\data\stage13_0782_20261024_203703_054385_sensors.json.gz`
- stage13_0783_20261024_203703_054385: cluttered/random_walk/moderate/clean,seed104;`results\data\stage13_0783_20261024_203703_054385_sensors.json.gz`
- stage13_0784_20261024_203703_054385: cluttered/random_walk/moderate/clean,seed105;`results\data\stage13_0784_20261024_203703_054385_sensors.json.gz`
- stage13_0785_20261024_203703_054385: cluttered/straight/sparse/clean,seed101;`results\data\stage13_0785_20261024_203703_054385_sensors.json.gz`
- stage13_0786_20261024_203703_054385: cluttered/straight/sparse/clean,seed102;`results\data\stage13_0786_20261024_203703_054385_sensors.json.gz`
- stage13_0787_20261024_203703_054385: cluttered/straight/sparse/clean,seed103;`results\data\stage13_0787_20261024_203703_054385_sensors.json.gz`
- stage13_0788_20261024_203703_054385: cluttered/straight/sparse/clean,seed104;`results\data\stage13_0788_20261024_203703_054385_sensors.json.gz`
- stage13_0789_20261024_203703_054385: cluttered/straight/sparse/clean,seed105;`results\data\stage13_0789_20261024_203703_054385_sensors.json.gz`
- stage13_0790_20261024_203703_054385: cluttered/straight/dense/clean,seed101;`results\data\stage13_0790_20261024_203703_054385_sensors.json.gz`
- stage13_0791_20261024_203703_054385: cluttered/straight/dense/clean,seed102;`results\data\stage13_0791_20261024_203703_054385_sensors.json.gz`
- stage13_0792_20261024_203703_054385: cluttered/straight/dense/clean,seed103;`results\data\stage13_0792_20261024_203703_054385_sensors.json.gz`
- stage13_0793_20261024_203703_054385: cluttered/straight/dense/clean,seed104;`results\data\stage13_0793_20261024_203703_054385_sensors.json.gz`
- stage13_0794_20261024_203703_054385: cluttered/straight/dense/clean,seed105;`results\data\stage13_0794_20261024_203703_054385_sensors.json.gz`
- stage13_0795_20261024_203703_054385: cluttered/straight/asymmetric/clean,seed101;`results\data\stage13_0795_20261024_203703_054385_sensors.json.gz`
- stage13_0796_20261024_203703_054385: cluttered/straight/asymmetric/clean,seed102;`results\data\stage13_0796_20261024_203703_054385_sensors.json.gz`
- stage13_0797_20261024_203703_054385: cluttered/straight/asymmetric/clean,seed103;`results\data\stage13_0797_20261024_203703_054385_sensors.json.gz`
- stage13_0798_20261024_203703_054385: cluttered/straight/asymmetric/clean,seed104;`results\data\stage13_0798_20261024_203703_054385_sensors.json.gz`
- stage13_0799_20261024_203703_054385: cluttered/straight/asymmetric/clean,seed105;`results\data\stage13_0799_20261024_203703_054385_sensors.json.gz`
- stage13_0800_20261024_203703_054385: cluttered/straight/weak_repetitive/clean,seed101;`results\data\stage13_0800_20261024_203703_054385_sensors.json.gz`
- stage13_0801_20261024_203703_054385: cluttered/straight/weak_repetitive/clean,seed102;`results\data\stage13_0801_20261024_203703_054385_sensors.json.gz`
- stage13_0802_20261024_203703_054385: cluttered/straight/weak_repetitive/clean,seed103;`results\data\stage13_0802_20261024_203703_054385_sensors.json.gz`
- stage13_0803_20261024_203703_054385: cluttered/straight/weak_repetitive/clean,seed104;`results\data\stage13_0803_20261024_203703_054385_sensors.json.gz`
- stage13_0804_20261024_203703_054385: cluttered/straight/weak_repetitive/clean,seed105;`results\data\stage13_0804_20261024_203703_054385_sensors.json.gz`
- stage13_0805_20261024_203703_054385: cluttered/straight/limited_visibility/clean,seed101;`results\data\stage13_0805_20261024_203703_054385_sensors.json.gz`
- stage13_0806_20261024_203703_054385: cluttered/straight/limited_visibility/clean,seed102;`results\data\stage13_0806_20261024_203703_054385_sensors.json.gz`
- stage13_0807_20261024_203703_054385: cluttered/straight/limited_visibility/clean,seed103;`results\data\stage13_0807_20261024_203703_054385_sensors.json.gz`
- stage13_0808_20261024_203703_054385: cluttered/straight/limited_visibility/clean,seed104;`results\data\stage13_0808_20261024_203703_054385_sensors.json.gz`
- stage13_0809_20261024_203703_054385: cluttered/straight/limited_visibility/clean,seed105;`results\data\stage13_0809_20261024_203703_054385_sensors.json.gz`
- stage13_0810_20261024_203703_054385: cluttered/straight/temporary_missing/clean,seed101;`results\data\stage13_0810_20261024_203703_054385_sensors.json.gz`
- stage13_0811_20261024_203703_054385: cluttered/straight/temporary_missing/clean,seed102;`results\data\stage13_0811_20261024_203703_054385_sensors.json.gz`
- stage13_0812_20261024_203703_054385: cluttered/straight/temporary_missing/clean,seed103;`results\data\stage13_0812_20261024_203703_054385_sensors.json.gz`
- stage13_0813_20261024_203703_054385: cluttered/straight/temporary_missing/clean,seed104;`results\data\stage13_0813_20261024_203703_054385_sensors.json.gz`
- stage13_0814_20261024_203703_054385: cluttered/straight/temporary_missing/clean,seed105;`results\data\stage13_0814_20261024_203703_054385_sensors.json.gz`
- stage13_0815_20261024_203703_054385: cluttered/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0815_20261024_203703_054385_sensors.json.gz`
- stage13_0816_20261024_203703_054385: cluttered/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0816_20261024_203703_054385_sensors.json.gz`
- stage13_0817_20261024_203703_054385: cluttered/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0817_20261024_203703_054385_sensors.json.gz`
- stage13_0818_20261024_203703_054385: cluttered/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0818_20261024_203703_054385_sensors.json.gz`
- stage13_0819_20261024_203703_054385: cluttered/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0819_20261024_203703_054385_sensors.json.gz`
- stage13_0820_20261024_203703_054385: cluttered/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0820_20261024_203703_054385_sensors.json.gz`
- stage13_0821_20261024_203703_054385: cluttered/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0821_20261024_203703_054385_sensors.json.gz`
- stage13_0822_20261024_203703_054385: cluttered/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0822_20261024_203703_054385_sensors.json.gz`
- stage13_0823_20261024_203703_054385: cluttered/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0823_20261024_203703_054385_sensors.json.gz`
- stage13_0824_20261024_203703_054385: cluttered/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0824_20261024_203703_054385_sensors.json.gz`
- stage13_0825_20261024_203703_054385: cluttered/straight/moderate/severe_combined,seed101;`results\data\stage13_0825_20261024_203703_054385_sensors.json.gz`
- stage13_0826_20261024_203703_054385: cluttered/straight/moderate/severe_combined,seed102;`results\data\stage13_0826_20261024_203703_054385_sensors.json.gz`
- stage13_0827_20261024_203703_054385: cluttered/straight/moderate/severe_combined,seed103;`results\data\stage13_0827_20261024_203703_054385_sensors.json.gz`
- stage13_0828_20261024_203703_054385: cluttered/straight/moderate/severe_combined,seed104;`results\data\stage13_0828_20261024_203703_054385_sensors.json.gz`
- stage13_0829_20261024_203703_054385: cluttered/straight/moderate/severe_combined,seed105;`results\data\stage13_0829_20261024_203703_054385_sensors.json.gz`
- stage13_0830_20261024_203703_054385: cluttered/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0830_20261024_203703_054385_sensors.json.gz`
- stage13_0831_20261024_203703_054385: cluttered/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0831_20261024_203703_054385_sensors.json.gz`
- stage13_0832_20261024_203703_054385: cluttered/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0832_20261024_203703_054385_sensors.json.gz`
- stage13_0833_20261024_203703_054385: cluttered/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0833_20261024_203703_054385_sensors.json.gz`
- stage13_0834_20261024_203703_054385: cluttered/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0834_20261024_203703_054385_sensors.json.gz`
- stage13_0835_20261024_203703_054385: cluttered/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0835_20261024_203703_054385_sensors.json.gz`
- stage13_0836_20261024_203703_054385: cluttered/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0836_20261024_203703_054385_sensors.json.gz`
- stage13_0837_20261024_203703_054385: cluttered/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0837_20261024_203703_054385_sensors.json.gz`
- stage13_0838_20261024_203703_054385: cluttered/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0838_20261024_203703_054385_sensors.json.gz`
- stage13_0839_20261024_203703_054385: cluttered/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0839_20261024_203703_054385_sensors.json.gz`
- stage13_0840_20261024_203703_054385: symmetric/straight/moderate/clean,seed101;`results\data\stage13_0840_20261024_203703_054385_sensors.json.gz`
- stage13_0841_20261024_203703_054385: symmetric/straight/moderate/clean,seed102;`results\data\stage13_0841_20261024_203703_054385_sensors.json.gz`
- stage13_0842_20261024_203703_054385: symmetric/straight/moderate/clean,seed103;`results\data\stage13_0842_20261024_203703_054385_sensors.json.gz`
- stage13_0843_20261024_203703_054385: symmetric/straight/moderate/clean,seed104;`results\data\stage13_0843_20261024_203703_054385_sensors.json.gz`
- stage13_0844_20261024_203703_054385: symmetric/straight/moderate/clean,seed105;`results\data\stage13_0844_20261024_203703_054385_sensors.json.gz`
- stage13_0845_20261024_203703_054385: symmetric/spin/moderate/clean,seed101;`results\data\stage13_0845_20261024_203703_054385_sensors.json.gz`
- stage13_0846_20261024_203703_054385: symmetric/spin/moderate/clean,seed102;`results\data\stage13_0846_20261024_203703_054385_sensors.json.gz`
- stage13_0847_20261024_203703_054385: symmetric/spin/moderate/clean,seed103;`results\data\stage13_0847_20261024_203703_054385_sensors.json.gz`
- stage13_0848_20261024_203703_054385: symmetric/spin/moderate/clean,seed104;`results\data\stage13_0848_20261024_203703_054385_sensors.json.gz`
- stage13_0849_20261024_203703_054385: symmetric/spin/moderate/clean,seed105;`results\data\stage13_0849_20261024_203703_054385_sensors.json.gz`
- stage13_0850_20261024_203703_054385: symmetric/circle/moderate/clean,seed101;`results\data\stage13_0850_20261024_203703_054385_sensors.json.gz`
- stage13_0851_20261024_203703_054385: symmetric/circle/moderate/clean,seed102;`results\data\stage13_0851_20261024_203703_054385_sensors.json.gz`
- stage13_0852_20261024_203703_054385: symmetric/circle/moderate/clean,seed103;`results\data\stage13_0852_20261024_203703_054385_sensors.json.gz`
- stage13_0853_20261024_203703_054385: symmetric/circle/moderate/clean,seed104;`results\data\stage13_0853_20261024_203703_054385_sensors.json.gz`
- stage13_0854_20261024_203703_054385: symmetric/circle/moderate/clean,seed105;`results\data\stage13_0854_20261024_203703_054385_sensors.json.gz`
- stage13_0855_20261024_203703_054385: symmetric/square/moderate/clean,seed101;`results\data\stage13_0855_20261024_203703_054385_sensors.json.gz`
- stage13_0856_20261024_203703_054385: symmetric/square/moderate/clean,seed102;`results\data\stage13_0856_20261024_203703_054385_sensors.json.gz`
- stage13_0857_20261024_203703_054385: symmetric/square/moderate/clean,seed103;`results\data\stage13_0857_20261024_203703_054385_sensors.json.gz`
- stage13_0858_20261024_203703_054385: symmetric/square/moderate/clean,seed104;`results\data\stage13_0858_20261024_203703_054385_sensors.json.gz`
- stage13_0859_20261024_203703_054385: symmetric/square/moderate/clean,seed105;`results\data\stage13_0859_20261024_203703_054385_sensors.json.gz`
- stage13_0860_20261024_203703_054385: symmetric/figure_eight/moderate/clean,seed101;`results\data\stage13_0860_20261024_203703_054385_sensors.json.gz`
- stage13_0861_20261024_203703_054385: symmetric/figure_eight/moderate/clean,seed102;`results\data\stage13_0861_20261024_203703_054385_sensors.json.gz`
- stage13_0862_20261024_203703_054385: symmetric/figure_eight/moderate/clean,seed103;`results\data\stage13_0862_20261024_203703_054385_sensors.json.gz`
- stage13_0863_20261024_203703_054385: symmetric/figure_eight/moderate/clean,seed104;`results\data\stage13_0863_20261024_203703_054385_sensors.json.gz`
- stage13_0864_20261024_203703_054385: symmetric/figure_eight/moderate/clean,seed105;`results\data\stage13_0864_20261024_203703_054385_sensors.json.gz`
- stage13_0865_20261024_203703_054385: symmetric/S_shape/moderate/clean,seed101;`results\data\stage13_0865_20261024_203703_054385_sensors.json.gz`
- stage13_0866_20261024_203703_054385: symmetric/S_shape/moderate/clean,seed102;`results\data\stage13_0866_20261024_203703_054385_sensors.json.gz`
- stage13_0867_20261024_203703_054385: symmetric/S_shape/moderate/clean,seed103;`results\data\stage13_0867_20261024_203703_054385_sensors.json.gz`
- stage13_0868_20261024_203703_054385: symmetric/S_shape/moderate/clean,seed104;`results\data\stage13_0868_20261024_203703_054385_sensors.json.gz`
- stage13_0869_20261024_203703_054385: symmetric/S_shape/moderate/clean,seed105;`results\data\stage13_0869_20261024_203703_054385_sensors.json.gz`
- stage13_0870_20261024_203703_054385: symmetric/zigzag/moderate/clean,seed101;`results\data\stage13_0870_20261024_203703_054385_sensors.json.gz`
- stage13_0871_20261024_203703_054385: symmetric/zigzag/moderate/clean,seed102;`results\data\stage13_0871_20261024_203703_054385_sensors.json.gz`
- stage13_0872_20261024_203703_054385: symmetric/zigzag/moderate/clean,seed103;`results\data\stage13_0872_20261024_203703_054385_sensors.json.gz`
- stage13_0873_20261024_203703_054385: symmetric/zigzag/moderate/clean,seed104;`results\data\stage13_0873_20261024_203703_054385_sensors.json.gz`
- stage13_0874_20261024_203703_054385: symmetric/zigzag/moderate/clean,seed105;`results\data\stage13_0874_20261024_203703_054385_sensors.json.gz`
- stage13_0875_20261024_203703_054385: symmetric/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0875_20261024_203703_054385_sensors.json.gz`
- stage13_0876_20261024_203703_054385: symmetric/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0876_20261024_203703_054385_sensors.json.gz`
- stage13_0877_20261024_203703_054385: symmetric/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0877_20261024_203703_054385_sensors.json.gz`
- stage13_0878_20261024_203703_054385: symmetric/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0878_20261024_203703_054385_sensors.json.gz`
- stage13_0879_20261024_203703_054385: symmetric/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0879_20261024_203703_054385_sensors.json.gz`
- stage13_0880_20261024_203703_054385: symmetric/repeated_turns/moderate/clean,seed101;`results\data\stage13_0880_20261024_203703_054385_sensors.json.gz`
- stage13_0881_20261024_203703_054385: symmetric/repeated_turns/moderate/clean,seed102;`results\data\stage13_0881_20261024_203703_054385_sensors.json.gz`
- stage13_0882_20261024_203703_054385: symmetric/repeated_turns/moderate/clean,seed103;`results\data\stage13_0882_20261024_203703_054385_sensors.json.gz`
- stage13_0883_20261024_203703_054385: symmetric/repeated_turns/moderate/clean,seed104;`results\data\stage13_0883_20261024_203703_054385_sensors.json.gz`
- stage13_0884_20261024_203703_054385: symmetric/repeated_turns/moderate/clean,seed105;`results\data\stage13_0884_20261024_203703_054385_sensors.json.gz`
- stage13_0885_20261024_203703_054385: symmetric/long_mixed/moderate/clean,seed101;`results\data\stage13_0885_20261024_203703_054385_sensors.json.gz`
- stage13_0886_20261024_203703_054385: symmetric/long_mixed/moderate/clean,seed102;`results\data\stage13_0886_20261024_203703_054385_sensors.json.gz`
- stage13_0887_20261024_203703_054385: symmetric/long_mixed/moderate/clean,seed103;`results\data\stage13_0887_20261024_203703_054385_sensors.json.gz`
- stage13_0888_20261024_203703_054385: symmetric/long_mixed/moderate/clean,seed104;`results\data\stage13_0888_20261024_203703_054385_sensors.json.gz`
- stage13_0889_20261024_203703_054385: symmetric/long_mixed/moderate/clean,seed105;`results\data\stage13_0889_20261024_203703_054385_sensors.json.gz`
- stage13_0890_20261024_203703_054385: symmetric/return_to_start/moderate/clean,seed101;`results\data\stage13_0890_20261024_203703_054385_sensors.json.gz`
- stage13_0891_20261024_203703_054385: symmetric/return_to_start/moderate/clean,seed102;`results\data\stage13_0891_20261024_203703_054385_sensors.json.gz`
- stage13_0892_20261024_203703_054385: symmetric/return_to_start/moderate/clean,seed103;`results\data\stage13_0892_20261024_203703_054385_sensors.json.gz`
- stage13_0893_20261024_203703_054385: symmetric/return_to_start/moderate/clean,seed104;`results\data\stage13_0893_20261024_203703_054385_sensors.json.gz`
- stage13_0894_20261024_203703_054385: symmetric/return_to_start/moderate/clean,seed105;`results\data\stage13_0894_20261024_203703_054385_sensors.json.gz`
- stage13_0895_20261024_203703_054385: symmetric/revisit/moderate/clean,seed101;`results\data\stage13_0895_20261024_203703_054385_sensors.json.gz`
- stage13_0896_20261024_203703_054385: symmetric/revisit/moderate/clean,seed102;`results\data\stage13_0896_20261024_203703_054385_sensors.json.gz`
- stage13_0897_20261024_203703_054385: symmetric/revisit/moderate/clean,seed103;`results\data\stage13_0897_20261024_203703_054385_sensors.json.gz`
- stage13_0898_20261024_203703_054385: symmetric/revisit/moderate/clean,seed104;`results\data\stage13_0898_20261024_203703_054385_sensors.json.gz`
- stage13_0899_20261024_203703_054385: symmetric/revisit/moderate/clean,seed105;`results\data\stage13_0899_20261024_203703_054385_sensors.json.gz`
- stage13_0900_20261024_203703_054385: symmetric/random_walk/moderate/clean,seed101;`results\data\stage13_0900_20261024_203703_054385_sensors.json.gz`
- stage13_0901_20261024_203703_054385: symmetric/random_walk/moderate/clean,seed102;`results\data\stage13_0901_20261024_203703_054385_sensors.json.gz`
- stage13_0902_20261024_203703_054385: symmetric/random_walk/moderate/clean,seed103;`results\data\stage13_0902_20261024_203703_054385_sensors.json.gz`
- stage13_0903_20261024_203703_054385: symmetric/random_walk/moderate/clean,seed104;`results\data\stage13_0903_20261024_203703_054385_sensors.json.gz`
- stage13_0904_20261024_203703_054385: symmetric/random_walk/moderate/clean,seed105;`results\data\stage13_0904_20261024_203703_054385_sensors.json.gz`
- stage13_0905_20261024_203703_054385: symmetric/straight/sparse/clean,seed101;`results\data\stage13_0905_20261024_203703_054385_sensors.json.gz`
- stage13_0906_20261024_203703_054385: symmetric/straight/sparse/clean,seed102;`results\data\stage13_0906_20261024_203703_054385_sensors.json.gz`
- stage13_0907_20261024_203703_054385: symmetric/straight/sparse/clean,seed103;`results\data\stage13_0907_20261024_203703_054385_sensors.json.gz`
- stage13_0908_20261024_203703_054385: symmetric/straight/sparse/clean,seed104;`results\data\stage13_0908_20261024_203703_054385_sensors.json.gz`
- stage13_0909_20261024_203703_054385: symmetric/straight/sparse/clean,seed105;`results\data\stage13_0909_20261024_203703_054385_sensors.json.gz`
- stage13_0910_20261024_203703_054385: symmetric/straight/dense/clean,seed101;`results\data\stage13_0910_20261024_203703_054385_sensors.json.gz`
- stage13_0911_20261024_203703_054385: symmetric/straight/dense/clean,seed102;`results\data\stage13_0911_20261024_203703_054385_sensors.json.gz`
- stage13_0912_20261024_203703_054385: symmetric/straight/dense/clean,seed103;`results\data\stage13_0912_20261024_203703_054385_sensors.json.gz`
- stage13_0913_20261024_203703_054385: symmetric/straight/dense/clean,seed104;`results\data\stage13_0913_20261024_203703_054385_sensors.json.gz`
- stage13_0914_20261024_203703_054385: symmetric/straight/dense/clean,seed105;`results\data\stage13_0914_20261024_203703_054385_sensors.json.gz`
- stage13_0915_20261024_203703_054385: symmetric/straight/asymmetric/clean,seed101;`results\data\stage13_0915_20261024_203703_054385_sensors.json.gz`
- stage13_0916_20261024_203703_054385: symmetric/straight/asymmetric/clean,seed102;`results\data\stage13_0916_20261024_203703_054385_sensors.json.gz`
- stage13_0917_20261024_203703_054385: symmetric/straight/asymmetric/clean,seed103;`results\data\stage13_0917_20261024_203703_054385_sensors.json.gz`
- stage13_0918_20261024_203703_054385: symmetric/straight/asymmetric/clean,seed104;`results\data\stage13_0918_20261024_203703_054385_sensors.json.gz`
- stage13_0919_20261024_203703_054385: symmetric/straight/asymmetric/clean,seed105;`results\data\stage13_0919_20261024_203703_054385_sensors.json.gz`
- stage13_0920_20261024_203703_054385: symmetric/straight/weak_repetitive/clean,seed101;`results\data\stage13_0920_20261024_203703_054385_sensors.json.gz`
- stage13_0921_20261024_203703_054385: symmetric/straight/weak_repetitive/clean,seed102;`results\data\stage13_0921_20261024_203703_054385_sensors.json.gz`
- stage13_0922_20261024_203703_054385: symmetric/straight/weak_repetitive/clean,seed103;`results\data\stage13_0922_20261024_203703_054385_sensors.json.gz`
- stage13_0923_20261024_203703_054385: symmetric/straight/weak_repetitive/clean,seed104;`results\data\stage13_0923_20261024_203703_054385_sensors.json.gz`
- stage13_0924_20261024_203703_054385: symmetric/straight/weak_repetitive/clean,seed105;`results\data\stage13_0924_20261024_203703_054385_sensors.json.gz`
- stage13_0925_20261024_203703_054385: symmetric/straight/limited_visibility/clean,seed101;`results\data\stage13_0925_20261024_203703_054385_sensors.json.gz`
- stage13_0926_20261024_203703_054385: symmetric/straight/limited_visibility/clean,seed102;`results\data\stage13_0926_20261024_203703_054385_sensors.json.gz`
- stage13_0927_20261024_203703_054385: symmetric/straight/limited_visibility/clean,seed103;`results\data\stage13_0927_20261024_203703_054385_sensors.json.gz`
- stage13_0928_20261024_203703_054385: symmetric/straight/limited_visibility/clean,seed104;`results\data\stage13_0928_20261024_203703_054385_sensors.json.gz`
- stage13_0929_20261024_203703_054385: symmetric/straight/limited_visibility/clean,seed105;`results\data\stage13_0929_20261024_203703_054385_sensors.json.gz`
- stage13_0930_20261024_203703_054385: symmetric/straight/temporary_missing/clean,seed101;`results\data\stage13_0930_20261024_203703_054385_sensors.json.gz`
- stage13_0931_20261024_203703_054385: symmetric/straight/temporary_missing/clean,seed102;`results\data\stage13_0931_20261024_203703_054385_sensors.json.gz`
- stage13_0932_20261024_203703_054385: symmetric/straight/temporary_missing/clean,seed103;`results\data\stage13_0932_20261024_203703_054385_sensors.json.gz`
- stage13_0933_20261024_203703_054385: symmetric/straight/temporary_missing/clean,seed104;`results\data\stage13_0933_20261024_203703_054385_sensors.json.gz`
- stage13_0934_20261024_203703_054385: symmetric/straight/temporary_missing/clean,seed105;`results\data\stage13_0934_20261024_203703_054385_sensors.json.gz`
- stage13_0935_20261024_203703_054385: symmetric/straight/moderate/encoder_calibration,seed101;`results\data\stage13_0935_20261024_203703_054385_sensors.json.gz`
- stage13_0936_20261024_203703_054385: symmetric/straight/moderate/encoder_calibration,seed102;`results\data\stage13_0936_20261024_203703_054385_sensors.json.gz`
- stage13_0937_20261024_203703_054385: symmetric/straight/moderate/encoder_calibration,seed103;`results\data\stage13_0937_20261024_203703_054385_sensors.json.gz`
- stage13_0938_20261024_203703_054385: symmetric/straight/moderate/encoder_calibration,seed104;`results\data\stage13_0938_20261024_203703_054385_sensors.json.gz`
- stage13_0939_20261024_203703_054385: symmetric/straight/moderate/encoder_calibration,seed105;`results\data\stage13_0939_20261024_203703_054385_sensors.json.gz`
- stage13_0940_20261024_203703_054385: symmetric/straight/moderate/symmetric_slip,seed101;`results\data\stage13_0940_20261024_203703_054385_sensors.json.gz`
- stage13_0941_20261024_203703_054385: symmetric/straight/moderate/symmetric_slip,seed102;`results\data\stage13_0941_20261024_203703_054385_sensors.json.gz`
- stage13_0942_20261024_203703_054385: symmetric/straight/moderate/symmetric_slip,seed103;`results\data\stage13_0942_20261024_203703_054385_sensors.json.gz`
- stage13_0943_20261024_203703_054385: symmetric/straight/moderate/symmetric_slip,seed104;`results\data\stage13_0943_20261024_203703_054385_sensors.json.gz`
- stage13_0944_20261024_203703_054385: symmetric/straight/moderate/symmetric_slip,seed105;`results\data\stage13_0944_20261024_203703_054385_sensors.json.gz`
- stage13_0945_20261024_203703_054385: symmetric/straight/moderate/severe_combined,seed101;`results\data\stage13_0945_20261024_203703_054385_sensors.json.gz`
- stage13_0946_20261024_203703_054385: symmetric/straight/moderate/severe_combined,seed102;`results\data\stage13_0946_20261024_203703_054385_sensors.json.gz`
- stage13_0947_20261024_203703_054385: symmetric/straight/moderate/severe_combined,seed103;`results\data\stage13_0947_20261024_203703_054385_sensors.json.gz`
- stage13_0948_20261024_203703_054385: symmetric/straight/moderate/severe_combined,seed104;`results\data\stage13_0948_20261024_203703_054385_sensors.json.gz`
- stage13_0949_20261024_203703_054385: symmetric/straight/moderate/severe_combined,seed105;`results\data\stage13_0949_20261024_203703_054385_sensors.json.gz`
- stage13_0950_20261024_203703_054385: symmetric/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_0950_20261024_203703_054385_sensors.json.gz`
- stage13_0951_20261024_203703_054385: symmetric/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_0951_20261024_203703_054385_sensors.json.gz`
- stage13_0952_20261024_203703_054385: symmetric/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_0952_20261024_203703_054385_sensors.json.gz`
- stage13_0953_20261024_203703_054385: symmetric/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_0953_20261024_203703_054385_sensors.json.gz`
- stage13_0954_20261024_203703_054385: symmetric/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_0954_20261024_203703_054385_sensors.json.gz`
- stage13_0955_20261024_203703_054385: symmetric/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_0955_20261024_203703_054385_sensors.json.gz`
- stage13_0956_20261024_203703_054385: symmetric/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_0956_20261024_203703_054385_sensors.json.gz`
- stage13_0957_20261024_203703_054385: symmetric/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_0957_20261024_203703_054385_sensors.json.gz`
- stage13_0958_20261024_203703_054385: symmetric/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_0958_20261024_203703_054385_sensors.json.gz`
- stage13_0959_20261024_203703_054385: symmetric/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_0959_20261024_203703_054385_sensors.json.gz`
- stage13_0960_20261024_203703_054385: complex_loop/straight/moderate/clean,seed101;`results\data\stage13_0960_20261024_203703_054385_sensors.json.gz`
- stage13_0961_20261024_203703_054385: complex_loop/straight/moderate/clean,seed102;`results\data\stage13_0961_20261024_203703_054385_sensors.json.gz`
- stage13_0962_20261024_203703_054385: complex_loop/straight/moderate/clean,seed103;`results\data\stage13_0962_20261024_203703_054385_sensors.json.gz`
- stage13_0963_20261024_203703_054385: complex_loop/straight/moderate/clean,seed104;`results\data\stage13_0963_20261024_203703_054385_sensors.json.gz`
- stage13_0964_20261024_203703_054385: complex_loop/straight/moderate/clean,seed105;`results\data\stage13_0964_20261024_203703_054385_sensors.json.gz`
- stage13_0965_20261024_203703_054385: complex_loop/spin/moderate/clean,seed101;`results\data\stage13_0965_20261024_203703_054385_sensors.json.gz`
- stage13_0966_20261024_203703_054385: complex_loop/spin/moderate/clean,seed102;`results\data\stage13_0966_20261024_203703_054385_sensors.json.gz`
- stage13_0967_20261024_203703_054385: complex_loop/spin/moderate/clean,seed103;`results\data\stage13_0967_20261024_203703_054385_sensors.json.gz`
- stage13_0968_20261024_203703_054385: complex_loop/spin/moderate/clean,seed104;`results\data\stage13_0968_20261024_203703_054385_sensors.json.gz`
- stage13_0969_20261024_203703_054385: complex_loop/spin/moderate/clean,seed105;`results\data\stage13_0969_20261024_203703_054385_sensors.json.gz`
- stage13_0970_20261024_203703_054385: complex_loop/circle/moderate/clean,seed101;`results\data\stage13_0970_20261024_203703_054385_sensors.json.gz`
- stage13_0971_20261024_203703_054385: complex_loop/circle/moderate/clean,seed102;`results\data\stage13_0971_20261024_203703_054385_sensors.json.gz`
- stage13_0972_20261024_203703_054385: complex_loop/circle/moderate/clean,seed103;`results\data\stage13_0972_20261024_203703_054385_sensors.json.gz`
- stage13_0973_20261024_203703_054385: complex_loop/circle/moderate/clean,seed104;`results\data\stage13_0973_20261024_203703_054385_sensors.json.gz`
- stage13_0974_20261024_203703_054385: complex_loop/circle/moderate/clean,seed105;`results\data\stage13_0974_20261024_203703_054385_sensors.json.gz`
- stage13_0975_20261024_203703_054385: complex_loop/square/moderate/clean,seed101;`results\data\stage13_0975_20261024_203703_054385_sensors.json.gz`
- stage13_0976_20261024_203703_054385: complex_loop/square/moderate/clean,seed102;`results\data\stage13_0976_20261024_203703_054385_sensors.json.gz`
- stage13_0977_20261024_203703_054385: complex_loop/square/moderate/clean,seed103;`results\data\stage13_0977_20261024_203703_054385_sensors.json.gz`
- stage13_0978_20261024_203703_054385: complex_loop/square/moderate/clean,seed104;`results\data\stage13_0978_20261024_203703_054385_sensors.json.gz`
- stage13_0979_20261024_203703_054385: complex_loop/square/moderate/clean,seed105;`results\data\stage13_0979_20261024_203703_054385_sensors.json.gz`
- stage13_0980_20261024_203703_054385: complex_loop/figure_eight/moderate/clean,seed101;`results\data\stage13_0980_20261024_203703_054385_sensors.json.gz`
- stage13_0981_20261024_203703_054385: complex_loop/figure_eight/moderate/clean,seed102;`results\data\stage13_0981_20261024_203703_054385_sensors.json.gz`
- stage13_0982_20261024_203703_054385: complex_loop/figure_eight/moderate/clean,seed103;`results\data\stage13_0982_20261024_203703_054385_sensors.json.gz`
- stage13_0983_20261024_203703_054385: complex_loop/figure_eight/moderate/clean,seed104;`results\data\stage13_0983_20261024_203703_054385_sensors.json.gz`
- stage13_0984_20261024_203703_054385: complex_loop/figure_eight/moderate/clean,seed105;`results\data\stage13_0984_20261024_203703_054385_sensors.json.gz`
- stage13_0985_20261024_203703_054385: complex_loop/S_shape/moderate/clean,seed101;`results\data\stage13_0985_20261024_203703_054385_sensors.json.gz`
- stage13_0986_20261024_203703_054385: complex_loop/S_shape/moderate/clean,seed102;`results\data\stage13_0986_20261024_203703_054385_sensors.json.gz`
- stage13_0987_20261024_203703_054385: complex_loop/S_shape/moderate/clean,seed103;`results\data\stage13_0987_20261024_203703_054385_sensors.json.gz`
- stage13_0988_20261024_203703_054385: complex_loop/S_shape/moderate/clean,seed104;`results\data\stage13_0988_20261024_203703_054385_sensors.json.gz`
- stage13_0989_20261024_203703_054385: complex_loop/S_shape/moderate/clean,seed105;`results\data\stage13_0989_20261024_203703_054385_sensors.json.gz`
- stage13_0990_20261024_203703_054385: complex_loop/zigzag/moderate/clean,seed101;`results\data\stage13_0990_20261024_203703_054385_sensors.json.gz`
- stage13_0991_20261024_203703_054385: complex_loop/zigzag/moderate/clean,seed102;`results\data\stage13_0991_20261024_203703_054385_sensors.json.gz`
- stage13_0992_20261024_203703_054385: complex_loop/zigzag/moderate/clean,seed103;`results\data\stage13_0992_20261024_203703_054385_sensors.json.gz`
- stage13_0993_20261024_203703_054385: complex_loop/zigzag/moderate/clean,seed104;`results\data\stage13_0993_20261024_203703_054385_sensors.json.gz`
- stage13_0994_20261024_203703_054385: complex_loop/zigzag/moderate/clean,seed105;`results\data\stage13_0994_20261024_203703_054385_sensors.json.gz`
- stage13_0995_20261024_203703_054385: complex_loop/corridor_traversal/moderate/clean,seed101;`results\data\stage13_0995_20261024_203703_054385_sensors.json.gz`
- stage13_0996_20261024_203703_054385: complex_loop/corridor_traversal/moderate/clean,seed102;`results\data\stage13_0996_20261024_203703_054385_sensors.json.gz`
- stage13_0997_20261024_203703_054385: complex_loop/corridor_traversal/moderate/clean,seed103;`results\data\stage13_0997_20261024_203703_054385_sensors.json.gz`
- stage13_0998_20261024_203703_054385: complex_loop/corridor_traversal/moderate/clean,seed104;`results\data\stage13_0998_20261024_203703_054385_sensors.json.gz`
- stage13_0999_20261024_203703_054385: complex_loop/corridor_traversal/moderate/clean,seed105;`results\data\stage13_0999_20261024_203703_054385_sensors.json.gz`
- stage13_1000_20261024_203703_054385: complex_loop/repeated_turns/moderate/clean,seed101;`results\data\stage13_1000_20261024_203703_054385_sensors.json.gz`
- stage13_1001_20261024_203703_054385: complex_loop/repeated_turns/moderate/clean,seed102;`results\data\stage13_1001_20261024_203703_054385_sensors.json.gz`
- stage13_1002_20261024_203703_054385: complex_loop/repeated_turns/moderate/clean,seed103;`results\data\stage13_1002_20261024_203703_054385_sensors.json.gz`
- stage13_1003_20261024_203703_054385: complex_loop/repeated_turns/moderate/clean,seed104;`results\data\stage13_1003_20261024_203703_054385_sensors.json.gz`
- stage13_1004_20261024_203703_054385: complex_loop/repeated_turns/moderate/clean,seed105;`results\data\stage13_1004_20261024_203703_054385_sensors.json.gz`
- stage13_1005_20261024_203703_054385: complex_loop/long_mixed/moderate/clean,seed101;`results\data\stage13_1005_20261024_203703_054385_sensors.json.gz`
- stage13_1006_20261024_203703_054385: complex_loop/long_mixed/moderate/clean,seed102;`results\data\stage13_1006_20261024_203703_054385_sensors.json.gz`
- stage13_1007_20261024_203703_054385: complex_loop/long_mixed/moderate/clean,seed103;`results\data\stage13_1007_20261024_203703_054385_sensors.json.gz`
- stage13_1008_20261024_203703_054385: complex_loop/long_mixed/moderate/clean,seed104;`results\data\stage13_1008_20261024_203703_054385_sensors.json.gz`
- stage13_1009_20261024_203703_054385: complex_loop/long_mixed/moderate/clean,seed105;`results\data\stage13_1009_20261024_203703_054385_sensors.json.gz`
- stage13_1010_20261024_203703_054385: complex_loop/return_to_start/moderate/clean,seed101;`results\data\stage13_1010_20261024_203703_054385_sensors.json.gz`
- stage13_1011_20261024_203703_054385: complex_loop/return_to_start/moderate/clean,seed102;`results\data\stage13_1011_20261024_203703_054385_sensors.json.gz`
- stage13_1012_20261024_203703_054385: complex_loop/return_to_start/moderate/clean,seed103;`results\data\stage13_1012_20261024_203703_054385_sensors.json.gz`
- stage13_1013_20261024_203703_054385: complex_loop/return_to_start/moderate/clean,seed104;`results\data\stage13_1013_20261024_203703_054385_sensors.json.gz`
- stage13_1014_20261024_203703_054385: complex_loop/return_to_start/moderate/clean,seed105;`results\data\stage13_1014_20261024_203703_054385_sensors.json.gz`
- stage13_1015_20261024_203703_054385: complex_loop/revisit/moderate/clean,seed101;`results\data\stage13_1015_20261024_203703_054385_sensors.json.gz`
- stage13_1016_20261024_203703_054385: complex_loop/revisit/moderate/clean,seed102;`results\data\stage13_1016_20261024_203703_054385_sensors.json.gz`
- stage13_1017_20261024_203703_054385: complex_loop/revisit/moderate/clean,seed103;`results\data\stage13_1017_20261024_203703_054385_sensors.json.gz`
- stage13_1018_20261024_203703_054385: complex_loop/revisit/moderate/clean,seed104;`results\data\stage13_1018_20261024_203703_054385_sensors.json.gz`
- stage13_1019_20261024_203703_054385: complex_loop/revisit/moderate/clean,seed105;`results\data\stage13_1019_20261024_203703_054385_sensors.json.gz`
- stage13_1020_20261024_203703_054385: complex_loop/random_walk/moderate/clean,seed101;`results\data\stage13_1020_20261024_203703_054385_sensors.json.gz`
- stage13_1021_20261024_203703_054385: complex_loop/random_walk/moderate/clean,seed102;`results\data\stage13_1021_20261024_203703_054385_sensors.json.gz`
- stage13_1022_20261024_203703_054385: complex_loop/random_walk/moderate/clean,seed103;`results\data\stage13_1022_20261024_203703_054385_sensors.json.gz`
- stage13_1023_20261024_203703_054385: complex_loop/random_walk/moderate/clean,seed104;`results\data\stage13_1023_20261024_203703_054385_sensors.json.gz`
- stage13_1024_20261024_203703_054385: complex_loop/random_walk/moderate/clean,seed105;`results\data\stage13_1024_20261024_203703_054385_sensors.json.gz`
- stage13_1025_20261024_203703_054385: complex_loop/straight/sparse/clean,seed101;`results\data\stage13_1025_20261024_203703_054385_sensors.json.gz`
- stage13_1026_20261024_203703_054385: complex_loop/straight/sparse/clean,seed102;`results\data\stage13_1026_20261024_203703_054385_sensors.json.gz`
- stage13_1027_20261024_203703_054385: complex_loop/straight/sparse/clean,seed103;`results\data\stage13_1027_20261024_203703_054385_sensors.json.gz`
- stage13_1028_20261024_203703_054385: complex_loop/straight/sparse/clean,seed104;`results\data\stage13_1028_20261024_203703_054385_sensors.json.gz`
- stage13_1029_20261024_203703_054385: complex_loop/straight/sparse/clean,seed105;`results\data\stage13_1029_20261024_203703_054385_sensors.json.gz`
- stage13_1030_20261024_203703_054385: complex_loop/straight/dense/clean,seed101;`results\data\stage13_1030_20261024_203703_054385_sensors.json.gz`
- stage13_1031_20261024_203703_054385: complex_loop/straight/dense/clean,seed102;`results\data\stage13_1031_20261024_203703_054385_sensors.json.gz`
- stage13_1032_20261024_203703_054385: complex_loop/straight/dense/clean,seed103;`results\data\stage13_1032_20261024_203703_054385_sensors.json.gz`
- stage13_1033_20261024_203703_054385: complex_loop/straight/dense/clean,seed104;`results\data\stage13_1033_20261024_203703_054385_sensors.json.gz`
- stage13_1034_20261024_203703_054385: complex_loop/straight/dense/clean,seed105;`results\data\stage13_1034_20261024_203703_054385_sensors.json.gz`
- stage13_1035_20261024_203703_054385: complex_loop/straight/asymmetric/clean,seed101;`results\data\stage13_1035_20261024_203703_054385_sensors.json.gz`
- stage13_1036_20261024_203703_054385: complex_loop/straight/asymmetric/clean,seed102;`results\data\stage13_1036_20261024_203703_054385_sensors.json.gz`
- stage13_1037_20261024_203703_054385: complex_loop/straight/asymmetric/clean,seed103;`results\data\stage13_1037_20261024_203703_054385_sensors.json.gz`
- stage13_1038_20261024_203703_054385: complex_loop/straight/asymmetric/clean,seed104;`results\data\stage13_1038_20261024_203703_054385_sensors.json.gz`
- stage13_1039_20261024_203703_054385: complex_loop/straight/asymmetric/clean,seed105;`results\data\stage13_1039_20261024_203703_054385_sensors.json.gz`
- stage13_1040_20261024_203703_054385: complex_loop/straight/weak_repetitive/clean,seed101;`results\data\stage13_1040_20261024_203703_054385_sensors.json.gz`
- stage13_1041_20261024_203703_054385: complex_loop/straight/weak_repetitive/clean,seed102;`results\data\stage13_1041_20261024_203703_054385_sensors.json.gz`
- stage13_1042_20261024_203703_054385: complex_loop/straight/weak_repetitive/clean,seed103;`results\data\stage13_1042_20261024_203703_054385_sensors.json.gz`
- stage13_1043_20261024_203703_054385: complex_loop/straight/weak_repetitive/clean,seed104;`results\data\stage13_1043_20261024_203703_054385_sensors.json.gz`
- stage13_1044_20261024_203703_054385: complex_loop/straight/weak_repetitive/clean,seed105;`results\data\stage13_1044_20261024_203703_054385_sensors.json.gz`
- stage13_1045_20261024_203703_054385: complex_loop/straight/limited_visibility/clean,seed101;`results\data\stage13_1045_20261024_203703_054385_sensors.json.gz`
- stage13_1046_20261024_203703_054385: complex_loop/straight/limited_visibility/clean,seed102;`results\data\stage13_1046_20261024_203703_054385_sensors.json.gz`
- stage13_1047_20261024_203703_054385: complex_loop/straight/limited_visibility/clean,seed103;`results\data\stage13_1047_20261024_203703_054385_sensors.json.gz`
- stage13_1048_20261024_203703_054385: complex_loop/straight/limited_visibility/clean,seed104;`results\data\stage13_1048_20261024_203703_054385_sensors.json.gz`
- stage13_1049_20261024_203703_054385: complex_loop/straight/limited_visibility/clean,seed105;`results\data\stage13_1049_20261024_203703_054385_sensors.json.gz`
- stage13_1050_20261024_203703_054385: complex_loop/straight/temporary_missing/clean,seed101;`results\data\stage13_1050_20261024_203703_054385_sensors.json.gz`
- stage13_1051_20261024_203703_054385: complex_loop/straight/temporary_missing/clean,seed102;`results\data\stage13_1051_20261024_203703_054385_sensors.json.gz`
- stage13_1052_20261024_203703_054385: complex_loop/straight/temporary_missing/clean,seed103;`results\data\stage13_1052_20261024_203703_054385_sensors.json.gz`
- stage13_1053_20261024_203703_054385: complex_loop/straight/temporary_missing/clean,seed104;`results\data\stage13_1053_20261024_203703_054385_sensors.json.gz`
- stage13_1054_20261024_203703_054385: complex_loop/straight/temporary_missing/clean,seed105;`results\data\stage13_1054_20261024_203703_054385_sensors.json.gz`
- stage13_1055_20261024_203703_054385: complex_loop/straight/moderate/encoder_calibration,seed101;`results\data\stage13_1055_20261024_203703_054385_sensors.json.gz`
- stage13_1056_20261024_203703_054385: complex_loop/straight/moderate/encoder_calibration,seed102;`results\data\stage13_1056_20261024_203703_054385_sensors.json.gz`
- stage13_1057_20261024_203703_054385: complex_loop/straight/moderate/encoder_calibration,seed103;`results\data\stage13_1057_20261024_203703_054385_sensors.json.gz`
- stage13_1058_20261024_203703_054385: complex_loop/straight/moderate/encoder_calibration,seed104;`results\data\stage13_1058_20261024_203703_054385_sensors.json.gz`
- stage13_1059_20261024_203703_054385: complex_loop/straight/moderate/encoder_calibration,seed105;`results\data\stage13_1059_20261024_203703_054385_sensors.json.gz`
- stage13_1060_20261024_203703_054385: complex_loop/straight/moderate/symmetric_slip,seed101;`results\data\stage13_1060_20261024_203703_054385_sensors.json.gz`
- stage13_1061_20261024_203703_054385: complex_loop/straight/moderate/symmetric_slip,seed102;`results\data\stage13_1061_20261024_203703_054385_sensors.json.gz`
- stage13_1062_20261024_203703_054385: complex_loop/straight/moderate/symmetric_slip,seed103;`results\data\stage13_1062_20261024_203703_054385_sensors.json.gz`
- stage13_1063_20261024_203703_054385: complex_loop/straight/moderate/symmetric_slip,seed104;`results\data\stage13_1063_20261024_203703_054385_sensors.json.gz`
- stage13_1064_20261024_203703_054385: complex_loop/straight/moderate/symmetric_slip,seed105;`results\data\stage13_1064_20261024_203703_054385_sensors.json.gz`
- stage13_1065_20261024_203703_054385: complex_loop/straight/moderate/severe_combined,seed101;`results\data\stage13_1065_20261024_203703_054385_sensors.json.gz`
- stage13_1066_20261024_203703_054385: complex_loop/straight/moderate/severe_combined,seed102;`results\data\stage13_1066_20261024_203703_054385_sensors.json.gz`
- stage13_1067_20261024_203703_054385: complex_loop/straight/moderate/severe_combined,seed103;`results\data\stage13_1067_20261024_203703_054385_sensors.json.gz`
- stage13_1068_20261024_203703_054385: complex_loop/straight/moderate/severe_combined,seed104;`results\data\stage13_1068_20261024_203703_054385_sensors.json.gz`
- stage13_1069_20261024_203703_054385: complex_loop/straight/moderate/severe_combined,seed105;`results\data\stage13_1069_20261024_203703_054385_sensors.json.gz`
- stage13_1070_20261024_203703_054385: complex_loop/long_mixed/moderate/triple_failure,seed101;`results\data\stage13_1070_20261024_203703_054385_sensors.json.gz`
- stage13_1071_20261024_203703_054385: complex_loop/long_mixed/moderate/triple_failure,seed102;`results\data\stage13_1071_20261024_203703_054385_sensors.json.gz`
- stage13_1072_20261024_203703_054385: complex_loop/long_mixed/moderate/triple_failure,seed103;`results\data\stage13_1072_20261024_203703_054385_sensors.json.gz`
- stage13_1073_20261024_203703_054385: complex_loop/long_mixed/moderate/triple_failure,seed104;`results\data\stage13_1073_20261024_203703_054385_sensors.json.gz`
- stage13_1074_20261024_203703_054385: complex_loop/long_mixed/moderate/triple_failure,seed105;`results\data\stage13_1074_20261024_203703_054385_sensors.json.gz`
- stage13_1075_20261024_203703_054385: complex_loop/long_mixed/moderate/temporary_multi_recovery,seed101;`results\data\stage13_1075_20261024_203703_054385_sensors.json.gz`
- stage13_1076_20261024_203703_054385: complex_loop/long_mixed/moderate/temporary_multi_recovery,seed102;`results\data\stage13_1076_20261024_203703_054385_sensors.json.gz`
- stage13_1077_20261024_203703_054385: complex_loop/long_mixed/moderate/temporary_multi_recovery,seed103;`results\data\stage13_1077_20261024_203703_054385_sensors.json.gz`
- stage13_1078_20261024_203703_054385: complex_loop/long_mixed/moderate/temporary_multi_recovery,seed104;`results\data\stage13_1078_20261024_203703_054385_sensors.json.gz`
- stage13_1079_20261024_203703_054385: complex_loop/long_mixed/moderate/temporary_multi_recovery,seed105;`results\data\stage13_1079_20261024_203703_054385_sensors.json.gz`
- stage13_1080_20261024_203703_054385: open_sparse/spin/moderate/encoder_calibration,seed101;`results\data\stage13_1080_20261024_203703_054385_sensors.json.gz`
- stage13_1081_20261024_203703_054385: open_sparse/spin/moderate/encoder_calibration,seed102;`results\data\stage13_1081_20261024_203703_054385_sensors.json.gz`
- stage13_1082_20261024_203703_054385: open_sparse/spin/moderate/encoder_calibration,seed103;`results\data\stage13_1082_20261024_203703_054385_sensors.json.gz`
- stage13_1083_20261024_203703_054385: open_sparse/spin/moderate/encoder_calibration,seed104;`results\data\stage13_1083_20261024_203703_054385_sensors.json.gz`
- stage13_1084_20261024_203703_054385: open_sparse/spin/moderate/encoder_calibration,seed105;`results\data\stage13_1084_20261024_203703_054385_sensors.json.gz`
- stage13_1085_20261024_203703_054385: open_sparse/spin/moderate/symmetric_slip,seed101;`results\data\stage13_1085_20261024_203703_054385_sensors.json.gz`
- stage13_1086_20261024_203703_054385: open_sparse/spin/moderate/symmetric_slip,seed102;`results\data\stage13_1086_20261024_203703_054385_sensors.json.gz`
- stage13_1087_20261024_203703_054385: open_sparse/spin/moderate/symmetric_slip,seed103;`results\data\stage13_1087_20261024_203703_054385_sensors.json.gz`
- stage13_1088_20261024_203703_054385: open_sparse/spin/moderate/symmetric_slip,seed104;`results\data\stage13_1088_20261024_203703_054385_sensors.json.gz`
- stage13_1089_20261024_203703_054385: open_sparse/spin/moderate/symmetric_slip,seed105;`results\data\stage13_1089_20261024_203703_054385_sensors.json.gz`
- stage13_1090_20261024_203703_054385: open_sparse/circle/moderate/encoder_calibration,seed101;`results\data\stage13_1090_20261024_203703_054385_sensors.json.gz`
- stage13_1091_20261024_203703_054385: open_sparse/circle/moderate/encoder_calibration,seed102;`results\data\stage13_1091_20261024_203703_054385_sensors.json.gz`
- stage13_1092_20261024_203703_054385: open_sparse/circle/moderate/encoder_calibration,seed103;`results\data\stage13_1092_20261024_203703_054385_sensors.json.gz`
- stage13_1093_20261024_203703_054385: open_sparse/circle/moderate/encoder_calibration,seed104;`results\data\stage13_1093_20261024_203703_054385_sensors.json.gz`
- stage13_1094_20261024_203703_054385: open_sparse/circle/moderate/encoder_calibration,seed105;`results\data\stage13_1094_20261024_203703_054385_sensors.json.gz`
- stage13_1095_20261024_203703_054385: open_sparse/circle/moderate/symmetric_slip,seed101;`results\data\stage13_1095_20261024_203703_054385_sensors.json.gz`
- stage13_1096_20261024_203703_054385: open_sparse/circle/moderate/symmetric_slip,seed102;`results\data\stage13_1096_20261024_203703_054385_sensors.json.gz`
- stage13_1097_20261024_203703_054385: open_sparse/circle/moderate/symmetric_slip,seed103;`results\data\stage13_1097_20261024_203703_054385_sensors.json.gz`
- stage13_1098_20261024_203703_054385: open_sparse/circle/moderate/symmetric_slip,seed104;`results\data\stage13_1098_20261024_203703_054385_sensors.json.gz`
- stage13_1099_20261024_203703_054385: open_sparse/circle/moderate/symmetric_slip,seed105;`results\data\stage13_1099_20261024_203703_054385_sensors.json.gz`
- stage13_1100_20261024_203703_054385: open_sparse/square/moderate/encoder_calibration,seed101;`results\data\stage13_1100_20261024_203703_054385_sensors.json.gz`
- stage13_1101_20261024_203703_054385: open_sparse/square/moderate/encoder_calibration,seed102;`results\data\stage13_1101_20261024_203703_054385_sensors.json.gz`
- stage13_1102_20261024_203703_054385: open_sparse/square/moderate/encoder_calibration,seed103;`results\data\stage13_1102_20261024_203703_054385_sensors.json.gz`
- stage13_1103_20261024_203703_054385: open_sparse/square/moderate/encoder_calibration,seed104;`results\data\stage13_1103_20261024_203703_054385_sensors.json.gz`
- stage13_1104_20261024_203703_054385: open_sparse/square/moderate/encoder_calibration,seed105;`results\data\stage13_1104_20261024_203703_054385_sensors.json.gz`
- stage13_1105_20261024_203703_054385: open_sparse/square/moderate/symmetric_slip,seed101;`results\data\stage13_1105_20261024_203703_054385_sensors.json.gz`
- stage13_1106_20261024_203703_054385: open_sparse/square/moderate/symmetric_slip,seed102;`results\data\stage13_1106_20261024_203703_054385_sensors.json.gz`
- stage13_1107_20261024_203703_054385: open_sparse/square/moderate/symmetric_slip,seed103;`results\data\stage13_1107_20261024_203703_054385_sensors.json.gz`
- stage13_1108_20261024_203703_054385: open_sparse/square/moderate/symmetric_slip,seed104;`results\data\stage13_1108_20261024_203703_054385_sensors.json.gz`
- stage13_1109_20261024_203703_054385: open_sparse/square/moderate/symmetric_slip,seed105;`results\data\stage13_1109_20261024_203703_054385_sensors.json.gz`
- stage13_1110_20261024_203703_054385: open_sparse/figure_eight/moderate/encoder_calibration,seed101;`results\data\stage13_1110_20261024_203703_054385_sensors.json.gz`
- stage13_1111_20261024_203703_054385: open_sparse/figure_eight/moderate/encoder_calibration,seed102;`results\data\stage13_1111_20261024_203703_054385_sensors.json.gz`
- stage13_1112_20261024_203703_054385: open_sparse/figure_eight/moderate/encoder_calibration,seed103;`results\data\stage13_1112_20261024_203703_054385_sensors.json.gz`
- stage13_1113_20261024_203703_054385: open_sparse/figure_eight/moderate/encoder_calibration,seed104;`results\data\stage13_1113_20261024_203703_054385_sensors.json.gz`
- stage13_1114_20261024_203703_054385: open_sparse/figure_eight/moderate/encoder_calibration,seed105;`results\data\stage13_1114_20261024_203703_054385_sensors.json.gz`
- stage13_1115_20261024_203703_054385: open_sparse/figure_eight/moderate/symmetric_slip,seed101;`results\data\stage13_1115_20261024_203703_054385_sensors.json.gz`
- stage13_1116_20261024_203703_054385: open_sparse/figure_eight/moderate/symmetric_slip,seed102;`results\data\stage13_1116_20261024_203703_054385_sensors.json.gz`
- stage13_1117_20261024_203703_054385: open_sparse/figure_eight/moderate/symmetric_slip,seed103;`results\data\stage13_1117_20261024_203703_054385_sensors.json.gz`
- stage13_1118_20261024_203703_054385: open_sparse/figure_eight/moderate/symmetric_slip,seed104;`results\data\stage13_1118_20261024_203703_054385_sensors.json.gz`
- stage13_1119_20261024_203703_054385: open_sparse/figure_eight/moderate/symmetric_slip,seed105;`results\data\stage13_1119_20261024_203703_054385_sensors.json.gz`
- stage13_1120_20261024_203703_054385: open_sparse/S_shape/moderate/encoder_calibration,seed101;`results\data\stage13_1120_20261024_203703_054385_sensors.json.gz`
- stage13_1121_20261024_203703_054385: open_sparse/S_shape/moderate/encoder_calibration,seed102;`results\data\stage13_1121_20261024_203703_054385_sensors.json.gz`
- stage13_1122_20261024_203703_054385: open_sparse/S_shape/moderate/encoder_calibration,seed103;`results\data\stage13_1122_20261024_203703_054385_sensors.json.gz`
- stage13_1123_20261024_203703_054385: open_sparse/S_shape/moderate/encoder_calibration,seed104;`results\data\stage13_1123_20261024_203703_054385_sensors.json.gz`
- stage13_1124_20261024_203703_054385: open_sparse/S_shape/moderate/encoder_calibration,seed105;`results\data\stage13_1124_20261024_203703_054385_sensors.json.gz`
- stage13_1125_20261024_203703_054385: open_sparse/S_shape/moderate/symmetric_slip,seed101;`results\data\stage13_1125_20261024_203703_054385_sensors.json.gz`
- stage13_1126_20261024_203703_054385: open_sparse/S_shape/moderate/symmetric_slip,seed102;`results\data\stage13_1126_20261024_203703_054385_sensors.json.gz`
- stage13_1127_20261024_203703_054385: open_sparse/S_shape/moderate/symmetric_slip,seed103;`results\data\stage13_1127_20261024_203703_054385_sensors.json.gz`
- stage13_1128_20261024_203703_054385: open_sparse/S_shape/moderate/symmetric_slip,seed104;`results\data\stage13_1128_20261024_203703_054385_sensors.json.gz`
- stage13_1129_20261024_203703_054385: open_sparse/S_shape/moderate/symmetric_slip,seed105;`results\data\stage13_1129_20261024_203703_054385_sensors.json.gz`
- stage13_1130_20261024_203703_054385: open_sparse/zigzag/moderate/encoder_calibration,seed101;`results\data\stage13_1130_20261024_203703_054385_sensors.json.gz`
- stage13_1131_20261024_203703_054385: open_sparse/zigzag/moderate/encoder_calibration,seed102;`results\data\stage13_1131_20261024_203703_054385_sensors.json.gz`
- stage13_1132_20261024_203703_054385: open_sparse/zigzag/moderate/encoder_calibration,seed103;`results\data\stage13_1132_20261024_203703_054385_sensors.json.gz`
- stage13_1133_20261024_203703_054385: open_sparse/zigzag/moderate/encoder_calibration,seed104;`results\data\stage13_1133_20261024_203703_054385_sensors.json.gz`
- stage13_1134_20261024_203703_054385: open_sparse/zigzag/moderate/encoder_calibration,seed105;`results\data\stage13_1134_20261024_203703_054385_sensors.json.gz`
- stage13_1135_20261024_203703_054385: open_sparse/zigzag/moderate/symmetric_slip,seed101;`results\data\stage13_1135_20261024_203703_054385_sensors.json.gz`
- stage13_1136_20261024_203703_054385: open_sparse/zigzag/moderate/symmetric_slip,seed102;`results\data\stage13_1136_20261024_203703_054385_sensors.json.gz`
- stage13_1137_20261024_203703_054385: open_sparse/zigzag/moderate/symmetric_slip,seed103;`results\data\stage13_1137_20261024_203703_054385_sensors.json.gz`
- stage13_1138_20261024_203703_054385: open_sparse/zigzag/moderate/symmetric_slip,seed104;`results\data\stage13_1138_20261024_203703_054385_sensors.json.gz`
- stage13_1139_20261024_203703_054385: open_sparse/zigzag/moderate/symmetric_slip,seed105;`results\data\stage13_1139_20261024_203703_054385_sensors.json.gz`
- stage13_1140_20261024_203703_054385: open_sparse/corridor_traversal/moderate/encoder_calibration,seed101;`results\data\stage13_1140_20261024_203703_054385_sensors.json.gz`
- stage13_1141_20261024_203703_054385: open_sparse/corridor_traversal/moderate/encoder_calibration,seed102;`results\data\stage13_1141_20261024_203703_054385_sensors.json.gz`
- stage13_1142_20261024_203703_054385: open_sparse/corridor_traversal/moderate/encoder_calibration,seed103;`results\data\stage13_1142_20261024_203703_054385_sensors.json.gz`
- stage13_1143_20261024_203703_054385: open_sparse/corridor_traversal/moderate/encoder_calibration,seed104;`results\data\stage13_1143_20261024_203703_054385_sensors.json.gz`
- stage13_1144_20261024_203703_054385: open_sparse/corridor_traversal/moderate/encoder_calibration,seed105;`results\data\stage13_1144_20261024_203703_054385_sensors.json.gz`
- stage13_1145_20261024_203703_054385: open_sparse/corridor_traversal/moderate/symmetric_slip,seed101;`results\data\stage13_1145_20261024_203703_054385_sensors.json.gz`
- stage13_1146_20261024_203703_054385: open_sparse/corridor_traversal/moderate/symmetric_slip,seed102;`results\data\stage13_1146_20261024_203703_054385_sensors.json.gz`
- stage13_1147_20261024_203703_054385: open_sparse/corridor_traversal/moderate/symmetric_slip,seed103;`results\data\stage13_1147_20261024_203703_054385_sensors.json.gz`
- stage13_1148_20261024_203703_054385: open_sparse/corridor_traversal/moderate/symmetric_slip,seed104;`results\data\stage13_1148_20261024_203703_054385_sensors.json.gz`
- stage13_1149_20261024_203703_054385: open_sparse/corridor_traversal/moderate/symmetric_slip,seed105;`results\data\stage13_1149_20261024_203703_054385_sensors.json.gz`
- stage13_1150_20261024_203703_054385: open_sparse/repeated_turns/moderate/encoder_calibration,seed101;`results\data\stage13_1150_20261024_203703_054385_sensors.json.gz`
- stage13_1151_20261024_203703_054385: open_sparse/repeated_turns/moderate/encoder_calibration,seed102;`results\data\stage13_1151_20261024_203703_054385_sensors.json.gz`
- stage13_1152_20261024_203703_054385: open_sparse/repeated_turns/moderate/encoder_calibration,seed103;`results\data\stage13_1152_20261024_203703_054385_sensors.json.gz`
- stage13_1153_20261024_203703_054385: open_sparse/repeated_turns/moderate/encoder_calibration,seed104;`results\data\stage13_1153_20261024_203703_054385_sensors.json.gz`
- stage13_1154_20261024_203703_054385: open_sparse/repeated_turns/moderate/encoder_calibration,seed105;`results\data\stage13_1154_20261024_203703_054385_sensors.json.gz`
- stage13_1155_20261024_203703_054385: open_sparse/repeated_turns/moderate/symmetric_slip,seed101;`results\data\stage13_1155_20261024_203703_054385_sensors.json.gz`
- stage13_1156_20261024_203703_054385: open_sparse/repeated_turns/moderate/symmetric_slip,seed102;`results\data\stage13_1156_20261024_203703_054385_sensors.json.gz`
- stage13_1157_20261024_203703_054385: open_sparse/repeated_turns/moderate/symmetric_slip,seed103;`results\data\stage13_1157_20261024_203703_054385_sensors.json.gz`
- stage13_1158_20261024_203703_054385: open_sparse/repeated_turns/moderate/symmetric_slip,seed104;`results\data\stage13_1158_20261024_203703_054385_sensors.json.gz`
- stage13_1159_20261024_203703_054385: open_sparse/repeated_turns/moderate/symmetric_slip,seed105;`results\data\stage13_1159_20261024_203703_054385_sensors.json.gz`
- stage13_1160_20261024_203703_054385: open_sparse/long_mixed/moderate/encoder_calibration,seed101;`results\data\stage13_1160_20261024_203703_054385_sensors.json.gz`
- stage13_1161_20261024_203703_054385: open_sparse/long_mixed/moderate/encoder_calibration,seed102;`results\data\stage13_1161_20261024_203703_054385_sensors.json.gz`
- stage13_1162_20261024_203703_054385: open_sparse/long_mixed/moderate/encoder_calibration,seed103;`results\data\stage13_1162_20261024_203703_054385_sensors.json.gz`
- stage13_1163_20261024_203703_054385: open_sparse/long_mixed/moderate/encoder_calibration,seed104;`results\data\stage13_1163_20261024_203703_054385_sensors.json.gz`
- stage13_1164_20261024_203703_054385: open_sparse/long_mixed/moderate/encoder_calibration,seed105;`results\data\stage13_1164_20261024_203703_054385_sensors.json.gz`
- stage13_1165_20261024_203703_054385: open_sparse/long_mixed/moderate/symmetric_slip,seed101;`results\data\stage13_1165_20261024_203703_054385_sensors.json.gz`
- stage13_1166_20261024_203703_054385: open_sparse/long_mixed/moderate/symmetric_slip,seed102;`results\data\stage13_1166_20261024_203703_054385_sensors.json.gz`
- stage13_1167_20261024_203703_054385: open_sparse/long_mixed/moderate/symmetric_slip,seed103;`results\data\stage13_1167_20261024_203703_054385_sensors.json.gz`
- stage13_1168_20261024_203703_054385: open_sparse/long_mixed/moderate/symmetric_slip,seed104;`results\data\stage13_1168_20261024_203703_054385_sensors.json.gz`
- stage13_1169_20261024_203703_054385: open_sparse/long_mixed/moderate/symmetric_slip,seed105;`results\data\stage13_1169_20261024_203703_054385_sensors.json.gz`
- stage13_1170_20261024_203703_054385: open_sparse/return_to_start/moderate/encoder_calibration,seed101;`results\data\stage13_1170_20261024_203703_054385_sensors.json.gz`
- stage13_1171_20261024_203703_054385: open_sparse/return_to_start/moderate/encoder_calibration,seed102;`results\data\stage13_1171_20261024_203703_054385_sensors.json.gz`
- stage13_1172_20261024_203703_054385: open_sparse/return_to_start/moderate/encoder_calibration,seed103;`results\data\stage13_1172_20261024_203703_054385_sensors.json.gz`
- stage13_1173_20261024_203703_054385: open_sparse/return_to_start/moderate/encoder_calibration,seed104;`results\data\stage13_1173_20261024_203703_054385_sensors.json.gz`
- stage13_1174_20261024_203703_054385: open_sparse/return_to_start/moderate/encoder_calibration,seed105;`results\data\stage13_1174_20261024_203703_054385_sensors.json.gz`
- stage13_1175_20261024_203703_054385: open_sparse/return_to_start/moderate/symmetric_slip,seed101;`results\data\stage13_1175_20261024_203703_054385_sensors.json.gz`
- stage13_1176_20261024_203703_054385: open_sparse/return_to_start/moderate/symmetric_slip,seed102;`results\data\stage13_1176_20261024_203703_054385_sensors.json.gz`
- stage13_1177_20261024_203703_054385: open_sparse/return_to_start/moderate/symmetric_slip,seed103;`results\data\stage13_1177_20261024_203703_054385_sensors.json.gz`
- stage13_1178_20261024_203703_054385: open_sparse/return_to_start/moderate/symmetric_slip,seed104;`results\data\stage13_1178_20261024_203703_054385_sensors.json.gz`
- stage13_1179_20261024_203703_054385: open_sparse/return_to_start/moderate/symmetric_slip,seed105;`results\data\stage13_1179_20261024_203703_054385_sensors.json.gz`
- stage13_1180_20261024_203703_054385: open_sparse/revisit/moderate/encoder_calibration,seed101;`results\data\stage13_1180_20261024_203703_054385_sensors.json.gz`
- stage13_1181_20261024_203703_054385: open_sparse/revisit/moderate/encoder_calibration,seed102;`results\data\stage13_1181_20261024_203703_054385_sensors.json.gz`
- stage13_1182_20261024_203703_054385: open_sparse/revisit/moderate/encoder_calibration,seed103;`results\data\stage13_1182_20261024_203703_054385_sensors.json.gz`
- stage13_1183_20261024_203703_054385: open_sparse/revisit/moderate/encoder_calibration,seed104;`results\data\stage13_1183_20261024_203703_054385_sensors.json.gz`
- stage13_1184_20261024_203703_054385: open_sparse/revisit/moderate/encoder_calibration,seed105;`results\data\stage13_1184_20261024_203703_054385_sensors.json.gz`
- stage13_1185_20261024_203703_054385: open_sparse/revisit/moderate/symmetric_slip,seed101;`results\data\stage13_1185_20261024_203703_054385_sensors.json.gz`
- stage13_1186_20261024_203703_054385: open_sparse/revisit/moderate/symmetric_slip,seed102;`results\data\stage13_1186_20261024_203703_054385_sensors.json.gz`
- stage13_1187_20261024_203703_054385: open_sparse/revisit/moderate/symmetric_slip,seed103;`results\data\stage13_1187_20261024_203703_054385_sensors.json.gz`
- stage13_1188_20261024_203703_054385: open_sparse/revisit/moderate/symmetric_slip,seed104;`results\data\stage13_1188_20261024_203703_054385_sensors.json.gz`
- stage13_1189_20261024_203703_054385: open_sparse/revisit/moderate/symmetric_slip,seed105;`results\data\stage13_1189_20261024_203703_054385_sensors.json.gz`
- stage13_1190_20261024_203703_054385: open_sparse/random_walk/moderate/encoder_calibration,seed101;`results\data\stage13_1190_20261024_203703_054385_sensors.json.gz`
- stage13_1191_20261024_203703_054385: open_sparse/random_walk/moderate/encoder_calibration,seed102;`results\data\stage13_1191_20261024_203703_054385_sensors.json.gz`
- stage13_1192_20261024_203703_054385: open_sparse/random_walk/moderate/encoder_calibration,seed103;`results\data\stage13_1192_20261024_203703_054385_sensors.json.gz`
- stage13_1193_20261024_203703_054385: open_sparse/random_walk/moderate/encoder_calibration,seed104;`results\data\stage13_1193_20261024_203703_054385_sensors.json.gz`
- stage13_1194_20261024_203703_054385: open_sparse/random_walk/moderate/encoder_calibration,seed105;`results\data\stage13_1194_20261024_203703_054385_sensors.json.gz`
- stage13_1195_20261024_203703_054385: open_sparse/random_walk/moderate/symmetric_slip,seed101;`results\data\stage13_1195_20261024_203703_054385_sensors.json.gz`
- stage13_1196_20261024_203703_054385: open_sparse/random_walk/moderate/symmetric_slip,seed102;`results\data\stage13_1196_20261024_203703_054385_sensors.json.gz`
- stage13_1197_20261024_203703_054385: open_sparse/random_walk/moderate/symmetric_slip,seed103;`results\data\stage13_1197_20261024_203703_054385_sensors.json.gz`
- stage13_1198_20261024_203703_054385: open_sparse/random_walk/moderate/symmetric_slip,seed104;`results\data\stage13_1198_20261024_203703_054385_sensors.json.gz`
- stage13_1199_20261024_203703_054385: open_sparse/random_walk/moderate/symmetric_slip,seed105;`results\data\stage13_1199_20261024_203703_054385_sensors.json.gz`


### Stage13 final scientific review — 20261024_203703_054385

Accepted1200sensor realizations,4800estimator evaluations,240design cells,physical exclusions=0. All mandatory117nominal pairings and all calibration/slip trajectory supplement cells executed. FrozenStage12thresholds,paired evaluation seeds101–105,no environment tuning.

Controlled straight-route means(m),ordered counts/fixed/PF/gate:
- open_sparse: 0.000034, 0.018686, 0.013997, 0.018068
- straight_corridor: 0.000034, 0.015919, 0.012239, 0.016286
- narrow_corridor: 0.000034, 0.014662, 0.011863, 0.014687
- L_corridor: 0.000034, 0.016652, 0.008647, 0.016260
- T_junction: 0.000034, 0.016566, 0.012874, 0.016749
- multiple_rooms: 0.000034, 0.019988, 0.014919, 0.019471
- cluttered: 0.000034, 0.018756, 0.012039, 0.018053
- symmetric: 0.000034, 0.019893, 0.012353, 0.019654
- complex_loop: 0.000034, 0.020894, 0.010945, 0.020596

Across117nominal environment/trajectory cells:PF lower mean111,fixed lower mean6,ties0;descriptive,not significance.

Nested density24vs12landmarks:
- fixed_EKF: {'dense_lower_mean': 8, 'equal_mean': 0, 'dense_higher_mean': 1, 'total_worlds': 9}
- PF_fusion: {'dense_lower_mean': 6, 'equal_mean': 0, 'dense_higher_mean': 3, 'total_worlds': 9}
- gated_EKF: {'dense_lower_mean': 8, 'equal_mean': 0, 'dense_higher_mean': 1, 'total_worlds': 9}

Largest observed count-odometry fault amplification by trajectory:
- encoder_calibration: {'trajectory': 'corridor_traversal', 'duration_s': 55.4, 'fault_RMSE_m': 7.401362725994076, 'clean_RMSE_m': 0.0008816182873018649, 'delta_m': 7.400481107706774, 'heading_RMSE_rad': 1.5163178268232411}
- symmetric_slip: {'trajectory': 'figure_eight', 'duration_s': 24.0, 'fault_RMSE_m': 0.8626844698179617, 'clean_RMSE_m': 3.696272281362392e-05, 'delta_m': 0.862647507095148, 'heading_RMSE_rad': 1.0158427467576225}

Highest healthy post-restoration landmark rejection fractions:
- {"environment": "straight_corridor", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 1.0, "fixed_RMSE_m": 0.3279674196010962, "gated_RMSE_m": 0.9720771010002792, "gated_recovery_successes": 0, "fixed_recovery_successes": 5}
- {"environment": "narrow_corridor", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 1.0, "fixed_RMSE_m": 0.4793520616503346, "gated_RMSE_m": 0.9968294819328886, "gated_recovery_successes": 0, "fixed_recovery_successes": 4}
- {"environment": "T_junction", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 0.957983193277311, "fixed_RMSE_m": 0.5155455877678593, "gated_RMSE_m": 0.9881554599824751, "gated_recovery_successes": 0, "fixed_recovery_successes": 2}
- {"environment": "L_corridor", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 0.9538461538461539, "fixed_RMSE_m": 0.49396743216866784, "gated_RMSE_m": 0.9959445095866497, "gated_recovery_successes": 0, "fixed_recovery_successes": 5}
- {"environment": "multiple_rooms", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 0.8666666666666667, "fixed_RMSE_m": 0.5165317717925262, "gated_RMSE_m": 0.964700225764096, "gated_recovery_successes": 0, "fixed_recovery_successes": 2}
- {"environment": "cluttered", "trajectory": "straight", "condition": "severe_combined", "n": 5, "healthy_landmark_post_restore_rejection_mean": 0.8192307692307692, "fixed_RMSE_m": 0.4428253237143899, "gated_RMSE_m": 0.9944867740050162, "gated_recovery_successes": 0, "fixed_recovery_successes": 2}

Known-ID symmetry/revisitation is not unknown association or loop-closure detection. Straight/spin/return commands match across worlds;other feasible variants confound pooled geometry averages. Information proxies assume known-map geometry and are not full joint observability proofs. Accepted gated NIS is selection-biased. Count-only has no map. Permanent decoder calibration is outside transient fault-label detector scores;localization/NIS metrics stay valid. No evaluation truth tuned gates or selected runtime estimators. No final thesis topic selected.

Actual software:Python3.13.3,NumPy2.5.4,Matplotlib3.11.2,Pillow13.0.0. Final recorded phases `{"physics_geometry_visibility_preparation": 65.46984490001341, "numerical_matrix": 5064.583970399981, "trajectory_fault_supplement_preparation": 38.395745099987835, "trajectory_fault_supplement_numeric": 229.58048040000722, "visualization": 122.4479571999982, "documentation": 0.1591992000467144, "validation_attempt": 828.7079145999742}`. Elapsed since suite-ID creation52927.000s includes quota interruption/resume/development gaps,not pure compute time. Full13question answers,all numerical counterexamples,source hashes and limits: `results\data\stage_13_final_scientific_review_20261024_203703_054385.json`. Stage13 accepted within declared scope;next Stage14 metrics consolidation not started.
