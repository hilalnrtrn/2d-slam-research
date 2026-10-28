# Tekrar üretim ve izlenebilirlik

## Salt mevcut sonuçları inceleme

[RESULTS](RESULTS.md), [Excel](../results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx), [master tablolar](EXPERIMENTS.md) ve [şekiller](FIGURE_INDEX.md) deney gerektirmez. Suite manifesti, run_id, seed, config, input hash ve kaynak sürümü birlikte kullanılmalı. Timestamp sıra numarası algoritma sürümü değildir; Stage 10 tag'inin küçük görünmesi eski bilimsel stage olduğu anlamına gelmez.

Stage 5 historical exploratory ile corrected sonuçlar ayrıdır. Stage 11 canonical master superseded beş fractional-pulse trial'ı dışlar. Per-run RUNNING alanı dispatch snapshot olabilir; nihai COMPLETED suite ve PASS audit esas alınır.

## Ortam

Referans ve mevcut Python 3.13.3. Mevcut kurulu sürümler:
| Paket | Sürüm |
| --- | --- |
| numpy | 2.5.4 |
| matplotlib | 3.11.2 |
| pandas | 3.1.0 |
| Pillow | 13.0.0 |

requirements.txt sürümleri pinlemez; pandas declared dependency olsa da deneylerde standart csv modülü yaygındır. Pillow doğrudan import edilir, mevcut Matplotlib bağımlılığı olarak kurulu. Bu düzenlemede paket kurulmadı veya venv değiştirilmedi; fresh installation/diğer OS tam eşdeğerliği test edilmedi. pip check yalnız mevcut ortamın bağımlılık tutarlılığını doğrular.

## Gerçek giriş komutları

Aşağıdakiler CLI kaynaklarından denetlendi; burada çalıştırılmadı. Önce [kurulum](GETTING_STARTED.md). Uzun suite'leri CI'a koymayın.
| Stage | Komut | Yan etki/kapsam |
| --- | --- | --- |
| 1 | python -B -m experiments.exp_00_simulator_validation --experiment 0.3 | Analitik kare; ekran grafiği, kalıcı artifact yok. |
| 2 | python -B -m experiments.exp_11_single_wall | Küçük örnek; CSV/JSON/PNG yazar. |
| 3 | python -B -m experiments.exp_02_odometry --experiment 2A | Tek odometry yapılandırması; CSV/JSON/PNG/GIF. |
| 4 | python -B -m experiments.exp_03_baseline --experiment 3.1B | Bir baseline artifact ve kod gereği ek3.1G beş-seed summary; tek izole run sanılmamalı. |
| 5 | python -B -m experiments.exp_04_fastslam --experiment 4.0B --diagnostics | Tarihsel experiment config, current corrected core; pre-correction tarihi sayıları birebir üretmez. |
| 6 | python -B -m experiments.exp_05_fastslam_parameters | Corrected Stage 5 ve210 run Stage 6 checkpoint/resume; uzun. |
| 7 | python -B -m experiments.exp_06_sensor_degradation --suite | 280 run checkpoint/resume; uzun. |
| 8 | python -B -m experiments.exp_07_multi_lidar --suite | 310 run checkpoint/resume; uzun. |
| 9 | python -B -m experiments.exp_08_encoder_slip --suite | 1015 run checkpoint/resume; uzun. |
| 10 | python -B -m experiments.exp_09_imu --suite | 504 run; uzun. |
| 11 | python -B -m experiments.exp_10_sensor_fusion --suite | 1400 canonical evaluation; uzun. |
| 12 | python -B -m experiments.exp_11_combined_failures --suite | 650 evaluation; uzun. |
| 13 | python -B -m experiments.exp_12_environment_trajectory --suite | 4800 evaluation; uzun. |

Stage 3 seçenekleri CONFIGURATIONS anahtarlarıdır. Çıktılar sonuç klasörlerinde timestamp/run_id ile kaydedilir. Seed101–105 stochastic karşılaştırmalarda; deterministic cells n1. Gate training201–205 evaluation dışında; frozen threshold yeni ortam/test sonucuna bakılarak ayarlanmaz. Stage 6 N10/25/50/100/250/500, motion.02/.08/.15, range0/.01/.05/.1/.2; diğer ayrıntılar suite/config manifestlerindedir.

## Güvenli yeniden üretim sınırları

Orijinal çalışma kopyasını koruyun; deneyleri ayrı kopyada ve açık protokolle yürütün. Var olan stage_progress pointer eski artifact/input_cache/integrity kayıtlarına bağlıdır. Sadece sunum/master dosyalarını içeren curated clone'dan aynı checkpoint'i resume etmek yeterli olmayabilir; gerekli veri arşivi restore edilmeli. Eksik history'yi yeniden üretilmiş gibi göstermeyin.

--report-only bazı raporları/figürleri yeniden üretir; read-only değildir. --experiments-only/--retry-failed seçenekleri her CLI'da aynı değil; kaynak argparse listesini inceleyin. Süre tahmini verilmez; suite elapsed quota/resume aralarını içerebilir ve saf computation değildir.

Başarı:finite/symmetric/PSD ve analitik tests, manifest completeness, matched-input hash, saved CSV metric identities ve ilgili stage audit. Numerical PASS, her yöntemin başarılı localization/recovery yaptığı anlamına gelmez. Null/censored/not_evaluable korunur. Failure flags kötü sonuçları tablodan çıkarma gerekçesi değildir.

Hata durumları:eksik input/integrity artifact, yanlış working directory, unsupported covariance, nonfinite değer, GUI backend eksikliği, stale packets ve numeric-vs-estimation divergence ayrımı. [Test raporu](VALIDATION_REPORT.md), [sonuç tutarsızlığı şablonu](../.github/ISSUE_TEMPLATE/experiment_inconsistency.md).

Atıf için doğrulanmış yazar/gerçek URL/kullanılan commit ve erişim tarihi; veri için suite_id, run_id, seed, config, input SHA256 kullanın. DOI veya sürüm uydurmayın. Henüz Git olmadığı için mevcut kaynak SHA'ları [depo denetiminde](REPOSITORY_AUDIT.md).
