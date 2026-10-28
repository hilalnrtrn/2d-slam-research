# Teknik terimler

| Terim | Bu projedeki anlam |
| --- | --- |
| SLAM | Robot pozu ile çevre haritasını birlikte kestirme. |
| Pose / poz | x, y, theta konumu ve yönelimi; SI m/rad. |
| Ground truth (GT) | Simülatörün gerçek hareket kaydı; estimator sonucu değil. |
| Odometri | Ölçülen hareket artımlarının bütünleşmesi. |
| Encoder / kodlayıcı | Tekerlek shaft dönmesini pulse/count olarak ölçen model. |
| IMU | Açısal hız ve özgül kuvvet/ivme ölçüm modeli. |
| Landmark / işaret noktası | Bu projede ID’si supplied range/bearing noktası. |
| Data association | Gözlemi harita öğesine eşleme; unknown association burada uygulanmadı. |
| Innovation / yenilik | Ölçüm ile öngörülen ölçüm farkı. |
| Covariance / kovaryans | Model altındaki ortak belirsizlik; PSD calibration garantisi değil. |
| EKF | Doğrusallaştırılmış genişletilmiş Kalman süzgeci. |
| Particle / parçacık | Robot pose/path hipotezi ve koşullu harita. |
| ESS | Normalize weight’lerle1/sum(w²); kayıp ancestry ölçütü değil. |
| NIS | InnovationᵀS⁻¹innovation; gate sonrası selection bias olabilir. |
| RMSE | Karekök ortalama karesel hata; final error ile aynı değil. |
| Bias / sapma | Sistematik ölçüm ofseti; white noise değildir. |
| Random walk | Bias’ın dt ölçekli stokastik değişimi; q√dt. |
| Outlier / aykırı | Nominal measurement modelinden büyük sapma. |
| Dropout / kayıp | Bazı ölçüm/paketlerin teslim edilmemesi. |
| Failure / arıza | Sensörün belirli dönemde tamamen/önemli biçimde bozulması. |
| Recovery / toparlanma | Packet geri dönüşü değil, tanımlı hata sınırının ardışık süre sağlanması. |
| Oracle | Offline gerçek fault labels kullanan referans; deploy edilebilir değil. |
| Gating / kapılama | Innovation eşiğiyle ölçüm kabul/red kararı. |
| Loop closure | Önceden gidilen yerin algılanmasıyla ek constraint; yalnız kapalı rota değildir. |
| Effective n | İstatistikte gerçek bağımsız örnek sayısı; deterministic repeats n1 olabilir. |

[Algoritmalar](ALGORITHMS.md), [sensörler](SENSORS.md), [istatistik sınırları](LIMITATIONS.md).
