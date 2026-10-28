"""Verify README claims against retained accepted tables; no experiments run."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'results/data'


def main():
    stage3 = pd.read_csv(DATA / 'stage_3_summary_20261024_185448_579879.csv')
    values = stage3.set_index('experiment_key').loc[['2B', '2C', '2D'], 'position_rmse_m']
    assert np.allclose(values, [.006706, .033505, .100317], atol=5e-7, rtol=0)
    stage9 = pd.read_csv(DATA / 'stage_9_master_20261024_213908_410193.csv')
    slipping = stage9[(stage9.track == 'B') & (stage9.configuration == 'left_slip') & (stage9.trajectory == 'curved')]
    assert len(slipping) == 5
    values = slipping[['position_rmse_m', 'ekf_rmse_m', 'fastslam_rmse_m']].mean()
    assert np.allclose(values, [6.686865, .445269, 6.408515], atol=5e-7, rtol=0)
    stage12 = pd.read_csv(DATA / 'stage_12_master_20261024_200250_700636.csv')
    for scenario, expected in [('slip_landmark_outliers', [.313297, .043380]),
                               ('triple_failure', [.395478, 5.262945])]:
        sample = stage12[(stage12.scenario == scenario) & stage12.strategy.isin(['fixed_EKF', 'gated_EKF'])]
        for strategy in ['fixed_EKF', 'gated_EKF']:
            assert set(sample[sample.strategy == strategy].seed) == {101, 102, 103, 104, 105}
        values = sample.groupby('strategy').position_rmse_m.mean().loc[['fixed_EKF', 'gated_EKF']]
        assert np.allclose(values, expected, atol=5e-7, rtol=0)
    print(json.dumps(dict(result='PASS', readme_findings=4, tolerance_m=5e-7,
                         scope='Existing accepted CSVs only; no experimental rerun')))


if __name__ == '__main__':
    main()
