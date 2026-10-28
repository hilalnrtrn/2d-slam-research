# Sık sorulan sorular

**Bu gerçek robot veya ROS2 paketi mi?** Hayır; Python 2 B araştırma simülasyonu. Gerçek zamanlı navigasyon, ROS2/Gazebo ve donanım doğrulaması yok.

**LiDAR doğrudan FastSLAM'e giriyor mu?** Hayır. Hat A gerçek rays diagnostics, Hat B synthetic known-ID landmark range/bearing estimator input. [Mimari](ARCHITECTURE.md).

**Loop closure var mı?** Kapalı rota/revisit var; place recognition/detection/graph constraint yok. Aynı supplied ID'yi yeniden görmek loop detector kanıtı değil.

**Neden main.py simülatörü açmıyor?** Eski infrastructure entry point'tir. Gerçek komutlar [kurulumda](GETTING_STARTED.md).

**FastSLAM her zaman daha iyi mi?** Hayır. Sistematik slip'te büyük hata ve finite-support sınırı var. Stage 13 descriptive mean ranking evrensel üstünlük değil. [Sonuçlar](RESULTS.md).

**Gate sensör arızasını çözüyor mu?** Sınırlı causal innovation reddi yapar; bazı senaryolarda fixed filtreden çok kötü. Offline oracle deploy edilebilir değil.

**Neden beş seed her satırda n5 değil?** Deterministic physical/count-pose sonuçları tekrar edilince bağımsız fiziksel örnek olmaz; effective n1 korunur. Timing veya stochastic observation/particle örnekleri farklıdır.

**Eski Stage 5 sayısını kullanabilir miyim?** Exploratory/pre-correction diye açıkça etiketleyin; standart Gaussian karşılaştırmada corrected master kullanın.

**Sonuçları tekrar deney çalıştırmadan nasıl görürüm?** [RESULTS](RESULTS.md), [Excel](../results/data/CONSOLIDATED_VALIDATED_RESULTS.xlsx), [galeri](FIGURE_INDEX.md).

**Uzun suite komutunu çalıştırmalı mıyım?** Sadece yeniden üretim amaçlı, ayrı kopyada; resume pointer rapor/görselleri değiştirebilir. [Tekrar üretim](REPRODUCIBILITY.md).

**Açık kaynak lisansı hangisi?** Seçilmedi. İzin varsaymayın; [katkı rehberi](../CONTRIBUTING.md) ve yayın kontrolünü okuyun.
