# Klasörler ve dosyaların görevi

~~~text
2d-slam-research/
  README.md / README_EN.md        ziyaretçi sunumu
  main.py                        eski altyapı mesajı;GUI launcher değil
  simulator/                     robot,geometry,sensors,faults,catalogs
  algorithms/                    baseline,FastSLAM,native adapters,fusion
  experiments/                   CLI,engine,metrics,reporting,validation,visualization
  documentation/                 değiştirilmemiş esas roadmap ve tarihsel araştırma
  docs/                          ziyaretçi teknik rehberleri ve denetimler
    assets/                      özgün görsellerin küçük seçkisi ve checksum manifesti
  results/data/                  CSV/JSON/JSON.GZ/master/statistics/Excel
  results/figures/               özgün PNG ve GIF
  report_package/                önceki kaynak arşivi;özel yayın kararı gerektirir
  .github/                       CI,issue/PR şablonları,offline checker
~~~

[simulator/imu.py](../simulator/imu.py) ve [exp_01_lidar.py](../experiments/exp_01_lidar.py) scaffold kalıntılarıdır; gerçek modeller [physical_imu.py](../simulator/physical_imu.py) ve [exp_11_single_wall.py](../experiments/exp_11_single_wall.py) içindedir. main.py'nin mesajı proje yeteneklerinin bütünü değildir.

Geliştirme stage numarası CLI exp numarasıyla aynı değildir. Örnek:exp_05_fastslam_parameters Stage 6, exp_12_environment_trajectory Stage 13. [Deney eşlemesi](EXPERIMENTS.md).

Tarihsel dosyalar taşınmadı/silinmedi. docs/ bunların ziyaretçi indeksidir; documentation/ veya scientific report'ları değiştirmez. Rapor ZIP'leri bu sunumdan önce hazırlanmış sabit kaynak snapshot'ıdır; güncel README/docs içerdiği varsayılmamalı.

.git klasörü/remote yok; Git tracked/untracked veya geçmiş secret taraması henüz mümkün değil. .venv ve .codex_tools yerel çalışma yardımcılarıdır; yayın paketi değildir. [Envanter](REPOSITORY_INVENTORY.csv), [boyut stratejisi](FILE_SIZE_AUDIT.md), [yayın kontrolü](GITHUB_RELEASE_CHECKLIST.md).
