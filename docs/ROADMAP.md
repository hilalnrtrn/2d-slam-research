# Tamamlanan, kısmi ve gelecekteki işler

Esas plan [46 sayfalık PDF](../documentation/G%C3%96R%C3%9C%C5%9EME-2%20ANA%20YOL%20HAR%C4%B0TASI.pdf). [Nihai denetim](../documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md) stage14–19 ve ayrı seviyeler0–12'yi atomik kalemlerle eşler. Bu yeni rehber plan yerine geçmez.

| Durum | Kapsam |
| --- | --- |
| Bildirilen kapsamda mevcut | Stage 1–13 hareket/ray/odometry, known-ID EKF/FastSLAM, noise/particle sweeps, physical encoder/IMU, fusion, faults, 9 world/13 route. |
| Özet artifact tamam |19 sayfalık birleştirilmiş XLSX; scientific reports/master/statistics ve final audits. |
| Tarihsel belge düzeni kısmi | Per-experiment15 alan log, 3 dallı kısa problem ağacı, aday başına7alan/literatür kartı. Yeni docs/ indeksi geçmiş kayıtları değiştirmez. |
| Ölçüm eksik | Detailed3.3 memory comparison; isteğe bağlı Stage 14 memory ile farklı kapsam. |
| Gerçek deney varyantı eksik | Literal raw-LiDAR→feature→SLAM/fusion. Mevcut TrackA+B bunun yerine geçmez. |
| Gelecek kapsam kararı | Feature extraction/unknown association, loop detector, dynamic objects, scalability, deployable general fault diagnosis/adaptive uncertainty. |
| Yayın kararı bekliyor | Git/remote oluşturma, lisans, author/contact, data privacy/storage ve public visibility. |

Araştırmada önerilen sıra:1)danışmanla known-ID vs raw-feature hedefini netleştir; 2)held-out map/trajectory ve başarı ölçütlerini sabitle; 3)safe re-admission veya covariance/proposal adayını seç; 4)yeni deney için ayrı protokol/train-test ayrımı oluştur. Bugün hiçbir yöntem uygulanmış veya tez seçilmiş diye ilan edilmez.

[Kanıt destekli adaylar](RESEARCH_FINDINGS.md), [danışman hazırlığı](../documentation/ADVISOR_MEETING_BRIEF.md), [yayın öncesi liste](GITHUB_RELEASE_CHECKLIST.md).
