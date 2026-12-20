# -*- coding: utf-8 -*-
"""Tang 2024 (IGCLUFastSLAM) demosu. Aynı veride 4 yöntem:
  FastSLAM 1.0 | UFastSLAM (FastSLAM 2.0 tipi taban) | Tang: yalnız GCL (AGA yok, ablasyon) | Tang 2024 (GCL + AGA)
Senaryolar: A) Gauss ölçüm gürültüsü
            B) Gauss-dışı: ölçümlerin %10'u aykırı (büyük sıçrama). Tang'ın korentropi kaybı bunun için tasarlandı.
Tang'ın iki varyantında da landmark ilk 3 ölçümün medyanıyla başlatılır (bkz. tang_igclufastslam.py başı).
Çalıştır (proje kökünden):  python -m kaba_uygulama.tang_demo"""
from functools import partial
import matplotlib.pyplot as plt
from . import fastslam1, ufastslam, tang_igclufastslam
from .ortak import simulate
from .demo_ortak import calistir, tablo, yorunge_ciz, kaydet

M, ADIM, TEKRAR = 20, 300, 3
YONTEMLER = {"FastSLAM 1.0": fastslam1.step, "UFastSLAM": ufastslam.step,
             "Tang: yalnız GCL": partial(tang_igclufastslam.step, aga_acik=False), "Tang 2024": tang_igclufastslam.step}
SENARYOLAR = {"A) Gauss gürültü": False, "B) %10 aykırı ölçüm": True}


def kos(is_):
    sen, ad, seed = is_
    return is_, simulate(YONTEMLER[ad], seed, M=M, steps=ADIM, outliers=SENARYOLAR[sen], iz=(seed == 0))


if __name__ == "__main__":
    sonuc = calistir(kos, [(s, a, k) for s in SENARYOLAR for a in YONTEMLER for k in range(TEKRAR)])
    tablo(f"Tang 2024 demosu ({M} parçacık, {ADIM} adım, {TEKRAR} tekrar)", sonuc, SENARYOLAR, YONTEMLER, TEKRAR)
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
    for ax, s in zip(axs, SENARYOLAR):
        yorunge_ciz(ax, sonuc, s, ["FastSLAM 1.0", "UFastSLAM", "Tang 2024"])
    fig.suptitle("Tang 2024 (IGCLUFastSLAM) vs FastSLAM 1.0 ve UFastSLAM — tekrar 0")
    kaydet(fig, "tang_sonuc.png")
