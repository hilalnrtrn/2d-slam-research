# Visual provenance

Existing images are real recorded outputs; their original paths and SHA256 are in [manifest.csv](assets/manifest.csv). The opening GIF, EKF comparison, wheel-slip and recovery-lockout figures and environment/trajectory galleries are preserved byte-for-byte.

[particle-tradeoff.png](assets/particle-tradeoff.png) is a presentation redraw from [accepted Stage 6 master](../results/data/stage_6_master_20261024_200300_526719.csv), not a new scientific experiment. Filter: motion_level=LOW and observation_std_m=0.05; all six particle counts, seeds 101–105. Curves show arithmetic mean and sample SD (ddof=1). Runtime is total_computation_runtime_s: prediction, update, resampling and pose estimation only. Hardware-dependent timing is historical.

Regenerate only this figure with `python tools/redraw_particle_tradeoff.py`. This reads the accepted table and writes only the presentation PNG.

[Gallery and original figure sources](FIGURE_INDEX.md).

Redrawn PNG SHA256: `3ed0188691d663b5c46d496cf1189ae0d30b4ee3c02ab5616f69c82b1f56bd18`.
