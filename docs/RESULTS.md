# Kayıtlı sayısal sonuçlar

| ID | Koşul | Yöntem | Ölçülen değer | Yorum | Kaynak |
| --- | --- | --- | --- | --- | --- |
| O1 | Stage 3, 16 s ortak rota/seed; low/medium/high motion noise | Odometri | 0.006706 / 0.033505 / 0.100317 m konum RMSE | Tek gerçekleşim; ayrı80 s2 E ile aynı koşul sayılmaz. | [stage_3_summary_20261024_185448_579879.csv](../results/data/stage_3_summary_20261024_185448_579879.csv) · [Şekil](assets/odometry-noise.png) |
| O2 | Stage 9, left_slip, curved; 5 observation/particle seed | Odometri / EKF / FastSLAM | 6.686865 / 0.445269 / 6.408515 m ortalama konum RMSE | Aynı kaymalı physical input; seed nitelikleri korunur. | [stage_9_master_20261024_213908_410193.csv](../results/data/stage_9_master_20261024_213908_410193.csv) · [Şekil](assets/wheel-slip.png) |
| O3 | Stage 10, gyro_bias_positive, long112 s; deterministic n1 | IMU-only | +.01 rad/s bias → 1.120000 rad final heading error | Final error RMSE değildir; SD yok. | [stage_10_master_20261024_190758_124569.csv](../results/data/stage_10_master_20261024_190758_124569.csv) · [Şekil](assets/imu-drift.png) |
| O4 | Stage 12, slip_landmark_outliers; 5 paired seed | fixed_EKF / gated_EKF | 0.313297 / 0.043380 m ortalama konum RMSE | Bu koşulda gating yararlı. | [stage_12_master_20261024_200250_700636.csv](../results/data/stage_12_master_20261024_200250_700636.csv) · [Şekil](assets/gating-failures.png) |
| O5 | Stage 12, triple_failure; 5 paired seed | fixed_EKF / gated_EKF | 0.395478 / 5.262945 m ortalama konum RMSE | Başka koşulda gating ciddi biçimde kötüleşir. | [stage_12_master_20261024_200250_700636.csv](../results/data/stage_12_master_20261024_200250_700636.csv) · [Şekil](assets/gating-failures.png) |
| O6 | Stage 13, clean/moderate; nominal9 world×13 family | PF_fusion / fixed_EKF | 117 hücrenin111 inde PF, 6 sında fixed daha düşük ortalama konum RMSE | Betimsel5 seed; rota süreleri farklı, evrensel sıralama değil. | [stage_13_master_20261024_203703_054385.csv](../results/data/stage_13_master_20261024_203703_054385.csv) · [Şekil](assets/trajectories.png) |

O1 aynı16 s rotada tek ortak-seed gerçekleşimidir; O2 aynı kaymalı fiziksel girdide beş observation/particle seed ortalamasıdır. O3 deterministic n1 final heading error'dır; RMSE veya mean±SD değildir. O4/O5 farklı senaryolardır, tek koşulmuş gibi kıyaslanmaz. O6 beş-seed hücre ortalamalarının111/117 sayımıdır; figür13 rota ailesini gösterir, tüm hücrelerin scatter'ı değildir.

## İstatistiklerin yorumu

Stage 12 gate yalnız5/26scenario'da fixed mean RMSEden daha iyi. Stochastic sonuçlar için kaynak multiseed tablolardaki sample SD, n ve varsa Student-t4 CI kullanılmalı. Deterministic physical/count-pose ölçümlerinde n1 ve SD=null korunur; tekrarlanan CPU timing ise gerçek ayrı ölçümdür. Stage 4 eski summary std tanımı popülasyon std kullanabilir; sample SD ile karıştırılmamalı.

Position RMSE=sqrt(mean((xhat−x)²+(yhat−y)²)); heading RMSE sarılmış açı farkındadır. Map error initialized known-ID landmark'lar üzerindedir; coverage görülmeyenleri gizlememek içindir. Stage 6 mixture map ile Stage 11–13 best-particle map aynı ölçüt değildir. Stage 3 final orientation error heading RMSE diye etiketlenmez.

Stage12/13 recovery:position<.5 m VE |heading|<.2 rad, 50 ardışık50 Hz çıktı; already_within_threshold, recovered_after_restoration, not_recovered, not_evaluable ayrı. Stage7/8≤.05 m/10 sample kriteriyle havuzlanmaz. Missing/null sıfır değildir. Runtime method/adapter/generation/IO kapsamı kaynağıyla okunmalı.

## Ana tablolar

[Excel](../results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx)19 sayfa/9200 kaynak master satırı içerir; satır sayısı independent experiment değildir. Stage 11 canonical1400 evaluation superseded5 trial'ı dışlar. Stage 5 corrected ile eski exploratory master birleştirilmez.

| Stage | Master |
| --- | --- |
| 3 | [stage_3_summary_20261024_185448_579879.csv](../results/data/stage_3_summary_20261024_185448_579879.csv) |
| 4 | [stage_4_master_recovered_20261024_194816_297919.csv](../results/data/stage_4_master_recovered_20261024_194816_297919.csv) |
| 5 | [stage_5_corrected_master_20261024_200300_526719.csv](../results/data/stage_5_corrected_master_20261024_200300_526719.csv) |
| 6 | [stage_6_master_20261024_200300_526719.csv](../results/data/stage_6_master_20261024_200300_526719.csv) |
| 7 | [stage_7_master_20261024_202600_653517.csv](../results/data/stage_7_master_20261024_202600_653517.csv) |
| 8 | [stage_8_master_20261024_210026_321136.csv](../results/data/stage_8_master_20261024_210026_321136.csv) |
| 9 | [stage_9_master_20261024_213908_410193.csv](../results/data/stage_9_master_20261024_213908_410193.csv) |
| 10 | [stage_10_master_20261024_190758_124569.csv](../results/data/stage_10_master_20261024_190758_124569.csv) |
| 11 | [stage_11_master_20261024_192616_404353.csv](../results/data/stage_11_master_20261024_192616_404353.csv) |
| 12 | [stage_12_master_20261024_200250_700636.csv](../results/data/stage_12_master_20261024_200250_700636.csv) |
| 13 | [stage_13_master_20261024_203703_054385.csv](../results/data/stage_13_master_20261024_203703_054385.csv) |

Orijinal veriler yeniden üretilmedi; sunum için sadece mevcut küçük tablolar okundu. [Bilimsel doğruluk denetimi](SCIENTIFIC_ACCURACY_AUDIT.md), [tekrar üretim](REPRODUCIBILITY.md).
