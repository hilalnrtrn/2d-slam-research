# EKF-SLAM, FastSLAM 1.0 ve füzyon

## Gözlem modeli

Bilinen kimlik i için z=[range, bearing], h=[sqrt(dx²+dy²), atan2(dy, dx)−theta]. Bearing innovation sarılır. Gözlem raw-LiDAR extraction çıktısı değildir. Gaussian covariance nominal varsayımdır; fault altında gerçek distribution farklı olabilir.

## EKF-SLAM

[baseline.py](../algorithms/baseline.py), joint[x, y, theta, lm1 x, lm1 y, ...] state/covariance taşır. Prediction x=f(x, u), P=F P Fᵀ+Q; correction S=H P Hᵀ+R, K=P HᵀS⁻¹. Kod explicit inverse yerine solve kullanır. Joseph P+=(I−KH)P(I−KH)ᵀ+K R Kᵀ simetrikleştirilir.

Protected tarihsel baseline yeni landmark covariance'ını10 I ile başlatır; tam joint cross-covariance propagation ile eşdeğer değildir. [multi_lidar_adapters.py](../algorithms/multi_lidar_adapters.py) correlated native initialization ve fusion EKF joint initialization farklı modellerdir. Farklı aşamaların covariance başarımı koşulsuz birleştirilemez.

## FastSLAM 1.0

[fastslam.py](../algorithms/fastslam.py) her Particle'da pose, weight ve landmark mean/covariance dictionary tutar. Motion model'den sample edilen poz için landmark koşullu EKF'yle güncellenir.

~~~text
log p(z|particle) = -0.5*(innovationᵀ S⁻¹ innovation + logdet(S) + d*log(2*pi))
ESS = 1 / sum(w_i²)
~~~

Particle-dependent logdet korunur. Yeni landmark covariance'ı inverse observation Jacobian ile Jz R Jzᵀ başlatılır. Weight normalizasyonu log-space kullanır; nonfinite/invalid covariance açık hata üretir.

ESS<threshold*N olduğunda systematic resampling; threshold0 disabled, .2 low, .8 high corrected Stage 5 te kayıtlıdır. Resampling sonrası ESS=N kaybolan ancestry'nin geri gelmesi değildir. Pose estimate phase ve mixture/best-particle map ölçümleri aşamaya göre farklıdır.

Eski Stage 5 sonuçları exploratory/pre-correction'dır. Stage 6 full Gaussian, Jacobian initialization ve Joseph/symmetric covariance analitik oracle düzeltmesi sonrası [corrected Stage 5](../results/data/stage_5_corrected_report_20261024_200300_526719.json) ve [Stage 6 kabulü](../results/data/stage_6_validation_audit_20261024_200300_526719.json) esas alınır.

## Çoklu sensör füzyonu

[sensor_fusion.py](../algorithms/sensor_fusion.py):FusionEKF state=[x, y, theta, vx_world, vy_world, omega, bg, bax, bay, landmarks]. Accel body-frame control; gyro z=omega+bg; encoder forward velocity/yaw rate ölçer. Üçüncü encoder update bileşeni yeni bağımsız sensör değil, soft nonholonomic zero-lateral-velocity kısıtıdır.

Joint landmark initialization robot/map cross covariance taşır; ilk gözlem ayrıca yeniden update edilmez. Motion datum front-end'e bir kez girer. Stale timestamp packet açık reddedilir; delayed smoothing/retroactive correction yoktur.

FusionFastSLAM ayrı encoder/IMU front-end posterior velocity'sinden local Gaussian increment alır. Landmark feedback front-end'e dönmez; temporal increment ve front-end/map correlations ihmal edilir. Yaklaşık kaskadlı mimari tam joint inertial FastSLAM değildir.

## NIS gate ve oracle

[robust_sensor_fusion.py](../algorithms/robust_sensor_fusion.py) innovationᵀS⁻¹innovation eşik altındaysa update'i kabul eder. Clean training201–205 ve evaluation101–105 ayrıdır. Accel control ve ilk landmark initialization gate edilmez. Automatic re-admission recovery garantisi değildir.

Oracle offline simulated unreliability labels alır; deploy edilebilir teşhis veya garantili matematiksel upper bound değildir. PSD, NIS ve beş seed ellipse coverage tek başına calibration/consistency ispatlamaz. [Sınırlar](LIMITATIONS.md), [analitik validation](../experiments/stage_6_validation.py).
