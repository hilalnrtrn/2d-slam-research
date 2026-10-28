# GitHub yayın öncesi kontrol listesi

Durumlar:Tamamlandı / Kontrol gerekiyor / Kullanıcı onayı gerekiyor / Eksik. Bu liste yayın yapıldığı anlamına gelmez. Son yerel kontrol kanıtı [VALIDATION_REPORT](VALIDATION_REPORT.md).

| İş | Durum | Kanıt / kalan adım |
| --- | --- | --- |
| TR/EN README ve gerçek kapsam | Tamamlandı | Aynı6 bulgu, 13 aşama, HatA/B ve bilimsel sınırlar. |
|15 istenen teknik belge ve indeks | Tamamlandı | [Belge rehberi](INDEX.md). |
| Görsel seçki/provenance | Tamamlandı |14 byte-identical asset; [figure index](FIGURE_INDEX.md). |
| Bilimsel veri/kod koruma | Tamamlandı |96 core/document SHA; original size/mtime; final raporda sonuç. |
| Bağlantı/case/AST/structure | Tamamlandı | Offline checker final sonucu validation raporunda. |
| Mevcut6 analitik test ve7 CLI help | Tamamlandı | Stage4/5/6/10/11/12 PASS; deney matrisi yok. |
| Bağımlılık consistency | Tamamlandı | Yerel pip check; fresh install değildir. |
| CI workflow ve issue/PR templates | Tamamlandı | JSON-compatible YAML parse; read-only ve short validations. |
| Hosted GitHub Actions | Kontrol gerekiyor | Repo yok, henüz çalıştırılmadı; başarı rozeti yok. |
| Mermaid gerçek renderer ve browser/GIF görünümü | Kontrol gerekiyor | Statik node/quote/edge ve decode kontrolleri; GitHub render çalıştırılmadı. |
| Clean install / ikinci OS scientific equivalence | Kontrol gerekiyor | CI Windows/Ubuntu hedefli; henüz hosted sonuç yok. |
| Git tracked files/history/secret scan | Eksik | Klasörde .git yok; status/ls-files kullanılamadı. |
| Author, institution, advisor, contact, URL | Eksik | README yer tutucuları doğrulanmalı. |
| Özel güvenlik/davranış bildirim kanalı | Eksik | Gerçek kanal publication öncesi atanmalı. |
| Lisans ve citation authorship | Kullanıcı onayı gerekiyor | Lisans/DOI/author uydurulmadı. |
| Public/private görünürlük ve privacy | Kullanıcı onayı gerekiyor | Tarihsel kullanıcı yolları/metadata; önceki ZIP tercihi public onay değil. |
|4.9 GB tam veri dağıtımı/LFS/separate archive | Kullanıcı onayı gerekiyor | [Boyut raporu](FILE_SIZE_AUDIT.md); silme/taşıma/migration yok. |
| Git init/remote/staging/commit/push/repo creation | Kullanıcı onayı gerekiyor | Hiçbiri uygulanmadı. |
| Tarihsel log/tree/candidate uniformity | Kontrol gerekiyor | Önceki roadmap audit kısmi; docs/ ziyaretçi özeti eklendi, eski belgeler değiştirilmedi. |
| Raw-feature SLAM/unknown association/loop detector | Eksik | Bilimsel future extension; sunum görevinin implementation kapsamı değil. |

Sunum dosyaları yerelde hazırdır. **Public GitHub yayını henüz tamamlanmış veya onaylanmış değildir.** Önce yazar/lisans/mahremiyet ve veri dağıtımı kararlarını verin; sonra açık onayla Git işlemleri yapılabilir. Yayın setinde link checker tekrar çalışmalı; bağlantılı scientific master/report dosyaları rastgele dışlanmamalı.

Rapor ZIP'leri önceki snapshot'tır; bu sunumla otomatik güncellenmedi. Güncel kaynak arşivi gerekiyorsa ayrı packaging isteğiyle sürümlenmeli, tarihsel ZIP overwrite edilmemeli.
