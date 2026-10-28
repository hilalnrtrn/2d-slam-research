# Danışman görüşmesi hazırlık notu

25.10.2026. Bu belge hazırlıktır; toplantı yapıldığı veya nihai tez seçildiği iddia edilmez.

## Hazır yetenekler ve kanıt

Analitik hareket doğrulaması; gerçek duvar ray-casting LiDAR; ground truth/odometry; EKF-SLAM ve düzeltilmiş FastSLAM; fiziksel encoder, düzlemsel IMU; known-ID landmark füzyonu; arıza/recovery ve ortam/rota karşılaştırmaları. Sonuç PNG/GIF ve kabul raporları mevcut. Problem ağacı/adaylar mevcut, biçimsel düzenleri kısmi.

Stage13: 9 dünya×13 rota=117 nominal hücre; ek koşullarla240 tasarım hücresi,1200 kabul edilen sensör gerçekleşimi ve4800 estimator değerlendirmesi. Bunlar bağımsız4800 fiziksel deney değildir.

Birleşik Excel: [results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx](../results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx). Tam denetim: [FINAL_ROADMAP_COMPLETENESS_AUDIT.md](FINAL_ROADMAP_COMPLETENESS_AUDIT.md).

## En güçlü bulgular

- Stage12 hard gating 26 senaryonun yalnız5'inde fixed EKF'den düşük ortalama konum RMSE üretti. slip_landmark_outliers: fixed 0.313297m, gated 0.043380m. triple_failure: fixed 0.395478m, gated 5.262945m. Gating faydası koşulludur.
- Sensörün geri gelmesi recovery garantisi değildir; drift sonrası gate sağlıklı landmark'ları reddedebilir. Stage12/13 recovery: position<0.5m VE heading<0.2rad,50 ardışık50Hz çıktı.
- Stage13 nominal117 hücrenin111'inde PF,6'sında fixed EKF daha düşük ortalama RMSE. Beş seed betimsel ortalamasıdır; anlamlılık/evrensel üstünlük iddiası yok.
- Stage13 24vs12 landmark EKF'de8/9, PF'de6/9 ortamı iyileştirdi; kalanlarda kötüleşti. Yoğunluk tek başına başarı garantisi değildir.

Kaynak: [results/data/stage_12_report_20261024_200250_700636.json](../results/data/stage_12_report_20261024_200250_700636.json), [results/data/stage_12_final_scientific_review_20261024_200250_700636.json](../results/data/stage_12_final_scientific_review_20261024_200250_700636.json), [results/data/stage_13_final_scientific_review_20261024_203703_054385.json](../results/data/stage_13_final_scientific_review_20261024_203703_054385.json). Bu denetimde yeni ölçüm yapılmadı.

## Sınırlar

Ham LiDAR ışınları tanılamadır; SLAM girdisi ayrı sentetik bilinen-ID landmark range/bearing gözlemidir. Gerçek raw-feature extraction/unknown association/place recognition/loop-closure detector yok. Loop/revisit rotası vardır. Stage8 supplied bad ID exclusion ve Stage12 offline oracle deploy edilebilir otomatik teşhis değildir; oracle garantili üst sınır da değildir.

Kausal hard NIS gate kısıtlı automatic kabul/red yapar; accel kontrolü/yeni landmark initialization gate edilmez, fault-type classifier/adaptive R yoktur. PF motion front-end kaskadlı ve yaklaşık; zaman korelasyonları tam temsil edilmez. PSD covariance kalibre uncertainty kanıtı değildir. Planar IMU/longitudinal slip, bilinen başlangıç, az seed ve rota/geometri farkları dış geçerliliği sınırlar. Stage5 eski exploratory sayılar corrected master ile karıştırılmadı.

## Kanıt destekli araştırma adayları

| Aday | Kanıt / sınır | Olası çözüm / nasıl test | Literatürde araştırılacak |
| --- | --- | --- | --- |
| Arıza sonrası sağlıklı ölçümün yeniden kabulü | Stage12/13 gate lockout; state drift innovation'ı büyütebilir. | Hysteresis/re-admission; ayrı train/test seed ve tutulmuş ortamlarda recovery,RMSE,FPR/FNR. | Robust innovation gating, recovery hysteresis. |
| Slip/bias altında particle desteği | Stage9/12/13 sistematik hata; nominal yerel proposal ve temporal-correlation sınırı. | Fiziksel proposal/uncertainty; aynı input ve sabit particle bütçesinde RMSE/ESS/runtime/coverage. | Rao–Blackwellized PF, proposal adaptation, encoder–IMU consistency. |
| Geometri/görünürlük altında gate transferi | Stage13 frozen thresholds/density; known-map proxy joint observability ispatı değil. | Ayrılmış harita/rotalarda threshold transfer ve covariance calibration. | Observability, NIS selection bias, estimator consistency. |
| Gerçek LiDAR gözlem hattı | İki-track ayrımı bilinen model sınırı; henüz ölçülmüş raw-feature başarısızlığı yok. | Feature extraction/association doğrulandıktan sonra sınırlı yeni raw-fusion karşılaştırması. | 2D feature extraction, data association, scan matching. |

Bu adaylar nihai tez seçimi değildir. İlk üçü gözlenen sonuçlardan; sonuncusu kapsam sınırından türeyen gelecek uzantısıdır.

## Danışmandan gereken kararlar ve hazırlık

Known-ID landmark kapsamı yeterli mi, gerçek raw-LiDAR hattı gerekli mi? Hangi araştırma adayı ve başarı ölçütleri? Bellek karşılaştırması gerekli mi? Tutulmuş test haritaları ve gerçek veri/hardware hedefi ne olmalı?

**Sınırlamaları açıklayarak toplantıya hazır. Yol haritasının tümü bitmiş değildir.** Sonraki iş kapsamı danışmanla netleştirmek ve günlük/problem ağacı/aday kartlarını kısa, ortak şablonlu indekslerle tamamlamak. Bu denetim yeni deney yetkisi oluşturmaz.
