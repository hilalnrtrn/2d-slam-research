> Historical presentation audit (2026-10-25). Current preparation: [2026-10-28 validation](PUBLICATION_VALIDATION.md) and [publication data selection](PUBLICATION_DATA.md). Older README language/count descriptions below refer to that earlier snapshot.

# Bilimsel doğruluk denetimi

2026-10-25. Yeni sonuç üretilmedi; belge iddiaları mevcut küçük master/report kayıtları ve kodla karşılaştırıldı. Aşağıdaki sayılar README dillerinde aynıdır.

| İddia | Doğrulanan değer/kapsam | Kanıt | Sınır |
| --- | --- | --- | --- |
| Stage sayısı | 13 geliştirme aşaması; detailed levels0–12 ayrı | experiments/exp_00..exp_12; stage manifests | README TR/EN ve EXPERIMENTS aynı eşleme. |
| Stage 5 | 19 corrected; eski exploratory ayrı | stage_5_corrected_master/report; stage6 analytical audit | Full Gaussian logdet/Jacobian/Joseph düzeltmesi. |
| Stage 6–10 | 210 /280 /310 /1015 /504 run | Her stage master/report; units farklı hücre sayımı | Toplam bağımsız deney sayısı diye toplanmadı. |
| Stage 11 | 1400 canonical estimator evaluation | stage11 master ve final scientific review | 5 superseded trial dışlandı; canonical counts ayrı. |
| Stage 12 | 130 realization×5 strategy=650 evaluation | stage12 master/report | Gate5/26; O4 veO5 farklı scenario. |
| Stage 13 | 9 world, 13 family, 117 nominal, 240 design, 1200 realization, 4800 evaluation | stage13 complete design/master/report/review | 111/117 PF mean lower; universal/statistical significance değil. |
| O1 | Position RMSE.006706/.033505/.100317m | stage3 summary, low/medium/high ortak16 sroute | 2 E80 sdrift ayrı; heading final error RMSE değil. |
| O2 | 6.686865/.445269/6.408515 m | stage9 left_slip, curved, trackB, 5 seeds | Within-condition; physical repeats effective n açıklanır. |
| O3 | 1.120000 rad final heading error | stage10 gyro_bias_positive, long112 s, n1 | +.01 rad/s bias; SD veya RMSE değil. |
| O4 | fixed.313297/gated.043380m | stage12 slip_landmark_outliers, paired5 seed | Gating yararı yalnız bu koşul. |
| O5 | fixed.395478/gated5.262945m | stage12 triple_failure, paired5 seed | Başarısızlık gizlenmedi. |
| LiDAR | RawA tanılama, known-IDB estimator | lidar/multi_lidar/landmark_observations | Kapsama artışı raw SLAM accuracy kanıtı değil. |
| PF fusion | Approximate cascaded front-end | algorithms/sensor_fusion.py | Tam joint inertial filter değil. |
| Gate/oracle | Runtime NIS vs offline labels | robust_sensor_fusion/combined_sensor_failures | Genel teşhis veya garantili oracle upper bound değil. |
| Covariance | PSD ve ellipse diagnostics | baseline/fastslam/fusion; stage limitations | Calibration/joint observability ispatı değil. |
| Gelecek | Actual loop detector/feature extraction yok | stage13 limitations | Revisit≠loop closure; known ID≠unknown association. |

Kaynak bağlantıları [RESULTS](RESULTS.md), [EXPERIMENTS](EXPERIMENTS.md) ve [reproducibility](REPRODUCIBILITY.md) içinde. Doğrulanmamış yazar/kurum/email/DOI/GitHub identity/CI success eklenmedi.

Rounding6 decimal yerel tablo düzeyindedir; original precision master'da korunur. SD/CI/effective n farklılıkları belirtilir. Scientific audit PASS eski bütün verilerin yeniden numerical replay edildiği anlamına gelmez; 6 küçük analytical module ve yerel link/syntax kontrollerinin sonucu [VALIDATION_REPORT](VALIDATION_REPORT.md) içindedir.

README dilleri aynı6 bulgu, 13 aşama ve aynı kapsam sınırlarını içerir. Ayrıntılı Türkçe rehberlerdeki ek model açıklamaları yeni implementation iddiası değildir. Sahte CI/version/release badge yoktur; rozetler yalnız gerçek teknoloji etiketidir.
