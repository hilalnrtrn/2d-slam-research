# Katkı rehberi

Katkılar Türkçe açıklamayla, gerektiğinde English README güncellemesiyle hazırlanmalı. Önce [mimari](docs/ARCHITECTURE.md), [sınırlar](docs/LIMITATIONS.md) ve [mevcut deneyler](docs/EXPERIMENTS.md) okunmalı. Lisans henüz seçilmedi; katkı ve dağıtım koşulları bakım sorumlusu tarafından netleştirilmelidir.

## Kod ve güvenli değişiklik

Küçük, açık kapsamlı değişiklikler yapın. Çalışan algoritma/deney koduna sırf biçim için toplu müdahale etmeyin. SI birimleri, açı wrapping, covariance simetrisi/PSD ve explicit invalid-state error davranışı korunsun. Yeni bağımlılığın gerekçesi ve ortam etkisi açıklansın.

## Deney protokolü

Yeni deneyde amaç, ortam/rota, sensör/model, algoritma sürümü, config, seed, input hash, beklenen ve gerçek sonuç, metric definitions, timing scope, figür yolları, limitations ve araştırma sorusu bulunmalı. Paired comparison aynı veri/uygun öncüllerle yapılmalı; train/test ayrılmalı. Raw rays ile known-ID landmark surrogate karıştırılmamalı.

Timestamp/run_id ile yeni artifact yazın; tarihsel veriyi overwrite etmeyin. Başarısızlık/divergence/null/censored sonuçları koruyun. Algorithm correction sonrası eski sonuçları sessizce güncellemeyin; yeni sürüm/master ve provenance ekleyin. Büyük matrisi öneri olarak otomatik başlatmayın.

## Belgeler ve testler

[Hafif checker](.github/scripts/check_repository.py), stage4/5/6/10/11/12 analitik kontroller ve pip check yeterli başlangıçtır. Daha geniş kontrol, gerçek değişikliğin riskine göre seçilmeli. Görsel kopyasında original path, stage, SHA256 ve açıklama [manifestte](docs/assets/manifest.csv) bulunmalı.

PR açıklamasında değişiklik, gerekçe, etkilenen modüller, tests, scientific impact ve compatibility yazın. Deney sonucu uyuşmazlığı için [özel şablon](.github/ISSUE_TEMPLATE/experiment_inconsistency.md); güvenlik için [politika](SECURITY.md). Token/kişisel yol paylaşmayın.
