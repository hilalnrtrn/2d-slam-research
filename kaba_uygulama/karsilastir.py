# -*- coding: utf-8 -*-
"""Üç yöntemi aynı veride karşılaştırır.  Çalıştır (proje kökünden):  python -m kaba_uygulama.karsilastir"""
import numpy as np
from . import fastslam1, lin_itufastslam, tang_igclufastslam
from .ortak import simulate

YONTEMLER = [("FastSLAM 1.0", fastslam1.step), ("Lin 2019 (ITUFastSLAM, kaba)", lin_itufastslam.step),
             ("Tang 2024 (IGCLUFastSLAM, kaba)", tang_igclufastslam.step)]

if __name__ == "__main__":
    SEEDS = range(3)
    for baslik, outl in [("A) Gauss ölçüm gürültüsü", False), ("B) Gauss-dışı: %10 aykırı ölçüm", True)]:
        print(f"\n{baslik}  (20 parçacık, 400 adım, 15 landmark, {len(SEEDS)} tekrar)")
        for ad, fn in YONTEMLER:
            r = np.array([simulate(fn, s, outliers=outl) for s in SEEDS])
            print(f"  {ad:32s} poz RMSE {r[:,0].mean():6.3f} ± {r[:,0].std():.3f} m | "
                  f"landmark RMSE {r[:,1].mean():6.3f} m | {r[:,2].mean():5.1f} s/koşu")
