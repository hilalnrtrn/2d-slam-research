# Başarısızlıklar ve araştırma adayları

## Gözlenen sorunlar

**Sistematik kayma ve proposal desteği:**Stage 9 left_slip curved ortalamaları odometry6.686865 m, EKF.445269 m, FastSLAM6.408515 m. Protected nominal motion model altında particles sistematik bias'ı kapsamayabilir. Bu açıklama mekanizma hipotezidir; izole müdahale kanıtı sayılmaz. [Kaynak/koşul](RESULTS.md).

**Geri gelen sağlıklı veri reddedilebilir:**Stage 12 triple_failure ortalama gate5.262945 m, fixed.395478 m. NIS state drift'ten büyüyebilir; hard gate sağlıklı restored landmark'ı reddedip lockout yaratabilir. Gating yalnız5/26scenario'da fixed mean RMSEden iyi. [Stage 12 bilimsel rapor](../results/data/stage_12_scientific_report_20261024_200250_700636.md).

**Geometriye transfer koşulludur:**Stage 13 nominal111/117hücre PF lehine, 6/117 fixed lehine; yoğun24 vs12 landmark EKF8/9, PF6/9ortamda iyileşir, kalanlarında kötüleşir. Known-ID simetri, unknown-association ambiguity testi değildir. [Final review](../results/data/stage_13_final_scientific_review_20261024_203703_054385.json).

**Belirsizlik kalibrasyonu çözülmüş değil:**PSD ve finite kontrolleri sayısal gerekliliktir; nominal ellipse coverage/model mismatch ayrı sorundur. Gate sonrası seçilmiş NIS selection-biased; PF motion-front-end NIS ile joint EKF landmark-inclusive NIS aynı istatistik değildir.

## Kanıt destekli aday kartları

| Aday / problem | Kanıt ve önemi | Mevcut sınır | Öneri ve test | Literatür sorusu |
| --- | --- | --- | --- | --- |
| Sağlıklı ölçümü güvenli yeniden kabul | Stage12/13 lockout; restoration≠recovery. | Hard gate yanlış state'e bağlanabilir. | Hysteresis/re-admission; ayrı train/test seed, held-out map; RMSE, recovery, FPR/FNR. | Robust innovation gating ve recovery hysteresis. |
| Bias/slip altında particle desteği | Stage9/12/13 büyük drift; motion model önemli. | Yerel Gaussian increment, temporal correlation ihmali. | Physical proposal/uncertainty; aynı input/sabit N ile RMSE, ESS, runtime, coverage. | Rao–Blackwellized PF proposal adaptation ve encoder–IMU consistency. |
| Frozen gate'in geometriye transferi | Stage 13 visibility/density sensitivity. | Known-map information proxy joint observability proof değil. | Held-out maps/trajectories; calibration ve selective-NIS etkisini ayır. | Observability, consistency ve selection bias. |
| Gerçek LiDAR gözlem hattı | İki ayrı track mevcut model sınırını gösterir. | Raw-feature başarımı hiç ölçülmedi. | Feature extraction/association doğrulandıktan sonra sınırlı raw-fusion karşılaştırması. |2D feature detection, data association, scan matching. |

Bu kartlar çözüm uygulanmış veya tez seçilmiş anlamına gelmez. İlk üçü gözlenen sonuçlardan, sonuncusu kapsam sınırından türetilmiştir. Dinamik nesne ve gerçek loop-closure araştırması test edilmemiş gelecek hipotezleridir.

Tarihsel [PROBLEM_TREE](../documentation/PROBLEM_TREE.md) ve [RESEARCH_CANDIDATES](../documentation/RESEARCH_CANDIDATES.md) değiştirilmedi; kanıt zincirini korur. [Danışman kararları](../documentation/ADVISOR_MEETING_BRIEF.md), [yol haritası](ROADMAP.md).
