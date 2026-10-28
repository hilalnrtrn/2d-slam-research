# Sistem mimarisi

```mermaid
flowchart LR
    C["Komut ve fiziksel robot"]
    G["Ground truth"]
    A["Hat A: gerçek ham LiDAR ışınları"]
    Q["Menzil / kapsama / arıza tanılaması"]
    E["Encoder: integer counts"]
    I["IMU: gyro ve ivme"]
    L["Hat B: sentetik bilinen-ID landmark"]
    F["EKF-SLAM / FastSLAM / füzyon"]
    M["Poz / harita / covariance"]
    V["Çevrimdışı metrik ve raporlar"]
    C --> G
    G --> A
    A --> Q
    G --> E
    G --> I
    G --> L
    E --> F
    I --> F
    L --> F
    F --> M
    M --> V
    G --> V
    Q --> V
```

| Katman | Kaynak | Sorumluluk |
| --- | --- | --- |
| Hareket/GT | [robot](../simulator/robot.py), [ground_truth](../simulator/ground_truth.py), [physical_encoder](../simulator/physical_encoder.py) | Komut/shaft/contact ayrımı. |
| Dünya/rota | [environment_catalog](../simulator/environment_catalog.py), [trajectory_catalog](../simulator/trajectory_catalog.py) |9 ortam, 13 aile, uygulanabilir varyantlar. |
| Hat A | [lidar](../simulator/lidar.py), [multi_lidar](../simulator/multi_lidar.py) | Ray geometry, FOV, mount, coverage ve corruption diagnostics. |
| Hat B | [landmark_observations](../simulator/landmark_observations.py), [fusion_observations](../simulator/fusion_observations.py) | Supplied ID range/bearing; Stage 13 wall occlusion. |
| Ölçüm | [physical_imu](../simulator/physical_imu.py), [encoder_packets](../simulator/fusion_encoder_packets.py) | Finite exposure, integer pulses, timestamp/availability. |
| Kestirim | [baseline](../algorithms/baseline.py), [fastslam](../algorithms/fastslam.py), [sensor_fusion](../algorithms/sensor_fusion.py) | Joint EKF ve koşullu particle map. |
| Fault/gate | [faults](../simulator/combined_sensor_failures.py), [robust fusion](../algorithms/robust_sensor_fusion.py) | Ölçüm corruption ve gözlenebilir innovation gate. |
| Çıktılar | [experiments](../experiments/) | Manifest→runner→master/stats→report/audit/figures. |

Ham ışınlardan estimator'a ok yoktur; bağlantı uygulanmadı. GT yalnız kontrollü başlangıç ve offline evaluation içindir. True fault labels sadece offline oracle/metrics tarafında; runtime estimator measurement, timestamp, availability, covariance alır.

FusionEKF ortak pose/velocity/bias/map taşır. FusionFastSLAM motion front-end'ine landmark feedback dönmez; temporal increment/map-front-end correlations ihmal edilir. Yaklaşık kaskadlı mimari tam joint inertial filter diye sunulmaz.

Kod exp numarası ile geliştirme stage numarası farklıdır; exp_12_environment_trajectory Stage 13 tür. [Deneyler](EXPERIMENTS.md), [algoritmalar](ALGORITHMS.md), [dizinler](PROJECT_STRUCTURE.md).
