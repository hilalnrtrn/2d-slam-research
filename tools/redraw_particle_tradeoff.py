"""Redraw accepted records; never run a scientific experiment."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
data = pd.read_csv(ROOT/'results/data/stage_6_master_20261024_200300_526719.csv')
selected = data[(data.motion_level == 'LOW') & (data.observation_std_m == .05)]
assert len(selected) == 30 and selected.groupby('particle_count').size().eq(5).all()
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), constrained_layout=True)
for ax, column, label in zip(axes, ['localization_rmse_m', 'total_computation_runtime_s'], ['Position RMSE (m)', 'Algorithm wall time (s)']):
    stats = selected.groupby('particle_count')[column].agg(['mean', 'std'])
    ax.errorbar(stats.index, stats['mean'], yerr=stats['std'], marker='o', capsize=3, color='#2563a6')
    ax.set(xlabel='Particle count', ylabel=label, xscale='log')
    ax.set_xticks(stats.index, labels=stats.index)
    ax.grid(alpha=.2)
fig.suptitle('Corrected FastSLAM 1.0 | LOW motion noise | range std 0.05 m | mean ± sample SD, n=5')
fig.savefig(ROOT/'docs/assets/particle-tradeoff.png', dpi=150)
plt.close(fig)
