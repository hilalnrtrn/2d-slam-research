> Historical presentation audit (2026-10-25). Current preparation: [2026-10-28 validation](PUBLICATION_VALIDATION.md) and [publication data selection](PUBLICATION_DATA.md). Older README language/count descriptions below refer to that earlier snapshot.

# Dosya boyutu ve dağıtım denetimi

Tarih:2026-10-25. Boyutlar düzenleme başlangıcındaki stat envanteridir; MB=1000000 byte. .venv/.codex_tools/cache ayrıntıları yayın envanterine eklenmedi; bu dizinlerin toplamı depo denetiminde ayrıca sınıflandı. [Envanter](REPOSITORY_INVENTORY.csv), orijinal relative path/size/mtime verir.
| Grup | Dosya | MB |
| --- | --- | --- |
| algorithms | 6 | 0.022 |
| documentation | 7 | 3.650 |
| experiments | 64 | 0.669 |
| report_package | 2 | 128.748 |
| results/data | 20927 | 4870.848 |
| results/figures | 299 | 88.666 |
| simulator | 17 | 0.064 |

## Sınıflandırma ve öneri

| Sınıf | Kapsam | Yayın işlemi |
| --- | --- | --- |
| Kaynak kod |simulator, algorithms, experiments, main, requirements. | Normal Git; mevcut kod taşınmadı/değiştirilmedi. |
| Kritik bilimsel veri |Final master CSV/JSON, multiseed stats, report/audit, config/geometry/trajectory/fault manifests. | Bağlantıları koruyan küçük canonical set seçilmeli; kayıp veya sessiz exclusion yapılmamalı. |
| Sunum görselleri |docs/assets14byte-identical kopya, toplam yaklaşık5.3 MB. | README/GitHub için; duplicate bilinçli ve SHA ile izlenebilir. |
| Tam bilimsel arşiv |results/data yaklaşık4.9 GB, tüm per-run histories/caches/frames. | Git dışı veri arşivi veya seçilmiş LFS planı değerlendir; kullanıcı onayı olmadan taşı/silme/migrate etme. |
| Rapor snapshot'ı |İki özel report_package ZIP. | Kişisel provenance içerebilir; .gitignore ile yayından korunur; dosyalar yerinde kaldı. |
| Tekrar üretilebilir ara/cache |Input caches, partial dispatch/checkpoint kayıtları. | Silinmedi; resume için bazıları zorunlu, gereksiz varsayılmamalı. |
| Araç/venv |.venv, .codex_tools, __pycache__. | Yerel ortam ve assistant yardımcıları; .gitignore ile hariç. |

results/ veya CSV/JSON/PNG/GIF/XLSX için genel ignore eklenmedi. Bunun sonucu kontrolsüz “git add .” tam veriyi stage edebilir; yapılmamalı. Henüz .git yok; tracked veri ve Git history boyutu belirlenemedi. .gitignore ileride tracked dosyayı geçmişten çıkarmaz.

##50 MB üstü mevcut dosyalar

| Yol | MB |
| --- | --- |
| report_package/BITIRME_PROJESI_COMPLETE_REPORT_SOURCES_PART_01.zip | 75.149 |
| report_package/BITIRME_PROJESI_COMPLETE_REPORT_SOURCES_PART_02.zip | 53.598 |

Bu arşivler ordinary Git için büyük binary riskidir. GitHub ordinary Git push için50 MiB üstünde uyarır, 100 MiB üstünü bloklar; browser upload25 MiB ile sınırlıdır. [Resmî boyut belgesi](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github). Bu eşiklerMiB, envanterMB'dir. Kullanıcı arşiv paylaşımı için release/data hosting veya uygun LFS seçebilir; bu görevin kapsamında upload/LFS migration yapılmadı.

Görsel kopyaları kasıtlı duplicate; orijinaller taşınmadı veya optimize edilmedi. Per-run veriyi sırf aynı config label taşıyor diye duplicate sayıp silmek bilimsel tekrarları kaybettirir. Hangi set yayımlanırsa yayımlansın README/docs yerel bağlantı checker'ı o set üzerinde yeniden geçmeli.
