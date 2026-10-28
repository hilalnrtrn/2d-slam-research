# 2D SLAM Research

**Landmark SLAM, fiziksel sensör modelleri ve konumlama başarısızlıkları için tekrar üretilebilir Python deney ortamı.**

Gürültü, tekerlek kayması ve sensör kesintileri robotun poz ve harita tahminini nasıl etkiler? Proje ortak sensör geçmişleriyle odometri, EKF-SLAM ve düzeltilmiş FastSLAM 1.0'ı karşılaştırır; encoder/IMU füzyonunu ve arıza sonrası toparlanmayı inceler.

![Simüle robot, tanılama ışınları ve bilinen kimlikli landmark kestirimleri](docs/assets/hero.gif)

*Stage 13 kayıtlı simülasyonu: open_sparse / corridor_traversal / clean, seed 101. Kapsam: düzlemsel simülasyon ve sentetik bilinen-ID landmark SLAM; ham LiDAR geometrisi ayrı tanılama hattıdır.*

[Hızlı başlangıç](#hızlı-başlangıç) · [Sonuçlar](#seçilmiş-sonuçlar) · [Mimari](docs/ARCHITECTURE.md) · [Belgeler](docs/INDEX.md) · [English](README.md)

## Genel Bakış

SLAM, belirsiz hareket ve çevre ölçümlerinden robotun yörüngesini ve haritasını birlikte kestirir. Bağımsız simülasyon gerçekliği, sürüklenme ve başarısızlıkların ölçülmesini sağlar. Kontrollü karşılaştırma, fiziksel modelleme ve hata analizi projenin temel değerleridir.

## Demo

![Gerçek yörünge, odometri, EKF haritası ve poz hataları](docs/assets/ekf-slam.png)

*Kayıtlı EKF örneği: gerçek yörünge ve EKF çizgileri, kesikli odometri, yıldız biçimli gerçek landmark'lar ve çarpı biçimli harita tahminleri. [Düzeltilmiş FastSLAM animasyonu](docs/assets/fastslam.gif) poz parçacıklarını da gösterir. Ham ışınlar kestirime girmez. [Kaynaklar ve SHA256](docs/assets/manifest.csv).*

## Uygulanan Yetenekler

| Bileşen | Gerçek uygulama |
| --- | --- |
| 2D simülatör | Sabit hız/açısal hız kinematiği, bağımsız gerçeklik, sonlu duvarlar ve rota katalogları. |
| LiDAR geometrisi | Ray casting, montaj dönüşümleri, çoklu sensör, görüş alanı ve kapsama. |
| Encoder ve kayma | Tam sayı darbeler, kalibrasyon, kuantalama ve boyuna kayma: [kod](simulator/physical_encoder.py). |
| Düzlemsel IMU | Gyro, ivmeölçer, bias ve random walk: [physical_imu.py](simulator/physical_imu.py); imu.py yer tutucudur. |
| Kestirim | Odometri, ortak durum EKF-SLAM ve koşullu landmark EKF'leri içeren FastSLAM **1.0**. |
| Füzyon ve arıza | Encoder/IMU/landmark füzyonu, yaklaşık kaskad PF, kesintiler, birleşik arızalar, NIS kapılama ve toparlanma tanılaması. |

## Sistem Mimarisi

```mermaid
flowchart LR
    C["Commands and physical robot"]
    G["Ground truth"]
    A["Track A: actual raw LiDAR rays"]
    Q["Range, coverage and fault diagnostics"]
    E["Encoder: integer counts"]
    I["IMU: gyro and acceleration"]
    L["Track B: synthetic known-ID landmarks"]
    F["EKF-SLAM / FastSLAM / fusion"]
    M["Pose, map and covariance"]
    V["Offline metrics and reports"]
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

Ground Truth simüle ölçüm üretimi ve çevrimdışı değerlendirmede kullanılır. Kestiricilere hareket artımları/sensör paketleri ve bilinen-ID menzil/açı gözlemleri gider; başlangıç pozu kontrollü önseldir. Ham LiDAR'dan özellik çıkarma ve bilinmeyen veri eşleme uygulanmamıştır. [Modüller ve koordinat sözleşmeleri](docs/ARCHITECTURE.md).

## Deney Tasarımı

Yöntemler ortak sensör geçmişlerini kullanır; hash ve manifestler bağımsız sensör gerçekleşimlerini kestirici değerlendirmelerinden ayırır. Stokastik karşılaştırmalarda çoğunlukla 101–105 tohumları kullanılır; deterministik fizik hücreleri beş bağımsız tekrar sayılmaz. Kapı eğitimi 201–205 tohumları değerlendirmeden ayrıdır.

Konum RMSE (m), sarılmış yön RMSE (rad), harita hatası (m), kapsama, ESS ve kapsamı tanımlı hesaplama süresi (s) izlenir. Toparlanma ölçütü aşamalar arasında değişir. Beş tohum ortalaması istatistiksel anlamlılık veya evrensel üstünlük değildir. [Deneyler](docs/EXPERIMENTS.md) · [Metrikler ve sayımlar](docs/RESULTS.md).

## Seçilmiş Sonuçlar

| Koşul | Kayıtlı konum RMSE | Mühendislik yorumu |
| --- | --- | --- |
| Stage 3, ortak 16 s rota ve tohum | Düşük/orta/yüksek gürültü: 0.006706 / 0.033505 / 0.100317 m | Tek gerçekleşimde gürültü arttıkça sürüklenme artıyor. [Kaynak](results/data/stage_3_summary_20261024_185448_579879.csv) |
| Stage 9, left_slip, curved; beş gözlem/parçacık tohumu | Odometri / EKF / FastSLAM ortalaması: 6.686865 / 0.445269 / 6.408515 m | Aynı kaymalı fiziksel girdide PF öneri desteği yetersiz kalabiliyor. [Kaynak](results/data/stage_9_master_20261024_213908_410193.csv) |
| Stage 12, slip_landmark_outliers; beş eşli tohum | fixed_EKF / gated_EKF ortalaması: 0.313297 / 0.043380 m | Bu koşulda kapılama yararlı. [Kaynak](results/data/stage_12_master_20261024_200250_700636.csv) |
| Stage 12, triple_failure; beş eşli tohum | fixed_EKF / gated_EKF ortalaması: 0.395478 / 5.262945 m | Aynı kapı başka koşulda hatayı ciddi artırıyor. [Kaynak](results/data/stage_12_master_20261024_200250_700636.csv) |

Bunlar mevcut kabul edilmiş kayıtlardır; bu sunum için deney matrisi yeniden çalıştırılmadı. Tarihsel FastSLAM yerine düzeltilmiş Stage 5/6 kayıtları esas alınır. Sensörün geri gelmesi toparlanmayı garanti etmez: [toparlanamama örneği](docs/assets/recovery-lockout.png).

![Parçacık sayısı, konum hatası ve kayıtlı hesaplama maliyeti](docs/assets/particle-tradeoff.png)

*Kabul edilmiş Stage 6 tablosundan yeniden çizim: LOW hareket gürültüsü, 0.05 m menzil gürültüsü, her parçacık sayısı için beş tohum; çubuklar örnek standart sapması. Süre veri üretimi, grafik ve dosya yazımını içermez. [Kaynak ve betik](docs/ASSET_PROVENANCE.md).*

| Failure analysis / Arıza analizi | Worlds and routes / Ortamlar ve rotalar |
| --- | --- |
| ![Recorded fixed, gated and offline oracle EKF fault comparison](docs/assets/gating-failures.png) | ![Nine simulated worlds and certified feasible ground-truth paths](docs/assets/environments.png) |

*Kayıtlı arıza karşılaştırması ve ortam çeşitliliği; özgün kaynaklar şekil indeksindedir.*

## Hızlı Başlangıç

Depo kökünde Python 3.13 ile Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c constraints-reference.txt
.\.venv\Scripts\python.exe -B demo.py
```

Linux/macOS eşdeğeri (yerelde sınanmadı):

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints-reference.txt
.venv/bin/python -B demo.py
```

Varsayılan başsız çalışma `demo_output/trajectory.png` ve `demo_output/demo.json` üretir. Tohum 101, 50 parçacık, 0.1 s aralıklı 116 adım; tam deney paketi başlamaz. Masaüstü penceresi için `--show`, çıktı yolu için `--output PATH` eklenir. Bu demo kabul edilmiş bilimsel sonuçlardan ayrıdır. [Kurulum ve sorun giderme](docs/GETTING_STARTED.md).

## Depo Yapısı

| Dizin | Görev |
| --- | --- |
| [simulator/](simulator/) | Hareket, sensör, ortam ve rota modelleri. |
| [algorithms/](algorithms/) | Odometri, EKF, FastSLAM ve füzyon. |
| [experiments/](experiments/) | Koşucular, analitik kontroller, raporlar ve denetimler. |
| [results/](results/) | Seçilmiş kabul edilmiş özetler; tam yerel geçmişler korunur. |
| [documentation/](documentation/) | Tarihsel günlükler ve yol haritası denetimleri. |
| [docs/](docs/INDEX.md) | Okuyucu rehberi ve seçilmiş görseller. |

## Mühendislik Özellikleri

- Kinematik ve sensör modelleme: [robot](simulator/robot.py), [encoder](simulator/physical_encoder.py), [IMU](simulator/physical_imu.py).
- Olasılıksal kestirim: [EKF](algorithms/baseline.py), [FastSLAM](algorithms/fastslam.py), [füzyon](algorithms/sensor_fusion.py).
- Modüler Python ve [ölçüm sözleşmeleri](docs/SENSORS.md).
- Tekrar üretilebilirlik: [ortak girdi üretimi](experiments/stage_6_engine.py), tohumlar, hash ve manifestler.
- Sayısal doğrulama: [Gaussian/Jacobian/resampling kontrolleri](experiments/stage_6_validation.py).
- Veri analizi ve hata teşhisi: [başarısızlık bulguları](docs/RESEARCH_FINDINGS.md).

## Kapsam ve Sınırlar

Landmark kimlikleri bilinir. Rotaya dönüş gerçek loop-closure detection değildir. Fiziksel encoder/IMU simülasyonu donanım deneyi değildir. Kaskad PF, zamansal artım ve ön-uç/harita korelasyonlarını ihmal eder. Oracle ile bozuk sensör dışlama otomatik teşhis değildir. NIS kapılama dayanıklılık veya toparlanma garantisi vermez. Bellek, NEES ve gerçek robot başarımı ölçülmemiştir. [Ayrıntılı sınırlar](docs/LIMITATIONS.md).

## Sonraki Araştırmalar

Kesinti sonrası güvenli ölçüm kabulü, sistematik kaymada parçacık öneri desteği ve ayrılmış ortamlarda değerlendirme kanıta dayalı adaylardır. Ham taramadan özellik çıkarma, bilinmeyen eşleme ve gerçek döngü tespiti yeni uygulama ve deney gerektirir. [Araştırma adayları](documentation/RESEARCH_CANDIDATES.md) · [Yol haritası açıkları](documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md).

## Ekip ve Kaynaklar

Yazar, kurum ve danışman bilgileri doğrulanmamıştır; yerel hesap adından kimlik çıkarılmaz. Lisans bulunmadığı için lisans seçilmemiştir. [Katkı rehberi](CONTRIBUTING.md).

Algoritmik arka plan: Thrun, Burgard ve Fox, *Probabilistic Robotics* (2005); Montemerlo ve diğerleri, *FastSLAM: A Factored Solution to the Simultaneous Localization and Mapping Problem* (2002). Bunlar arka plan kaynaklarıdır; tam uygulama eşdeğerliği iddiası değildir. [Algoritmalar](docs/ALGORITHMS.md).
