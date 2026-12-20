# Kaba uygulama: Lin 2019 ve Tang 2024

Hocanın istediği "makaledeki yöntemi basit bir kodla uygulayıp anlamak" çalışması. Projenin geri kalanına dokunmaz; yalnızca `numpy` ve `matplotlib` gerekir.

| Dosya | İçerik |
| --- | --- |
| `ortak.py` | Hareket/ölçüm modeli, UT, parçacık işlemleri, simülasyon (iki makalenin ortak parçaları) |
| `fastslam1.py` | Karşılaştırma tabanı: FastSLAM 1.0 |
| `lin_itufastslam.py` | Lin 2019: UT ile önem örneklemesi + bulanık gürültü tahmincisi (FNE) + AGA |
| `tang_igclufastslam.py` | Tang 2024: genelleştirilmiş korentropi kayıplı (GCL) UKF + N_eff'e göre AGA |
| `karsilastir.py` | Üç yöntemi Gauss ve Gauss-dışı (aykırı ölçümlü) senaryoda karşılaştırır |
| `lin_demo.py` | Lin 2019 vs FastSLAM 1.0: Gauss + yanlış gürültü modeli; `sekiller/lin_sonuc.png` |
| `tang_demo.py` | Tang 2024 vs FastSLAM 1.0: Gauss + %10 aykırı ölçüm; `sekiller/tang_sonuc.png` |

## Nasıl çalıştırılır

Proje kök klasöründen (`pip install numpy matplotlib`):

```bash
python -m kaba_uygulama.lin_demo 
python -m kaba_uygulama.tang_demo
python -m kaba_uygulama.karsilastir     # üç yöntem birlikte (eski, uzun sürüm)
```

Demolar 20 parçacık, 300 adım, 3 tekrar kullanır ve koşuları paralel çalıştırır (her biri < 1 dk).

Her dosyanın başında makaledeki denklemlerin koddaki karşılığı ve **bilerek yapılan basitleştirmeler** yazılıdır.
Bu kodlar makalelerin birebir kopyası değildir; mantığı göstermek içindir.

Gösterim: `s` robot pozu, `θ_l` landmark, `M` parçacık sayısı, `Q` süreç gürültüsü, `R` ölçüm gürültüsü
(Lin/Tang ile aynı; PythonRobotics'te Q ve R ters adlandırılır).

## Tang'a yapılan düzeltme: sağlam landmark başlatma

İlk sürümde Tang'da yeni landmark **ilk ölçümle** başlatılıyordu; ilk ölçüm aykırıysa landmark yanlış yerde doğuyordu
(eski sonuçlarda aykırı senaryoda landmark RMSE 0.412 m idi). Artık her parçacık ilk **3 ölçümü** biriktirir, landmark bu
noktaların **medyanıyla** başlatılır ve başlangıç kovaryansı **2 kat** büyük tutulur (`saglam_baslat`, `tang_igclufastslam.py`).
Bu, makalede olmayan, bizim eklediğimiz basit bir korumadır.

## Sonuçlar (demoların gerçek çıktısı)

20 parçacık, 300 adım, 15 landmark, 3 tekrar; aynı senaryoda yöntemler aynı veriyi görür.

**Lin 2019** (`python -m kaba_uygulama.lin_demo`)

| Senaryo | Yöntem | Poz RMSE (m) | Landmark RMSE (m) | Süre (s/koşu) |
| --- | --- | --- | --- | --- |
| A) Gauss gürültü | FastSLAM 1.0 | 0.291 ± 0.154 | 0.264 | 7.3 |
| | Lin 2019 (kaba) | 0.265 ± 0.251 | 0.245 | 27.4 |
| B) Yanlış R (R_filtre = R_gerçek/2) | FastSLAM 1.0 | 0.487 ± 0.217 | 0.467 | 7.7 |
| | Lin 2019 (kaba) | 0.180 ± 0.106 | 0.165 | 27.8 |

**Tang 2024** (`python -m kaba_uygulama.tang_demo`, medyanlı başlatma ile)

| Senaryo | Yöntem | Poz RMSE (m) | Landmark RMSE (m) | Süre (s/koşu) |
| --- | --- | --- | --- | --- |
| A) Gauss gürültü | FastSLAM 1.0 | 0.291 ± 0.154 | 0.264 | 9.4 |
| | Tang 2024 (kaba) | 0.278 ± 0.199 | 0.267 | 47.5 |
| B) %10 aykırı ölçüm | FastSLAM 1.0 | 0.344 ± 0.089 | 0.323 | 10.0 |
| | Tang 2024 (kaba) | 0.149 ± 0.061 | 0.136 | 47.3 |

Süreler paralel koşuda ölçüldü (işlemciler paylaşıldığı için tek koşudan biraz uzun).

Yorum:
- Lin: gürültü modeli yanlışken FNE λ'yı büyütüp R ve Q'yu şişirir; poz hatası FastSLAM 1.0'ın yaklaşık üçte biri. Model doğruyken fark küçük.
- Tang: aykırı ölçümde poz hatası FastSLAM 1.0'ın yarısından az. Medyanlı başlatmayla landmark hatası da 0.412'den 0.136 m'ye indi.
- Gauss senaryoda iki yöntem de FastSLAM 1.0'a yakın; avantajları yalnızca model varsayımı bozulunca ortaya çıkıyor.
- Lin ~4, Tang ~5 kat yavaş (UT + korentropi iterasyonları).
- Yalnızca 3 tekrar var; kesin sonuç için makalelerdeki gibi 30–50 tekrar gerekir.

## Eski sonuçlar (`sonuclar.txt`, 400 adım, düzeltme öncesi)


| Senaryo | Yöntem | Poz RMSE (m) | Landmark RMSE (m) | Süre (s/koşu) |
| --- | --- | --- | --- | --- |
| A) Gauss gürültü | FastSLAM 1.0 | 0.332 ± 0.176 | 0.266 | 5.7 |
| | Lin 2019 (kaba) | 0.295 ± 0.299 | 0.245 | 22.3 |
| | Tang 2024 (kaba) | 0.265 ± 0.188 | 0.220 | 36.2 |
| B) %10 aykırı ölçüm | FastSLAM 1.0 | 0.411 ± 0.059 | 0.318 | 5.0 |
| | Lin 2019 (kaba) | 0.239 ± 0.072 | 0.183 | 24.8 |
| | Tang 2024 (kaba) | 0.160 ± 0.047 | 0.412 | 39.2 |

20 parçacık, 400 adım, 15 landmark, 3 tekrar; üç yöntem aynı veriyi görür.

Yorum:
- Aykırı ölçümde poz hatası en düşük Tang'da. Bu, korentropi kaybının aykırı ölçümün etkisini bastırdığını gösteriyor (makalenin iddiası).
- Tang'ın landmark hatası yüksek, çünkü bu kaba sürümde yeni landmark ilk görüldüğü ölçümle sağlamlaştırılmadan başlatılıyor. İlk ölçüm aykırıysa landmark yanlış yerde doğuyor. (Artık düzeltildi, yukarıdaki bölüme bakın.)
- Lin ve Tang 4–7 kat yavaş. Makalelerdeki zaman tablosuyla aynı yönde.
- Yalnızca 3 tekrar var; sapmalar büyük olduğu için kesin sonuç sayılmamalı. Makalelerdeki gibi 30–50 tekrar gerekir.
