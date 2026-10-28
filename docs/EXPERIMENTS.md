# On üç geliştirme aşaması

Ardışık aşamalar ve Stage 19 sonrası deney seviyeleri0–12 ayrı numaralandırmalardır. PASS, bildirilen kabul koşuludur; her estimator küçük hata verdi anlamına gelmez. Bu sunum çalışmasında deney tekrarlanmadı.

[Esas plan ve tamamlanma denetimi](../documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md).

<a id="stage-1"></a>

## Aşama 1 — Robot kinematiği

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Hareket modeli sonraki her ölçümü etkiler. |
| Araştırma sorusu | Analitik düz/dönüş/kare pozları ile robot state uyuşuyor mu? |
| Ortam | Sensörsüz Robot/Pose ve bağımsız GroundTruth. |
| Değişen parametreler | v, omega, dt, düz/sol-sağ dönüş/kare komutları. |
| Algoritmalar | Deterministik constant-twist integrasyonu. |
| Ölçütler | Son position/heading farkı; 1e-9 tolerans. |
| Kayıtlı sonuç | 0.1–0.3 geçmiş saved stdout PASS; burada yeniden yürütülmedi. |
| Görseller | İlk testlerde ekran grafikleri; kalıcı0.x figürü yok. |
| Öğrenilen | İdeal model doğrulandı; bu noisy sensing kanıtı değil. |
| Yeni araştırma sorusu | Shaft-ground ayrımı hangi hataları doğurur? |

Kaynak: [EXPERIMENT_LOG.md](../documentation/EXPERIMENT_LOG.md) · [Giriş modülü](../experiments/exp_00_simulator_validation.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-2"></a>

## Aşama 2 — LiDAR geometrisi

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Ray geometrisi SLAM’den bağımsız doğrulanmalı. |
| Araştırma sorusu | Duvar/köşe/koridorda uçlar doğru duvara geliyor mu? |
| Ortam | Tek duvar, köşe, paralel koridor, dikdörtgen engelli alan. |
| Değişen parametreler | Ray sayısı, FOV, max range ve robot pozları. |
| Algoritmalar | Finite wall-segment ray-casting; SLAM yok. |
| Ölçütler | Valid/no-hit, menzil, endpoint-wall error, runtime. |
| Kayıtlı sonuç | Merkez ışın3 m; köşe14hit/5no-hit; koridor yanları1 m; karmaşık115hit/5no-hit. |
| Görseller | exp_11_single_wall, exp_12_corner, exp_13_corridor, exp_14_complex_environment PNG/GIF. |
| Öğrenilen | Bu gerçek ray tanılamasıdır; feature extraction değildir. |
| Yeni araştırma sorusu | FOV ve corruption return kalitesini nasıl değiştirir? |

Kaynak: [exp_14_complex_environment_20261024_153052_120884.json](../results/data/exp_14_complex_environment_20261024_153052_120884.json) · [Giriş modülü](../experiments/exp_11_single_wall.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-3"></a>

## Aşama 3 — Ground truth ve odometri

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Küçük hatalar tümleşir. |
| Araştırma sorusu | Gürültü ve süre drift’i nasıl etkiler? |
| Ortam | Ortak16 s rota ve ayrı80s/800step uzun rota. |
| Değişen parametreler | Low/medium/high incremental motion noise; seed kayıtlı. |
| Algoritmalar | IncrementalMotionSensor/dead reckoning; fiziksel encoder henüz yok. |
| Ölçütler | Position RMSE, final position/heading, max error. |
| Kayıtlı sonuç | 2E RMSE.743489 m; final1.499653 m; GT38.5 m (eski86 m metni düzeltilmiş). |
| Görseller | 2A–2E PNG/GIF ve summary. |
| Öğrenilen | Final heading error ile heading RMSE farklıdır. |
| Yeni araştırma sorusu | Bias/kuantalama/slip bağımsız rastgele artımdan nasıl ayrılır? |

Kaynak: [stage_3_summary_20261024_185448_579879.csv](../results/data/stage_3_summary_20261024_185448_579879.csv) · [Giriş modülü](../experiments/exp_02_odometry.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-4"></a>

## Aşama 4 — EKF-SLAM

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Çevre gözlemi drift’i sınırlayabilir. |
| Araştırma sorusu | Joint state/covariance ile map/pose ne kadar düzelir? |
| Ortam | Dört sentetik known-ID landmark ve kısıtlı visibility. |
| Değişen parametreler | 3.1A–G noise, visibility, laps, seeds. |
| Algoritmalar | EKFSLAM ve odometry reference. |
| Ölçütler | Position/orientation/map RMSE, updates, state dimension, runtime. |
| Kayıtlı sonuç | 3.1D map RMSE.375344 m; 3.1E yalnız1 initialized landmark. |
| Görseller | EKF trajectory/map PNG/GIF; recovered master. |
| Öğrenilen | İdeal kimlik ve visibility gerçek association değildir. |
| Yeni araştırma sorusu | Initialization/geometry consistency’yi nasıl etkiler? |

Kaynak: [stage_4_master_recovered_20261024_194816_297919.csv](../results/data/stage_4_master_recovered_20261024_194816_297919.csv) · [Giriş modülü](../experiments/exp_03_baseline.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-5"></a>

## Aşama 5 — FastSLAM 1.0

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Particle/map ayrışmasını incelemek gerekir. |
| Araştırma sorusu | Weight/ESS/resampling ve covariance davranışı doğru mu? |
| Ortam | 4.0A–H aynı sentetik input; EKF/odometry references. |
| Değişen parametreler | N10/50/100functional; ESS0/.2/.8; 101–105 seed. |
| Algoritmalar | FastSLAM 1.0; eski exploratory ile corrected sürüm ayrı. |
| Ölçütler | RMSE, heading, map, ESS, entropy, particle spread, PSD, runtime. |
| Kayıtlı sonuç | 19 corrected run; Stage 6 full Gaussian/Jacobian/Joseph covariance analitik kabulü. |
| Görseller | Particle/weight/map PNG; 4.0B/G GIF tarihsel olabilir. |
| Öğrenilen | PSD calibration garantisi değil; eski sayılar corrected ile karıştırılmaz. |
| Yeni araştırma sorusu | Finite support ve proposal mismatch bias altında ne yapar? |

Kaynak: [stage_5_corrected_report_20261024_200300_526719.json](../results/data/stage_5_corrected_report_20261024_200300_526719.json) · [Giriş modülü](../experiments/exp_04_fastslam.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-6"></a>

## Aşama 6 — Particle/gürültü taraması

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Accuracy/runtime trade-off ölçülmeli. |
| Araştırma sorusu | N, motion/range noise değişince hata/ESS/runtime ne olur? |
| Ortam | 11.6 s rota; dört landmark; ayrı actual raw rays. |
| Değişen parametreler | N10/25/50/100/250/500; motion.02/.08/.15; range0/.01/.05/.10/.20; 5 seed. |
| Algoritmalar | Corrected FastSLAM/protected EKF/odometry. |
| Ölçütler | Pose/heading/map mixture RMSE, coverage, ESS, diversity, timing. |
| Kayıtlı sonuç | 210 unique run/42condition; ortak baseline hücreleri tekrar sayılmaz. |
| Görseller | 18 PNG/6 GIF. |
| Öğrenilen | Daha fazla particle zorunlu accuracy kazancı değildir. |
| Yeni araştırma sorusu | Ancestry ve consistency uzun rotada nasıl korunur? |

Kaynak: [stage_6_scientific_report_20261024_200300_526719.md](../results/data/stage_6_scientific_report_20261024_200300_526719.md) · [Giriş modülü](../experiments/exp_05_fastslam_parameters.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-7"></a>

## Aşama 7 — Sensör bozulmaları

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Gaussian olmayan kusurlar modeli zorlar. |
| Araştırma sorusu | Noise/outlier/dropout/bias/outage estimator’ı nasıl etkiler? |
| Ortam | 23.2 s; raw TrackA ve synthetic landmark TrackB ayrı. |
| Değişen parametreler | Dropout.05/.10/.20/.40; Gaussian.01–.2 m; bias±.1/±.2 m; failure windows; 5 seed. |
| Algoritmalar | Raw adapter ve landmark EKF/FastSLAM; matched/nominal assumptions. |
| Ölçütler | Returns, RMSE, map, ESS, covariance, recovery, runtime. |
| Kayıtlı sonuç | 280 run; numerical failure0 kabul kaydı; estimation divergence ayrıca korunur. |
| Görseller | 18 PNG/6 GIF. |
| Öğrenilen | Raw return kalitesi SLAM başarımı değildir; recovery≤.05 m/10 sample. |
| Yeni araştırma sorusu | Reliability estimation model mismatch’i nasıl ele almalı? |

Kaynak: [stage_7_scientific_report_20261024_202600_653517.md](../results/data/stage_7_scientific_report_20261024_202600_653517.md) · [Giriş modülü](../experiments/exp_06_sensor_degradation.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-8"></a>

## Aşama 8 — Çoklu LiDAR

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Görüş açısı ve ölçüm bütçesi ayrı etkilerdir. |
| Araştırma sorusu | 1/2/3 ünite, FOV ve faulty unit neyi değiştirir? |
| Ortam | Fiziksel mounting geometry; ayrı native known-ID adapter. |
| Değişen parametreler | 31 config×2 track×5 seed; equal120 beam kontrolleri. |
| Algoritmalar | ExtrinsicEKFSLAM/ExtrinsicFastSLAM; source-key dedup; oracle exclusion ayrı. |
| Ölçütler | Union FOV, coverage, returns, RMSE, map, ESS, runtime, recovery. |
| Kayıtlı sonuç | 310 run; kapsama artışı raw SLAM accuracy kazancı diye sunulmaz. |
| Görseller | 20 PNG/6 GIF. |
| Öğrenilen | Beam budget equality landmark count equality değildir; common-mode correlation yok. |
| Yeni araştırma sorusu | Extrinsic uncertainty/correlated noise bilgiyi nasıl değiştirir? |

Kaynak: [stage_8_scientific_report_20261024_210026_321136.md](../results/data/stage_8_scientific_report_20261024_210026_321136.md) · [Giriş modülü](../experiments/exp_07_multi_lidar.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-9"></a>

## Aşama 9 — Fiziksel encoder ve kayma

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Komut, shaft, ground travel ve counts farklıdır. |
| Araştırma sorusu | Quantization/calibration/slip odometry/SLAM’i nasıl etkiler? |
| Ortam | r=.05 m, track=.30 m, differential-drive; 7 rota. |
| Değişen parametreler | 24 profile; PPR/quad, radius/track calibration, noise, slip aileleri. |
| Algoritmalar | PhysicalEncoder→decoded increments→EKF/FastSLAM. |
| Ölçütler | Counts, position/heading drift, RMSE, map, ESS, runtime. |
| Kayıtlı sonuç | 1015 run=280 physical+735 SLAM; left_slip curved EKF.445269 m, FS6.408515 m, odom6.686865 m means. |
| Görseller | 21 PNG/6 GIF. |
| Öğrenilen | Deterministic physical cell n1; observation/particle repeats farklı stokastik kaynaklardır. |
| Yeni araştırma sorusu | Slip-aware proposal ve encoder–IMU residual neyi ayırt edebilir? |

Kaynak: [stage_9_scientific_report_20261024_213908_410193.md](../results/data/stage_9_scientific_report_20261024_213908_410193.md) · [Giriş modülü](../experiments/exp_08_encoder_slip.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-10"></a>

## Aşama 10 — Düzlemsel IMU

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Bias bütünleşerek drift üretir. |
| Araştırma sorusu | Noise, bias, RW, rate ve packet loss ne yapar? |
| Ortam | Horizontal level plane; actual ground-contact trajectory; known mounting. |
| Değişen parametreler | 23 config, 8 rota; white noise, bias, RW, 5/20/50/100 Hz, outage. |
| Algoritmalar | PhysicalIMU ve causal held-sample integration. |
| Ölçütler | Heading/velocity/position error, signal RMSE, availability, runtime. |
| Kayıtlı sonuç | 504 run/184 cell; +.01 rad/s bias112 s sonunda1.12 rad final heading error, n1. |
| Görseller | 20 anaPNG/6 GIF; ek21.PNG mevcut (synchronized encoder–IMU supplement). |
| Öğrenilen | Finite-exposure endpoint approximation; pitch/roll ve3 D yok. |
| Yeni araştırma sorusu | Asenkron fusion ve bias states drift’i nasıl sınırlar? |

Kaynak: [stage_10_scientific_report_20261024_190758_124569.md](../results/data/stage_10_scientific_report_20261024_190758_124569.md) · [Giriş modülü](../experiments/exp_09_imu.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-11"></a>

## Aşama 11 — Sensör füzyonu

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Sensörler birbirini tamamlayabilir. |
| Araştırma sorusu | Dört landmark/motion mode aynı girdilerde ne kazandırır? |
| Ortam | Timestamped events; known initial pose/velocity; 4 landmark. |
| Değişen parametreler | Landmarks-only, encoder-landmarks, IMU-landmarks, full ve diagnostic modes; 5 seed. |
| Algoritmalar | Joint9+map-state EKF; approximate cascaded PF. |
| Ölçütler | Position/heading/map/runtime, ESS, NIS, availability/recovery. |
| Kayıtlı sonuç | 140 sensor realizations, canonical1400 estimator evaluation; 5 superseded fractional-pulse trial dışlandı. |
| Görseller | 20 PNG/6 GIF. |
| Öğrenilen | Datum bir kez işlenir; PF temporal/map-front-end correlations ihmal eder. |
| Yeni araştırma sorusu | Effective covariance ve rate mismatch nasıl kalibre edilmeli? |

Kaynak: [stage_11_scientific_report_20261024_192616_404353.md](../results/data/stage_11_scientific_report_20261024_192616_404353.md) · [Giriş modülü](../experiments/exp_10_sensor_fusion.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-12"></a>

## Aşama 12 — Birleşik arızalar

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Tek sensör testi coupled failure’ı açıklamaz. |
| Araştırma sorusu | Hard NIS gating recovery’yi iyileştiriyor mu? |
| Ortam | 26 scenario, 130 sensor realizations×5 strategy; 23.2 s/112 s. |
| Değişen parametreler | Normal/noise/drift/dropout/cascading/triple; train201–205, test101–105. |
| Algoritmalar | Exact counts, fixed EKF, PF, gated EKF, offline oracle EKF. |
| Ölçütler | RMSE, map, ESS, NIS, FPR/FNR, latency, runtime, recovery class. |
| Kayıtlı sonuç | 650 eval; gate yalnız5/26scenario mean RMSEde iyi; triple gate5.262945 m vs fixed.395478 m. |
| Görseller | 22 anaPNG+architecture supplement=23; 6 GIF. |
| Öğrenilen | Gate fault classifier değil; healthy restored data lockout olabilir. |
| Yeni araştırma sorusu | GT kullanmadan safe re-admission nasıl tasarlanır? |

Kaynak: [stage_12_scientific_report_20261024_200250_700636.md](../results/data/stage_12_scientific_report_20261024_200250_700636.md) · [Giriş modülü](../experiments/exp_11_combined_failures.py) · [Şekiller](FIGURE_INDEX.md).

<a id="stage-13"></a>

## Aşama 13 — Ortam/yörünge genellemesi

| Soru | Mevcut kanıt |
| --- | --- |
| Neden? | Tek rota dış geçerliliği sınırlar. |
| Araştırma sorusu | Frozen estimator/gate yeni geometry/visibility/route’a taşınıyor mu? |
| Ortam | 9 world×13 family nominal117 cell; eklerle240 cell. |
| Değişen parametreler | 4/12/24 landmark, visibility/distribution, calibration/slip/severe/long transfer; 5 seed. |
| Algoritmalar | Protected fixed EKF, PF, gated EKF ve exact counts. |
| Ölçütler | RMSE, map, recovery, runtime, ESS, NIS, information proxy, collision/visibility. |
| Kayıtlı sonuç | 1200 accepted sensor realizations, 4800 eval; nominal111/117cell PF, 6/117 fixed mean lower. |
| Görseller | 24 PNG/6 GIF. |
| Öğrenilen | Known-ID symmetry unknown-association testi değil; revisit≠loop closure. |
| Yeni araştırma sorusu | Held-out maps ve temporal uncertainty altında gate nasıl transfer olur? |

Kaynak: [stage_13_scientific_report_20261024_203703_054385.md](../results/data/stage_13_scientific_report_20261024_203703_054385.md) · [Giriş modülü](../experiments/exp_12_environment_trajectory.py) · [Şekiller](FIGURE_INDEX.md).
