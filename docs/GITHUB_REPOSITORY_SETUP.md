# GitHub depo ayarları — uygulanacak öneriler

Bu dosya ayar önerisidir; uzakta depo oluşturulmadı veya ayar değiştirilmedi. Mevcut klasörde .git yok; owner/URL/author doğrulanmadı.

| Alan | Hazır metin / karar |
| --- | --- |
| Ad |2d-slam-research (mevcut proje dizininden). |
| Kısa açıklama | Python tabanlı2 B robot simülasyonu:bilinen-ID landmark EKF/FastSLAM, sensör füzyonu ve arıza deneyleri; ham LiDAR ayrı tanılama hattıdır. |
| Topics | slam, ekf-slam, fastslam, robotics, python, particle-filter, sensor-fusion, lidar-simulation, 2d-simulation, research, graduation-project |
| About / ana bağlantılar | README, docs/INDEX, docs/RESULTS, docs/LIMITATIONS, docs/REPRODUCIBILITY. Harici ana sayfa doğrulanmadı. |
| Sosyal önizleme | Mevcut docs/assets/environments.png önerilir; özgün9 ortam şekli. Yeni sonuç/kapak üretilmedi; GitHub crop önizlemesi kullanıcıca kontrol edilmeli. |
| Görünürlük | Lisans, yazarlık, mahremiyet ve veri dağıtımı netleşene kadar private önerilir. |
| Güvenlik | Private vulnerability reporting ve uygun secret scanning/push protection seçeneklerini hesap erişimine göre etkinleştir. |
| Actions | Read-only permissions; push/pull_request/manual; yalnız lightweight checks. İlk hosted run sonrasında gerçek durum değerlendirilmeli. |
| Branch / review | Varsayılan branch adı kullanıcı kararı; PR review ve başarılı yerel/hosted checks gereksinimi yayından sonra tanımlanmalı. |

CI actions sürümleri resmî [checkout](https://github.com/actions/checkout) ve [setup-python](https://github.com/actions/setup-python) kaynaklarından doğrulanarak v7 seçildi. CI dosyası JSON-compatible YAML olarak yazıldı; standart JSON parser ile tam sözdizimi kontrolü yapılabilir. GitHub çalıştırması henüz yapılmadı. Ek sertleştirme için tag yerine doğrulanmış commit SHA pinleme sonradan değerlendirilebilir; hash uydurulmadı.

[Boyut/dağıtım stratejisi](FILE_SIZE_AUDIT.md), [release checklist](GITHUB_RELEASE_CHECKLIST.md). Bu klasörde .git ve origin bulunmadığından mevcut branch/geçmiş korunarak stage ve commit yapılamadı. Kullanıcının yerel commit yetkisi mevcut; engel gerçek depo bilgisinin eksikliği. Remote adresi veya branch uydurulmadı, push yapılmadı. Güncel durum için [doğrulama](PUBLICATION_VALIDATION.md).
