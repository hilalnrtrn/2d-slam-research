# Şekil ve animasyon indeksi

Kopyalar özgün byte, çözünürlük ve renkleriyle korunur; resizing/re-encoding yapılmadı.14 seçim, başarı kadar başarısızlığı da gösterir. Tam metadata [manifest.csv](assets/manifest.csv) içinde. Kaynak resimler değiştirilmedi.

| Kopya | Açıklama / alternatif metin | Stage | Özgün kaynak | MB |
| --- | --- | --- | --- | --- |
| [hero.gif](assets/hero.gif) | Açık ortamda robot, tanılama ışınları ve landmark tabanlı kestirimler. | 13 | `results/figures/stage13_robot_open_sparse_corridor_traversal_clean_20261024_203703_054385.gif` | 0.776 |
| [robot-motion.gif](assets/robot-motion.gif) | İdeal artımlı odometri ve ground truth hareketi. | 3 | `results/figures/exp_2a_perfect_odometry_20261024_185201_533235.gif` | 2.788 |
| [lidar.png](assets/lidar.png) | Koridorda gerçek duvar ışınları. | 2 | `results/figures/exp_13_corridor_20261024_152700_092417.png` | 0.078 |
| [odometry-drift.png](assets/odometry-drift.png) | 80 s uzun odometri drift. | 3 | `results/figures/exp_2e_long_duration_drift_20261024_185351_843743.png` | 0.147 |
| [ekf-slam.png](assets/ekf-slam.png) | Known-ID landmark EKF-SLAM. | 4 | `results/figures/exp_3_1b_20261024_190657_335633.png` | 0.181 |
| [fastslam.gif](assets/fastslam.gif) | Corrected FastSLAM N50; ham ışınlar ayrı tanılama. | 6 | `results/figures/stage6_robot_lidar_n50_20261024_200300_526719.gif` | 0.592 |
| [wheel-slip.png](assets/wheel-slip.png) | Kayma altında odometry/EKF/FastSLAM RMSE. | 9 | `results/figures/stage9_18_EKF_FastSLAM_slip_20261024_213908_410193.png` | 0.111 |
| [imu-drift.png](assets/imu-drift.png) | 112 s IMU heading drift. | 10 | `results/figures/stage10_10_20261024_190758_124569.png` | 0.070 |
| [fusion.png](assets/fusion.png) | Stage 11 nominal aynı sensör gerçekleşiminde seed101 füzyon yörüngeleri. | 11 | `results/figures/stage11_01_20261024_192616_404353.png` | 0.074 |
| [gating-failures.png](assets/gating-failures.png) | Kapılama ve offline oracle karşılaştırması. | 12 | `results/figures/stage12_20_20261024_200250_700636.png` | 0.052 |
| [environments.png](assets/environments.png) | Dokuz ortam ve uygulanabilir gerçek rotalar. | 13 | `results/figures/stage13_01_20261024_203703_054385.png` | 0.105 |
| [trajectories.png](assets/trajectories.png) | On üç yürütülmüş yörünge ailesi. | 13 | `results/figures/stage13_02_20261024_203703_054385.png` | 0.186 |
| [recovery-lockout.png](assets/recovery-lockout.png) | Üçlü arıza sonrası sağlıklı landmark reddi. | 13 | `results/figures/stage13_20_20261024_203703_054385.png` | 0.101 |
| [odometry-noise.png](assets/odometry-noise.png) | Stage 3 gürültü seviyeleri ve uzun-drift özeti; koşullar ayrı gösterilir. | 3 | `results/figures/stage_3_summary_20261024_185448_579879.png` | 0.042 |

## Doğru kullanım

Hero Stage 13 open_sparse/corridor_traversal/clean, seed101; gold ray tanılaması estimator girdisi değildir. EKF/FastSLAM çizgileri bilinen-ID landmark tabanlıdır. Robot-motion Stage 3 soyut perfect incremental odometry örneğidir, fiziksel encoder başarımı diye etiketlenmez.

wheel-slip şekli Stage 9 curved mean±sample SD; gating-failures Stage 12 offline oracle dahil karşılaştırma. recovery-lockout Stage 13 uzun triple_failure koşuludur; severe_combined straight koşulundaki yüzde değerleri bu figüre taşınmamalı. trajectories yalnız13 aileyi gösterir; 111/117 başarım sayımı master'dan gelir.

Özgün PNG'ler yerinde incelenebilir; seçili GIF'lerin bütün frameleri decode/byte hash ile kontrol edilir. GitHub renderer ve gerçek browser animasyon kontrolü ilk yayın sırasında ayrıca yapılmalıdır. [Kayıtlı sayılar](RESULTS.md), [sınırlar](LIMITATIONS.md).

Publication update 2026-10-28: original paths above identify retained local sources; the publication includes only docs/assets copies. [Particle-count redraw](ASSET_PROVENANCE.md) is additional and generated from accepted data.
