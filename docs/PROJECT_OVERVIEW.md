# Amaç, motivasyon ve kapsam

Bu bitirme projesi robot pozu ve landmark haritasının kusurlu sensörlerle kestirimini inceler. Hedef bir navigasyon ürünü değil, aynı girdilerde kıyaslanabilir deney ve izlenebilir başarısızlık üretmektir.

Komut, ground travel, shaft rotation, pulse sayımı ve odometri ayrıdır. Kaymada tekerlek dönerken zemin hareketi azalabilir; gyro/accel bias bütünleşerek drift üretir. Landmark gözlemi drift'i azaltabilir; yanlış veya eksik gözlem ise filtreyi bozabilir.

İlk aşamalar analitik motion ve ray geometry doğrular. Sonraki aşamalar known-ID EKF/FastSLAM, parametre taraması, bozulma, multi-LiDAR, fiziksel encoder/IMU, füzyon, birleşik fault ve ortam/rota transferidir. [Deneyler](EXPERIMENTS.md) her aşamayı on soruyla açıklar.

İki hat farklıdır: raw wall rays diagnostics için; synthetic known-ID range/bearing estimator girdisi içindir. Gerçek feature extraction/unknown association uygulanmadı. [Mimari](ARCHITECTURE.md).

Çıktılar CSV/JSON/JSON.GZ, master/statistics, rapor/audit ve PNG/GIF'tir. [Excel](../results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx)19 sayfa/9200 kaynak satırı birleştirir; satırlar bağımsız deney sayısı değildir. Tarihsel Stage 5 exploratory ile corrected sayılar ayrıdır.

Hedef okuyucu öğrenci, danışman ve deneysel kestirim araştırmacısıdır. Beş seed evrensel sıralama sağlamaz; gerçek robot, ROS2 veya gerçek zamanlı sistem iddiası yok. [Bulgular](RESEARCH_FINDINGS.md), [sınırlar](LIMITATIONS.md), [danışman hazırlığı](../documentation/ADVISOR_MEETING_BRIEF.md).
