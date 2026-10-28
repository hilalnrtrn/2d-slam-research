"""Small deterministic demonstration; does not modify accepted research records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from algorithms.baseline import EKFConfig, EKFSLAM
from algorithms.fastslam import FastSLAM
from experiments.stage_6_engine import MARKS, make_inputs
from simulator.landmark_observations import LandmarkObservation
from simulator.robot import Pose


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show', action='store_true', help='Open a desktop plot after saving')
    parser.add_argument('--output', type=Path, default=Path('demo_output'))
    parser.add_argument('--seed', type=int, default=101)
    args = parser.parse_args()
    import matplotlib
    if not args.show:
        matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    # Existing corrected Stage 6 generator; raw wall rays remain diagnostic only.
    inputs = make_inputs(args.seed, .08, .05, steps=116)
    initial = Pose(2, 2, 0)
    ekf = EKFSLAM(initial, EKFConfig(.004, .004, .05, .03))
    pf = FastSLAM(initial, 50, args.seed + 100, motion_std=.02,
                  range_std=.05, bearing_std=.03, threshold=.5)
    paths = {key: [] for key in ('Ground truth', 'Odometry', 'EKF-SLAM', 'FastSLAM 1.0')}
    for sample in inputs['samples']:
        ds, da = sample['measured_ds_m'], sample['measured_dtheta_rad']
        observations = [LandmarkObservation(**z) for z in sample['observations']]
        ekf.predict(ds, da)
        for observation in observations:
            ekf.update(observation)
        pf.predict(ds, da)
        pf.update(observations)
        estimate = pf.estimate_pose()
        pf.resample()
        if not ekf.finite() or not pf.finite():
            raise RuntimeError('Nonfinite estimator state')
        if not np.isclose(sum(p.weight for p in pf.particles), 1):
            raise RuntimeError('Particle weights are not normalized')
        paths['Ground truth'].append([sample['gt']['x'], sample['gt']['y']])
        paths['Odometry'].append([sample['odometry']['x'], sample['odometry']['y']])
        paths['EKF-SLAM'].append([ekf.pose().x, ekf.pose().y])
        paths['FastSLAM 1.0'].append([estimate.x, estimate.y])

    args.output.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    for name, coordinates in paths.items():
        xy = np.asarray(coordinates)
        ax.plot(xy[:, 0], xy[:, 1], label=name)
    ax.scatter([m.x for m in MARKS], [m.y for m in MARKS], marker='*', c='black', label='True landmarks')
    landmarks = ekf.landmarks()
    ax.scatter([p[0] for p in landmarks.values()], [p[1] for p in landmarks.values()],
               marker='x', label='EKF landmark estimates')
    ax.set(xlabel='x (m)', ylabel='y (m)', title=f'Known-ID landmark demo | seed {args.seed} | 50 particles')
    ax.set_aspect('equal', adjustable='datalim')
    ax.legend(fontsize=8)
    ax.grid(alpha=.2)
    fig.savefig(args.output / 'trajectory.png', dpi=140)
    record = dict(purpose='Demonstration only; not a new accepted experiment',
                  seed=args.seed, particle_seed=args.seed + 100, particles=50,
                  steps=116, dt_s=.1, motion_relative_std=.08,
                  proposal_motion_std=.02, range_std_m=.05, bearing_std_rad=.03,
                  ess_threshold_fraction=.5, paths=paths)
    (args.output / 'demo.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
    print(f'PASS: 116 finite updates; normalized weights; output: {args.output.resolve()}')
    if args.show:
        plt.show()
    plt.close(fig)


if __name__ == '__main__':
    main()
