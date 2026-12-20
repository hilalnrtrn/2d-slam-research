# Kaba uygulama: Lin 2019 ve Tang 2024

Hocanın istediği "makaledeki yöntemi basit bir kodla uygulayıp anlamak" çalışması. Projenin geri kalanına dokunmaz; yalnızca `numpy` ve `matplotlib` gerekir.

| Dosya | İçerik |
| --- | --- |
| `ortak.py` | Hareket/ölçüm modeli, UT, parçacık işlemleri, simülasyon (iki makalenin ortak parçaları) |
| `fastslam1.py` | Karşılaştırma tabanı 1: FastSLAM 1.0 (öneri = sadece hareket modeli) |
| `ufastslam.py` | Karşılaştırma tabanı 2: UFastSLAM = UKF'li FastSLAM 2.0 (Lin ve Tang'ın üzerine kurulduğu yapı) |
| `lin_itufastslam.py` | Lin 2019: UT ile önem örneklemesi + bulanık gürültü tahmincisi (FNE) + AGA |
| `tang_igclufastslam.py` | Tang 2024: genelleştirilmiş korentropi kayıplı (GCL) UKF + N_eff'e göre AGA |
| `karsilastir.py` | Üç yöntemi Gauss ve Gauss-dışı (aykırı ölçümlü) senaryoda karşılaştırır |
| `lin_demo.py` | Lin 2019: 1.0 / UFastSLAM / yalnız FNE / yalnız AGA / tam Lin; Gauss + yanlış R; `sekiller/lin_sonuc.png` |
| `tang_demo.py` | Tang 2024: 1.0 / UFastSLAM / yalnız GCL / tam Tang; Gauss + %10 aykırı; `sekiller/tang_sonuc.png` |
| `demo_ortak.py` | İki demonun ortak kısmı: paralel koşu, tablo, yörünge çizimi |
| `rapor/` | Hocaya sunulacak PDF rapor ([Lin_Tang_Kaba_Uygulama_Raporu.pdf](rapor/Lin_Tang_Kaba_Uygulama_Raporu.pdf)) ve onu üreten `rapor_olustur.py` |

## Nasıl çalıştırılır

Proje kök klasöründen (`pip install numpy matplotlib`):

```bash
python -m kaba_uygulama.lin_demo 
python -m kaba_uygulama.tang_demo
python -m kaba_uygulama.karsilastir     # üç yöntem birlikte (eski, uzun sürüm)
python -m kaba_uygulama.rapor.rapor_olustur   # PDF raporu yeniden üretir (reportlab gerekir)
```

Demolar 20 parçacık, 300 adım, 3 tekrar kullanır ve koşuları paralel çalıştırır (12 çekirdekte her biri ~1 dk 45 sn).

Her dosyanın başında makaledeki denklemlerin koddaki karşılığı ve **bilerek yapılan basitleştirmeler** yazılıdır.
Bu kodlar makalelerin birebir kopyası değildir; mantığı göstermek içindir.

Gösterim: `s` robot pozu, `θ_l` landmark, `M` parçacık sayısı, `Q` süreç gürültüsü, `R` ölçüm gürültüsü
(Lin/Tang ile aynı; PythonRobotics'te Q ve R ters adlandırılır).

## Tang'a yapılan düzeltme: sağlam landmark başlatma

İlk sürümde Tang'da yeni landmark **ilk ölçümle** başlatılıyordu; ilk ölçüm aykırıysa landmark yanlış yerde doğuyordu
(eski sonuçlarda aykırı senaryoda landmark RMSE 0.412 m idi). Artık her parçacık ilk **3 ölçümü** biriktirir, landmark bu
noktaların **medyanıyla** başlatılır ve başlangıç kovaryansı **2 kat** büyük tutulur (`saglam_baslat`, `tang_igclufastslam.py`).
Bu, makalede olmayan, bizim eklediğimiz basit bir korumadır.

## Neden üç kademeli karşılaştırma? (UFastSLAM + ablasyon)

Lin ve Tang, FastSLAM 1.0'ın değil **UFastSLAM**'in (UKF'li FastSLAM 2.0: poz, ölçümlerle düzeltilmiş dağılımdan örneklenir)
üzerine kuruludur. Yalnızca FastSLAM 1.0 ile karşılaştırınca iki iyileşme karışır:
**FastSLAM 1.0 → UFastSLAM** = ölçümü öneri dağılımında kullanmak (makalelerin katkısı değil);
**UFastSLAM → Lin/Tang** = makalenin kendi katkısı. Ablasyon varyantları katkıları tek tek ayırır:
`lin_itufastslam.step(..., fne_acik, aga_acik)`, `tang_igclufastslam.step(..., aga_acik)`;
`ufastslam.step` = Lin'in adımı FNE ve AGA kapalı (λ = 0, normal yeniden örnekleme).

## Sonuçlar (demoların gerçek çıktısı)

20 parçacık, 300 adım, 15 landmark, 3 tekrar (seed 0,1,2); aynı senaryoda tüm yöntemler aynı veriyi görür.
Süreler paralel koşuda ölçüldü (çekirdekler paylaşıldığı için tek koşudan uzun); oranlara bakın.

**Lin 2019** (`python -m kaba_uygulama.lin_demo`)

| Senaryo | Yöntem | Poz RMSE (m) | Landmark RMSE (m) | Süre (s/koşu) |
| --- | --- | --- | --- | --- |
| A) Gauss gürültü | FastSLAM 1.0 | 0.291 ± 0.154 | 0.264 | 8.0 |
| | UFastSLAM | 0.224 ± 0.093 | 0.221 | 41.9 |
| | Lin: yalnız FNE | 0.221 ± 0.114 | 0.208 | 44.4 |
| | Lin: yalnız AGA | 0.282 ± 0.249 | 0.265 | 45.5 |
| | Lin 2019 (FNE + AGA) | 0.265 ± 0.251 | 0.245 | 44.0 |
| B) Yanlış R (R_filtre = R_gerçek/2) | FastSLAM 1.0 | 0.487 ± 0.217 | 0.467 | 9.7 |
| | UFastSLAM | 0.348 ± 0.161 | 0.329 | 41.7 |
| | Lin: yalnız FNE | 0.382 ± 0.150 | 0.372 | 46.2 |
| | Lin: yalnız AGA | 0.246 ± 0.141 | 0.233 | 46.1 |
| | Lin 2019 (FNE + AGA) | **0.180 ± 0.106** | **0.165** | 42.9 |

FNE çıktısı (tekrar 0, `lin_sonuc.png` sağ panel): ortalama λ = 0.04 (A) ve 0.25 (B). İdeal λ, B için 1'dir
((1+λ)R = 2R).

**Tang 2024** (`python -m kaba_uygulama.tang_demo`, iki Tang varyantında da medyanlı başlatma var)

| Senaryo | Yöntem | Poz RMSE (m) | Landmark RMSE (m) | Süre (s/koşu) |
| --- | --- | --- | --- | --- |
| A) Gauss gürültü | FastSLAM 1.0 | 0.291 ± 0.154 | 0.264 | 10.8 |
| | UFastSLAM | 0.224 ± 0.093 | 0.221 | 35.8 |
| | Tang: yalnız GCL | 0.292 ± 0.053 | 0.276 | 55.2 |
| | Tang 2024 (GCL + AGA) | 0.278 ± 0.199 | 0.267 | 71.5 |
| B) %10 aykırı ölçüm | FastSLAM 1.0 | 0.344 ± 0.089 | 0.323 | 11.4 |
| | UFastSLAM | 0.287 ± 0.134 | 0.261 | 50.0 |
| | Tang: yalnız GCL | **0.099 ± 0.015** | **0.083** | 74.5 |
| | Tang 2024 (GCL + AGA) | 0.149 ± 0.061 | 0.136 | 69.5 |

Yorum:
- **Taban farkı:** FastSLAM 1.0 → UFastSLAM her senaryoda hatayı ~%20–30 düşürüyor. Bu kazanç makalelerin değil,
  ölçümlü öneri dağılımının. Makaleleri doğru değerlendirmek için taban UFastSLAM olmalı.
- **Lin, yanlış R:** UFastSLAM'e göre 0.348 → 0.180 m (~%48). Ablasyon: FNE tek başına iyileştirmiyor (0.382),
  AGA tek başına iyileştiriyor (0.246), ikisi birlikte en iyi (0.180). Yani kazancın çoğu AGA'dan, FNE ancak AGA
  ile birlikte katkı veriyor.
- **FNE gürültü uyumsuzluğunu fark ediyor ama tam düzeltemiyor:** λ, B'de A'dan ~6 kat büyük, fakat ideal 1 yerine
  ~0.25. Sebep: kaba FNE, NIS'i zaten büyütülmüş (1+λ)R ile hesaplıyor; λ arttıkça NIS düşüyor ve λ geri iniyor
  (geri besleme). Lin'in tam FNE'si (zaman penceresi, daha zengin kural tabanı) bunu yumuşatıyor; bizde q = 1.
- **Tang, aykırı ölçüm:** UFastSLAM'e göre 0.287 → 0.149 m (~%48). Ablasyon: kazancın tamamı GCL'den geliyor.
  Yalnız GCL daha da iyi (0.099), yani bu kaba sürümde AGA aykırı senaryoda biraz zarar veriyor.
- **Gauss senaryoda** (model doğru) Lin ve Tang UFastSLAM'den iyi değil. Standart sapmalar farklardan büyük; anlamlı
  fark yok. Makalelerin avantajı yalnızca kendi tasarlandıkları bozuklukta (yanlış R / aykırı ölçüm) ortaya çıkıyor.
- **Maliyet:** UKF tabanlı yöntemler FastSLAM 1.0'dan ~4–7 kat yavaş. GCL'nin sabit-nokta iterasyonu ek maliyet getiriyor.
- Yalnızca 3 tekrar var; kesin sonuç için makalelerdeki gibi 30–50 tekrar gerekir. Özellikle AGA'lı varyantların
  sapması büyük (± 0.25 m'ye kadar).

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
