> Historical presentation audit (2026-10-25). Current preparation: [2026-10-28 validation](PUBLICATION_VALIDATION.md) and [publication data selection](PUBLICATION_DATA.md). Older README language/count descriptions below refer to that earlier snapshot.

# Yerel doğrulama ve değişiklik raporu

Tarih:2026-10-25. Python 3.13.3. Bu çalışma sunum/dokümantasyon/CI hazırlığıdır;bilimsel matris,simulation run veya PNG/GIF üretim komutu çalıştırılmadı. Var olan14 görsel değiştirilmeden kopyalandı.

## Sonuç

- Mevcut6 analitik doğrulama:6 PASS,0 FAIL.
- CLI yardım:7/7 exit0;yalnız --help,deney yürütülmedi.
- pip check:PASS (“No broken requirements found.”);fresh install yapılmadı.
- Offline checker:89 Python dosyası AST,34 Markdown dosyası,372 yerel bağlantı/case,3 Mermaid statik diagram kontrolü,PASS.
-11 external URL ağdan doğrulanmadı;badges/GitHub resmî kaynak linkleridir.
- CI workflow ve template config JSON-compatible YAML:JSON parser ile PASS;GitHub hosted run yok.
-14 asset source/copy SHA256 aynı;PNG açıldı,GIF bütün frameler decode edildi ve hareketli frameler farklı.
-96 korunan core/document dosyası SHA256 aynı;21322 orijinal source/research/results/archive dosyasının size/mtime snapshot'ı aynı.
- Bilimsel tablo spot-check:Stage3 üç RMSE,Stage9 paired means,Stage10 deterministic final heading,Stage12 paired5 seed means ve TR/EN numeric parity PASS. Stage13 nominal111/117 saved statistics sayımı doğrulandı.
- Credential pattern taraması:180 kaynak/stage metadata dosyasında high-confidence token/private-key eşleşmesi0;cache/venv dışı credential filename0.17 dosyada yerel kullanıcı yolu metadata'sı var;kişisel değerler yeni rapora kopyalanmadı.
- git status/ls-files kullanılamadı:klasör Git deposu değil. Bu bilimsel test başarısızlığı değildir;tracked/history bilgisi elde edilemedi.

Checksum kontrolü96 seçili kritik dosyaya aittir;4.9 GBverinin tamamı yeniden hash edildi iddiası yok. Orijinal veri bütünlüğü için tüm21322 dosyada stat kontrolü yapıldı.

## Çalıştırılan mevcut analitik kontroller

Her satır python -B -m experiments.MODUL biçiminde çalıştırıldı;BLAS thread sayısı1,headless backend. Toplam birkaç saniyelik küçük testlerdir;Stage13 geometric117 pairing ve full acceptance suites tekrar çalıştırılmadı.

| Modül | Sonuç | Kapsam |
| --- | --- | --- |
| stage_4_validation | PASS | Prediction/initialization/correction,finite/symmetric,angle wrapping. |
| stage_5_validation | PASS | Weight normalization,resampling,independent landmark map copies. |
| stage_6_validation | PASS | Full Gaussian logdet/Jacobian covariance/Joseph/invalid-state/determinism. |
| stage_10_validation | PASS | Planar IMU transforms,bias,white/RW,rate,dropout/restoration. |
| stage_11_validation | PASS | Fusion Jacobian/Joseph/joint initialization,no duplicate update,integer25 Hz pulses. |
| stage_12_validation | PASS | Fault boundaries,RNG,causal gate/whitelist,recovery classes,26 scenario definitions. |


## CLI komutlarının kaynaktan ve yardımdan doğrulanması

exp_00_simulator_validation,exp_02_odometry,exp_03_baseline,exp_04_fastslam,exp_05_fastslam_parameters,exp_09_imu,exp_12_environment_trajectory --help exit0. Diğer suite flags argparse kaynağından kontrol edildi;tam suite komutu yürütülmedi. Kare/LiDAR demo çalıştırılmadı;komutların davranışı koddan belgelendi. main.py altyapı mesajı olduğu açıklandı.

## Medya bütünlüğü

| Görsel | Format | Piksel | Frame | Farklı frame |
| --- | --- | --- | --- | --- |
| hero.gif | GIF | [1200, 500] | 27 | 27 |
| robot-motion.gif | GIF | [800, 600] | 55 | 55 |
| lidar.png | PNG | [1335, 1035] | 1 | tek PNG |
| odometry-drift.png | PNG | [2385, 742] | 1 | tek PNG |
| ekf-slam.png | PNG | [2061, 643] | 1 | tek PNG |
| fastslam.gif | GIF | [525, 412] | 30 | 30 |
| wheel-slip.png | PNG | [2223, 781] | 1 | tek PNG |
| imu-drift.png | PNG | [1350, 675] | 1 | tek PNG |
| fusion.png | PNG | [1305, 725] | 1 | tek PNG |
| gating-failures.png | PNG | [1450, 725] | 1 | tek PNG |
| environments.png | PNG | [1899, 1570] | 1 | tek PNG |
| trajectories.png | PNG | [1870, 1712] | 1 | tek PNG |
| recovery-lockout.png | PNG | [1724, 1142] | 1 | tek PNG |
| odometry-noise.png | PNG | [1635, 660] | 1 | tek PNG |


GIF decode/hash hareketli farklı frameleri doğrular;gerçek GitHub browser görüntüleme yapılmış gibi gösterilmez. Seçili PNG'lerden environment/slip/fusion/gating/lockout görselleri yerel olarak da incelendi. ÜçMermaid şeması quoted node/edge ve declaration açısından statik doğrulandı;tam Mermaid renderer çalıştırılmadı.

## Kalan kontrol ve kararlar

Hosted Actions,gerçek Mermaid/browser render,clean installation,ikinciOS bilimsel eşdeğerlik ve Git history henüz sınanmadı. Author/institution/advisor/contact/URL/licence doğrulaması,mahremiyet ve büyük veri dağıtımı kullanıcı kararıdır. Public repo oluşturma/commit/push yapılmadı. .gitignore geçmişi temizlemez;results topluca ignore edilmedi. report_package snapshot'ı önceki belgeleri taşır;otomatik güncellenmedi.

## Dosya değişiklikleri

**Yeni53 dosya;düzenlenen1 dosya:README.md.** Git diff yerine bu görevin başlangıç dosya incelemesi ve oluşturulan yollar kullanıldı. Hiçbir orijinal scientific report veya araştırma geçmişi düzenlenmedi.

| İşlem | Göreli yol |
| --- | --- |
| Düzenlendi | README.md |
| Oluşturuldu | .github/ISSUE_TEMPLATE/bug_report.md |
| Oluşturuldu | .github/ISSUE_TEMPLATE/config.yml |
| Oluşturuldu | .github/ISSUE_TEMPLATE/documentation.md |
| Oluşturuldu | .github/ISSUE_TEMPLATE/experiment_inconsistency.md |
| Oluşturuldu | .github/ISSUE_TEMPLATE/feature_request.md |
| Oluşturuldu | .github/PULL_REQUEST_TEMPLATE.md |
| Oluşturuldu | .github/scripts/check_repository.py |
| Oluşturuldu | .github/workflows/ci.yml |
| Oluşturuldu | .gitignore |
| Oluşturuldu | CHANGELOG.md |
| Oluşturuldu | CODE_OF_CONDUCT.md |
| Oluşturuldu | CONTRIBUTING.md |
| Oluşturuldu | README_EN.md |
| Oluşturuldu | SECURITY.md |
| Oluşturuldu | docs/ALGORITHMS.md |
| Oluşturuldu | docs/ARCHITECTURE.md |
| Oluşturuldu | docs/EXPERIMENTS.md |
| Oluşturuldu | docs/FAQ.md |
| Oluşturuldu | docs/FIGURE_INDEX.md |
| Oluşturuldu | docs/FILE_SIZE_AUDIT.md |
| Oluşturuldu | docs/GETTING_STARTED.md |
| Oluşturuldu | docs/GITHUB_RELEASE_CHECKLIST.md |
| Oluşturuldu | docs/GITHUB_REPOSITORY_SETUP.md |
| Oluşturuldu | docs/GLOSSARY.md |
| Oluşturuldu | docs/INDEX.md |
| Oluşturuldu | docs/LIMITATIONS.md |
| Oluşturuldu | docs/PROJECT_OVERVIEW.md |
| Oluşturuldu | docs/PROJECT_STRUCTURE.md |
| Oluşturuldu | docs/REPOSITORY_AUDIT.md |
| Oluşturuldu | docs/REPOSITORY_INVENTORY.csv |
| Oluşturuldu | docs/REPRODUCIBILITY.md |
| Oluşturuldu | docs/RESEARCH_FINDINGS.md |
| Oluşturuldu | docs/RESULTS.md |
| Oluşturuldu | docs/ROADMAP.md |
| Oluşturuldu | docs/SCIENTIFIC_ACCURACY_AUDIT.md |
| Oluşturuldu | docs/SENSORS.md |
| Oluşturuldu | docs/SIMULATOR.md |
| Oluşturuldu | docs/VALIDATION_REPORT.md |
| Oluşturuldu | docs/assets/ekf-slam.png |
| Oluşturuldu | docs/assets/environments.png |
| Oluşturuldu | docs/assets/fastslam.gif |
| Oluşturuldu | docs/assets/fusion.png |
| Oluşturuldu | docs/assets/gating-failures.png |
| Oluşturuldu | docs/assets/hero.gif |
| Oluşturuldu | docs/assets/imu-drift.png |
| Oluşturuldu | docs/assets/lidar.png |
| Oluşturuldu | docs/assets/manifest.csv |
| Oluşturuldu | docs/assets/odometry-drift.png |
| Oluşturuldu | docs/assets/odometry-noise.png |
| Oluşturuldu | docs/assets/recovery-lockout.png |
| Oluşturuldu | docs/assets/robot-motion.gif |
| Oluşturuldu | docs/assets/trajectories.png |
| Oluşturuldu | docs/assets/wheel-slip.png |
