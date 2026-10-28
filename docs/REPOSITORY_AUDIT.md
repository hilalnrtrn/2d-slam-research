> Historical presentation audit (2026-10-25). Current preparation: [2026-10-28 validation](PUBLICATION_VALIDATION.md) and [publication data selection](PUBLICATION_DATA.md). Older README language/count descriptions below refer to that earlier snapshot.

# Depo denetimi

Tarih:2026-10-25. Çalışma kökü C:/Projects/2d-slam-research. Bu işlem sunum/belge/CI hazırlığıdır; deney matrisi ve bilimsel görseller yeniden üretilmedi.

## Başlangıç bulguları

README yanlış biçimde Stage 0 ve uygulanmamış modüller diyordu; gerçek Stage 1–13 kanıtıyla yenilendi. main.py yalnız altyapı mesajı verir. .git klasörü yok; git status ve git ls-files “not a git repository” döndürdü. Git oluşturulmadı, remote/commit/push yapılmadı. İlk durumda docs/ ve .github/ yoktu.

## Özellik ve belge kapsamı

| Sınıf | Doğrulanan durum |
| --- | --- |
| Uygulanan |Kinematik/ray/odometry, known-ID EKF ve corrected FastSLAM 1.0, physical encoder/planar IMU, multi-sensor fusion, gating/faults, 9 world/13 route. |
| Kısmi |Raw ray diagnostics ile synthetic landmark fusion eşdeğer değil; PF cascaded approximation, general fault diagnosis değil sınırlı NIS gate. |
| Gelecek |Raw feature extraction, unknown association, actual loop detector, dynamic objects, adaptive uncertainty/generic deployment detector. |
| Tarihsel belge eksiği |Uniform15 field log, problem-tree summary, 7 field candidate/literature; memory benchmark. Yeni ziyaretçi docs/ bu geçmiş kayıtları değiştirmez. |
| Yayın eksiği |Doğrulanmış author/institution/contact/URL/license, privacy/data distribution, Git history/hosted CI/browser preview. |

Kaynak doğrulama:Python AST/importlar; esas roadmap hash ve [tamamlanma denetimi](../documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md); dört tarihsel araştırma dosyası; stage scientific Markdown/report JSON/master/audit/final-review kayıtları okundu. İçe aktarımlar standard library, NumPy, Matplotlib, Pillow içerir; pandas requirements içinde declared. Sahte ROS/real-time/real-robot yeteneği eklenmedi.

Scaffold kalıntıları simulator/imu.py ve experiments/exp_01_lidar.py işlevli entry sanılmamalı; physical_imu/exp_11_single_wall esas. Çalışan kod refactor edilmedi. [Mimari](ARCHITECTURE.md), [gerçek komutlar](REPRODUCIBILITY.md), [bilimsel doğruluk](SCIENTIFIC_ACCURACY_AUDIT.md).

## Güvenlik/mahremiyet

Seçili kaynak ve stage-level JSON'larda yüksek güvenli API-token/private-key pattern eşleşmesi0. Tarama secret bulunmadığına dair mutlak garanti değildir; tam Git history/serbest metin kişisel veri incelemesi yapılmış gibi gösterilmez. Olası credential dosya adları(cache/venv dışı):0.

Tarihsel kaynak/metadata içinde yerel kullanıcı yolu bulunan taranan dosya sayısı:17. Değerleri yeni belgelerde yayımlanmadı. Önceki ZIP için “özgün dosyaları aynen” tercihi public GitHub onayı değildir. Research kayıtlar ve ZIP'ler değiştirilmedi; yayın kopyası için privacy kararı gerekir. .env/credentials/keys/local settings/venv/report_package ignore edildi; scientific results topluca ignore edilmedi.

## Dosya yolları ve boyut

En uzun envanter relative path:133 karakter. Türkçe/Unicode esas PDF adı korunur; Markdown hedefleri URL-encoded, doküman asset adları ASCII lowercase. Windows case-insensitive existence tek başına yeterli değil; checker exact component spelling kontrol eder.


[Boyut raporu](FILE_SIZE_AUDIT.md), [tüm stat envanteri](REPOSITORY_INVENTORY.csv). Tam veriyi ordinary Git'e otomatik almak uygun değil. Dosya silme/toplu taşıma/geçmiş değiştirme/LFS migration yapılmadı.

## Korunan kaynaklar

Algoritma/simülatör/deney Python dosyaları, main.py, requirements.txt ve eski documentation için96 dosyanın SHA256 başlangıç snapshot'ı alınmıştır. Son kontrolde aynı hash'ler aranır. Tüm orijinal results/documentation/source/archive dosyalarının size/mtime değerleri de başlangıç envanteriyle kontrol edilir; tam4.9 GB veri yeniden hash edilmiş gibi iddia edilmez.

| Dosya | Başlangıç SHA256 |
| --- | --- |
| requirements.txt | 7e75c689ca28ea81dff2ec8dbd9469ef865e6eae389dc84de16b162d1234a7f6 |
| main.py | ba7ddcbf5e27f4cf333bbcd119917c2d57041c365d6e5b543e98607ace965652 |
| simulator/combined_sensor_failures.py | dbbc0a3689f216b809d653043a61dd33abc12bc0167ac29d1e6cc8387a645026 |
| simulator/encoder.py | d77c7a36c61c58b5b40652e9845658d9c254956c5bd129fb44d7d2dadd9c86ec |
| simulator/environment.py | edff8a68f7a5927d27c48eadd2d8cc3208d0855e42b66bb7ee92311b3e909caf |
| simulator/environment_catalog.py | 915e672d85d82e3eded38192a57b15bc718e6e26556b245d563dd26e478cd0df |
| simulator/fusion_encoder_packets.py | d499fcf9aa387e25bcb05148f0a604c7d9791643c7268aea28ad3ef79edfc7ef |
| simulator/fusion_observations.py | bc20dbb32c9d37583dbf99dfc4644880c6bbbe349faa3e95c028414f677fb97d |
| simulator/ground_truth.py | 4525fb4b19b4d1dca69b9ddee34ab86c9ebfde71932836c60dd70ba94da12571 |
| simulator/imu.py | 8d496b87adc162264268a8dedc14758a459584766e241a7d83874a8e76eacf48 |
| simulator/landmark_observations.py | bed93cacd332622f028dabdb8da14b62123e7a75fd6c783a9d92c923d877cdc6 |
| simulator/lidar.py | 96df9021f8de808d8dc6c3c8d8101e675bea77035c85b28a87d4b7c9ca4a0cd0 |
| simulator/multi_lidar.py | b1057cd9a54a09e86bad9bc373217831c4ed31ec04a602867b2d88d773062f02 |
| simulator/physical_encoder.py | b52005cd429258663566dab691eb73e3eacc187567f3561cb109b85e8a3f3060 |
| simulator/physical_imu.py | c93e0bedd5dc5591bcdba703277961388b8ec7f6464940432b90d4c7c04d30ea |
| simulator/robot.py | 9195d818b9e8a52967917dbcca16a90673cbcf5a3e10eafc1a6a1dd2f922c2bc |
| simulator/sensor_degradation.py | 522411c59523dbb60e2d78ddafb612ea6acd362739460378d6ecc349d572046f |
| simulator/trajectory_catalog.py | 56758156f577ef210c6929299902f1870c219db56069adc24e58a954c8cf0af1 |
| simulator/__init__.py | f4ea69628e27a34fdc86d820cae6b687f0cc49869d3173387a93aa88e3a872cd |
| algorithms/baseline.py | ccfbe4c76d88d935a3b68ea9e31c9f022246b4a515a57ec8514b01a2e6cd0be9 |
| algorithms/fastslam.py | b6e6417a316ba4d95ee2d4f14c83fa1bff87cf93cef12e6b70899699c7deb4bc |
| algorithms/multi_lidar_adapters.py | 47364248f69d8cc06ccea7b6f4f68d52d245fa5461a1e9fe4fc26dd544217f47 |
| algorithms/robust_sensor_fusion.py | 05e9a6dbfa22cd1a96a8687ad03161dae09bcb0f00c6443cdbfebf37fac5addd |
| algorithms/sensor_fusion.py | 6d69aaba2f8f31269f9b4698ba553944044ade13753e37266530d13fe11e2421 |
| algorithms/__init__.py | 085ec994d43f9d34bfa467b6f13d41b514ba8e62426ec345a1045e33c7703cf0 |
| experiments/exp_00_simulator_validation.py | b42f53c81ed89c7ded598b00c26665012812a4cef9911303ee426e21e620c67c |
| experiments/exp_01_lidar.py | 457fa5c6b39fa1e33d11d0a7d20261096d3a7594d1608ebbf066eb275d8c05d4 |
| experiments/exp_01_lidar_utils.py | 16b07548be5e48fecabb8a261fc6bca7b3083c711b85a00a75c80b7ef5168e1e |
| experiments/exp_02_odometry.py | ca1834a58b93f2f5c956ad5de8bf02473a9fca26b5a5a217f5bb733b7a8581af |
| experiments/exp_03_baseline.py | 84626a9c8f5c58483f1915ee06fe19c43c1f664c754446881c37f62ed1edbb9a |
| experiments/exp_04_fastslam.py | 9cead258a2f8479381526a9ff0d4e8355b90f01884baf70bab29d7ca9cacbfbc |
| experiments/exp_05_fastslam_parameters.py | 58fdac1c14f99811caf6f6de31801578d2a0a43a5953a703154d0dff24737532 |
| experiments/exp_06_sensor_degradation.py | 215d965af6025ca91ef4f3bfb4ec6b74a3d7f90e8441e11f74b8044b8b522280 |
| experiments/exp_07_multi_lidar.py | 1bebdede124445374db0e30c969a1f6fae8de56d5dc7732a2653d383b40c6215 |
| experiments/exp_08_encoder_slip.py | f5c9cd8d795e0ab2aaa9af77390ba6c5936b928ab001c63273444da79b1edbda |
| experiments/exp_09_imu.py | 2b1348bb369cff047935a0f4d2f9b4839ef03ad532b5181fadb5db2cf6b495f0 |
| experiments/exp_10_sensor_fusion.py | 1b8ac0986a98098319d8c7db674fe5bc9ba87e7de3753f5e3c13c4e30af74d78 |
| experiments/exp_11_combined_failures.py | a8af582a65c55c451f2e286c9215d4a5b37c2be432779788a6e30af6fb50848c |
| experiments/exp_11_single_wall.py | ea56d00ad40bb516f3b88b5d823be5dcb484d0a7dafa8bd93c48dd55b6d4c5ec |
| experiments/exp_12_corner.py | e32a3f6c5178c2fae5b2a4e0b916ba98bf6ebcbfb0e906f95c91b6a7089d995c |
| experiments/exp_12_environment_trajectory.py | 770e3dba27f42cba47ee08ad500ecd4906150077693eb8ca997d8cd7f69d20aa |
| experiments/exp_13_corridor.py | 243f467696d49432c0388915ef6bc4e9428885a8bc7cbd8a9e9a250c8e66520f |
| experiments/exp_14_complex_environment.py | b027ea592562f0ab19d89afd09fe67172284206cf602c34a4295c6a1fbab19b1 |
| experiments/stage_10_engine.py | c5ce3196227318ae46a6532b20a441a7f02f6ff26b50d774f58db3f693e9379b |
| experiments/stage_10_final_review.py | 70905fe338fe4e99d8077b4c441ff055ebe8fad67fac53cc6e4277ed1de474b8 |
| experiments/stage_10_reporting.py | 68adcac5befaf68b8cfa12bfa22fd11921e8669ff6e53493597805d23d9bbd30 |
| experiments/stage_10_validation.py | 59b8fce07ece082ac3506db088f69221fef0accbd7c37fcc55302254ad2117ec |
| experiments/stage_10_visualization.py | 2049e18b4dc1fbb9fc66ffd75d65c49ca43fe4668fdc53f8e299df8748c01e94 |
| experiments/stage_11_encoder_baseline.py | 3628cfde91ad88a802025376d247ec60a288c1d8a923cd4e9edddcf3dd0311c1 |
| experiments/stage_11_engine.py | 24a6476ec6e65d596f1e18b84886417697b03e616732cb9e802753ff73b6b7cb |
| experiments/stage_11_reporting.py | a3b34ff5efa3ada404200eafa7adec36f6ab3e15d5391520dfe806a21f1d0f8f |
| experiments/stage_11_validation.py | 67484070d732b4c327ce61aa06936b25e5b845b84d561fcee9e872c1ad632a9c |
| experiments/stage_11_visualization.py | a08905fe5f06f27fc7ec3bafadadcb6db76dc455b4bfc633ea35c3e79e3c7dd1 |
| experiments/stage_12_engine.py | 745aa262e26092ae1a2d97307fa83e162d4534dcc1dcde2b94c10fe108ee220c |
| experiments/stage_12_inputs.py | 899039ef88cc8133af3618e1657c0fd4ad25f4175c901c48559c5851af34ee31 |
| experiments/stage_12_reporting.py | 24369676e885c58ec9fea76b8534dd111213abb18a1ccb5be6e1158764167439 |
| experiments/stage_12_validation.py | 89a6e0ad16a8cd0f62ff36c11df33d95cf0f9ad35a655fa05a783a244680deda |
| experiments/stage_12_visualization.py | 4d8f5079cfd02ab3760b4dfc09291452da06b3f9976be78b74e0b18f0ddfc92d |
| experiments/stage_13_engine.py | a8ff804a210c3e1d9b5ce9abb3c98878e79f2e1507b8920b855b818e2fc81ed6 |
| experiments/stage_13_inputs.py | 43703203cce17d647725be55f11398fa386ab362206ba21164c8461fb16208f7 |
| experiments/stage_13_reporting.py | 3bd08c7b6e487d2733a20773e6cdd766ee7b598df25ca81c8762a1dccae6b636 |
| experiments/stage_13_review.py | e8906786996fbe754f37d8ea5f18fed98bb9207fbf95148474fda75757045adf |
| experiments/stage_13_supplement.py | 4dccddb1873eb86cbc31a2e83bf5c0065a1be4fd6048385b943e72e6fec4bcde |
| experiments/stage_13_validation.py | 0d3ea5aca9bb8e670505037538b0853f1e29db225ba2babc10f738b8de5ee749 |
| experiments/stage_13_visualization.py | dcf50f77334f64398a444d434f86aa41fac2016323b5cee2d826c618f1a81e4b |
| experiments/stage_3_visualization.py | 4b33346dc2b1196ade70b09c227d27e8b4db3cd875ad72cc5d545ca005253e31 |
| experiments/stage_4_validation.py | f406432c729e5fcbab1a030c60c645a561ccf4ffb79a58d8e20fb3270da511e0 |
| experiments/stage_4_visualization.py | 0e383303456841848afea5053cdeb0d226850588cd94ad23447b4bf9676176ce |
| experiments/stage_5_audit.py | e3190febcfba73f49036ae72aae5c2007872f1c33fe0cb03034390f161b9591a |
| experiments/stage_5_completion.py | 4affc6c43ce4d11b380de4a6fbcbff4ec05c9ea1bbae07e7ee41fb4f1ecf4e08 |
| experiments/stage_5_validation.py | 036d8ab139d14e346aba006936c86aac6633c32b155cf977a8bc83efed01a7e3 |
| experiments/stage_6_engine.py | 556fe3b98d19961dac52e2398a4d4840ef758ae42009971b309d804fe8f15d04 |
| experiments/stage_6_validation.py | bb96ccd8668efb3df9a2788e7dadbf2d0118eb3c585a97e6fc900e17737dd012 |
| experiments/stage_6_visualization.py | 820b1fe7aedd830bdab4e6325993154091032158a6b381336ab67a7a56f2865a |
| experiments/stage_7_audit.py | 19f9576dd6a47ec1fe9829fc927aef78f3564db292698b99812ec4cec62b93ae |
| experiments/stage_7_engine.py | 1b5781571197f15b2528d6b7eb236b145e8038ff4c0b59ab7eb7bf09eceab9f7 |
| experiments/stage_7_validation.py | 979abe4c8a2334e70fef1e7145be75f746fbc7e62823c9a4f7923a56c38a0278 |
| experiments/stage_7_visualization.py | 3168dc3521c3bdf61e6059ad9fa8e6a17b594e6134aefd92d76715d5c0fdc175 |
| experiments/stage_8_audit.py | a7fb144e31f9e6b9addb8b0b1d984f54ed2c96c5600bd3739d1a70ace9ac11a4 |
| experiments/stage_8_engine.py | f918a94fa61b5e9236859449bc449e1dadba4821c66ea795eee74b3d3ecaf2cd |
| experiments/stage_8_reporting.py | d93d7c7eb397cb0b4a9b7315e848ff39b6f90bc40994cb63000ca79d9b0a5886 |
| experiments/stage_8_validation.py | 0c435703d34bcaa90be7876d77f70de5ca37cc4e698c1051d3f987cd7aeff8ff |
| experiments/stage_8_visualization.py | f5c6b2f4aaca277bd66ce4cf7c0479aa1f25b19fc4caa9981dfd4da14fd1b421 |
| experiments/stage_9_audit.py | e39e27641646c7f9321a38c561fb3c1bb0c1f88769996826bbda2ae74d8c3614 |
| experiments/stage_9_engine.py | a9094ea2772fcbe7ac5f12c86451cbe09bcd1a3f5b8c22ca0fd222433d350abd |
| experiments/stage_9_reporting.py | c67de25772ee51c3530ab4776092ef190fb72ad0c8c334c5996aace2e9bc7635 |
| experiments/stage_9_validation.py | 0ae664290ed0f2d4812acf031b4661532d11cf8fd1cf3c13859d2ce0a341454c |
| experiments/stage_9_visualization.py | 6eff17a8fead5cbba5a327be9b35c14e79630f6c97915e084ca1041a2b2f3fb8 |
| experiments/__init__.py | e5972cab19bab432def54ef7666c7d8ee6c146330a32f0f0715e073a9ecad208 |
| documentation/ADVISOR_MEETING_BRIEF.md | 6969f1217a96a9704d6c2ce2fc175ad69f27fd6149c30aebc33a891074b328d3 |
| documentation/EXPERIMENT_LOG.md | 1c6cb65d4fa4f45935a4bdb1a0a2d166e1afdfc805c6e484ba627952abad6513 |
| documentation/FINAL_ROADMAP_COMPLETENESS_AUDIT.md | 7605686e5609bb00872b7d552826e8bdca499be75fd77d922401fd86546f56cf |
| documentation/GÖRÜŞME-2 ANA YOL HARİTASI.pdf | 20719c81a304f812cbeb444edf6ead8c3cc4db3ef0acc06bcde7e7aad19a832b |
| documentation/MEETING_NOTES.md | 09aaa27a39aa71a1e6fffb6c45cab09541748eebe33477e27d2c6270be36ef46 |
| documentation/PROBLEM_TREE.md | 3cd78c2b8c333427cea338012f144490b4f932959c73a948be8f15cb653945cc |
| documentation/RESEARCH_CANDIDATES.md | 2f5c0298956c34aaa7d88a1160b134b3fe33196c105e71abb5ec1d43b9fdc87c |

## Uygulanan sunum değişiklikleri

Türkçe/English README, teknik rehberler, 14 orijinal görsel kopyası, figure checksum manifest, lightweight CI, issue/PR templates, contribution/conduct/security/changelog ve .gitignore oluşturuldu. [Son doğrulama](VALIDATION_REPORT.md) hangi kontrollerin gerçekten çalıştığını ayırır. [Release checklist](GITHUB_RELEASE_CHECKLIST.md) çözülmeyen kararları listeler.
