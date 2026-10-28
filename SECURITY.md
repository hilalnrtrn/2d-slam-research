# Güvenlik politikası

Bu araştırma simülatörü üretim robotu güvenlik sistemi değildir; emniyet-kritik kullanım doğrulanmadı. Yayınlanmış sürüm/destek taahhüdü henüz yok.

## Bildirim

GitHub deposu oluşturulunca bakım sorumlusu Private Vulnerability Reporting'i etkinleştirip özel kanalı doğrulamalıdır. Şu an depo URL'si, özel e-posta ve sorumlu atanmadığı için gerçek bir iletişim adresi verilemiyor. Hassas ayrıntı, token veya kişisel veri içeren açık issue açmayın; yayın öncesi gerçek özel kanal belirlenmelidir.

Bildirim; etkilenen kaynak/commit veya hash, minimal reproduction, etki ve varsa çözüm önerisi içersin. Canlı hesap/anahtar veya tüm özel veri arşivini paylaşmayın.

## Veri mahremiyeti

Tarihsel bilimsel belgeler yerel Windows kullanıcı klasörü/komut metadata'sı içerebilir. Önceki rapor arşivine özgün kopya için verilen tercih herkese açık GitHub yayını onayı değildir. Kaynak kayıtlar değiştirilmedi; yayın kopyası ve hangi metadata'nın paylaşılacağı ayrı karardır.

.env, özel anahtar, credential dosyaları, venv ve report_package varsayılan yayın kapsamından çıkarılır. .gitignore daha önce tracked bir dosyayı geçmişten kaldırmaz. Henüz .git olmadığından geçmiş taraması yapılamadı. Genel pattern scan her serbest metin kişisel bilgisine karşı garanti değildir. [Denetim](docs/REPOSITORY_AUDIT.md), [yayın kontrolü](docs/GITHUB_RELEASE_CHECKLIST.md).
