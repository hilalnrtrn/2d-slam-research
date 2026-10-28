# LiDAR, encoder ve IMU modelleri

## LiDAR

[lidar.py](../simulator/lidar.py) her ışın için finite wall-segment kesişiminin en yakınını alır; no-hit veya maxrange dışında None döner. FOV, ray sayısı, açısal çözünürlük ve menzil farklı niceliklerdir. [multi_lidar.py](../simulator/multi_lidar.py) mounting offset/yaw, FOV, source-key dedup ve coverage ölçümleri sağlar.360 degree wrap endpoint adapter'da tekrar sayılmaz.

Hat A gerçek ham ray tanılamasıdır. Hat B [landmark_observations.py](../simulator/landmark_observations.py) ile supplied ID range/bearing üretir; beam feature extraction değildir. Stage 13 duvar görüş engellemesi ekler; önceki unoccluded history'lerle aynı sensör modeli değildir. Beam budget eşitliği landmark sayısı eşitliği değildir; wall coverage SLAM map doğruluğu değildir.

## Encoder

[encoder.py](../simulator/encoder.py) erken soyut incremental-motion sensor'dır. [physical_encoder.py](../simulator/physical_encoder.py) gerçek shaft phase, ground contact ve integer cumulative quantization'ı ayırır. Ground travel=r·shaft_rotation·(1−rho); slip fiziksel GT'yi değiştirir. Pulse noise/bias/RW yalnız ölçümü bozar.

Varsayılan radius0.05 m, track0.30 m. PPR×quadrature etkin counts/rev'dir. Kuantalama cumulative shaft phase'den yapılır; örnek başına fractional phase atılmaz. [fusion_encoder_packets.py](../simulator/fusion_encoder_packets.py), 25 Hz packet reconstruction'da da integer pulses korur. Kaybolan delta packet sonradan cumulative counter ile geri alınmaz; ilan edilmiş transport varsayımıdır. Lateral tire/friction dynamics veya otomatik slip detector yoktur.

## IMU

Gerçek modül [physical_imu.py](../simulator/physical_imu.py); imu.py scaffold'dır. Horizontal level plane'de gravity xy projection0; gyro rad/s, acceleration m/s², heading rad. Accelerometer finite-exposure world velocity farkını midpoint sensor axes'e çevirir; ideal wheel-speed geçişlerinde instantaneous signal veya electrical filter iddiası yoktur.

White-noise STD örnek başınadır; RW q√dt ile eklenir. Sampling rate değişince sabit spectral density varsayımı korunmaz. Bias, drift, dropout, outage ve known mounting offset/yaw desteklenir. Stage 10 missing sample'ı son geçerli değerle causal hold eder; restoration GT reset yapmaz. Pitch/roll, 3D dynamics, temperature/vibration yoktur.

## Arızalar

[sensor_degradation.py](../simulator/sensor_degradation.py) Gaussian, outlier, dropout, bias, failure inject eder. [combined_sensor_failures.py](../simulator/combined_sensor_failures.py) timed multi-fault tanımlar. Offline labels ile runtime timestamp/availability ayrıdır. [Füzyon matematiği](ALGORITHMS.md) ve [başarısızlıklar](RESEARCH_FINDINGS.md).
