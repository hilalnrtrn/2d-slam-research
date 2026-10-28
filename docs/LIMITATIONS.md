# Bilimsel ve ürün kapsamı sınırları

| Konu | Uygulanan | Uygulanmayan / sonuç sınırı |
| --- | --- | --- |
| LiDAR | Gerçek finite-wall ray-casting, corruption, coverage/mounting. | Raw feature extraction, ICP/scan matching ve raw-LiDAR→SLAM pipeline yok. |
| Landmark | Synthetic known-ID range/bearing, Stage 13 occlusion. | Unknown association, perception detector başarımı yok. |
| Döngü | Kapalı rota, revisit, known-ID reobservation. | Place recognition veya loop-closure detection/graph constraint yok. |
| Füzyon | Joint EKF; PF ayrı motion front-end. | PF tam joint optimal inertial filtre değil; temporal/map-front-end correlations eksik. |
| Robustluk | Causal hard NIS gate ve re-admission. | Fault-type classifier/adaptive R/accel-control/new-landmark gate yok; recovery garantisi yok. |
| Oracle | Offline true-label exclusion comparison. | Deploy edilebilir teşhis veya garantili upper bound değil. |
| Fizik | Longitudinal slip, integer pulses, planar finite-exposure IMU. | Lateral tire forces, 3D gravity/pitch/roll, terrain dynamics, temperature/vibration yok. |
| Uncertainty | Finite/symmetry/PSD ve nominal ellipse diagnostics. | Kalibre covariance, formal consistency veya joint observability ispatı yok. |
| Statistics | Beş seed betimsel mean/sample SD/CI; deterministic n1. | Evrensel ranking/statistical significance iddiası yok. |
| Ürün | Python research simulator ve offline reports. | ROS2/Gazebo, real robot, deep learning, real-time navigation yok. |

Başlangıç pose/velocity bilinen öncüldür. Sonradan GT reset yok. Stale measurement reddedilir; OOS smoothing yapılmaz. Kuantalama ve delta-packet loss model seçimi tüm encoder donanımları için genellenmez.

Stage 6 rangeσ0 testinde bearingσ=.03 rad kalır; Gaussian inference için minimum rangeσ1 e-6 m kullanılır. Tamamen noiseless sensing diye tanımlanmaz. Stage7/8 clean A geometrik sıfır noise iken B nominal noise taşır.

Önceki EKF baseline10 I initialization ile yeni correlated/joint initialization adapter'ları aynı covariance modeli değildir. Corrected Stage 5 öncesi exploratory sonuçlar ayrı kalır. Memory detailed3.3'te ölçülmedi; Stage 14 optional memory dışında kısmi gereksinimdir.

Ortamlar arası bazı rotalar uygulanabilirliğe göre değişir; temel kontrollü kıyas aynı straight commands'tır. Circle/revisit geometry certificate fiziksel GT içindir, estimated pose'a collision response uygulamaz.

[Detaylı roadmap denetimi](../documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md)63 kalemde38 COMPLETE/25 PARTIAL kaydeder; MISSING0 kısmi satırlardaki eksikleri yok saymaz. Yeni sunum belgeleri bu tarihi bilimsel kabul matrisini değiştirmez. [Bulgular](RESEARCH_FINDINGS.md).
