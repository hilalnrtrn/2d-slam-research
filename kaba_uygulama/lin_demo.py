# -*- coding: utf-8 -*-
"""Lin 2019 (ITUFastSLAM) demosu: FastSLAM 1.0 ile aynı veride karşılaştırma.
Senaryolar: A) Gauss ölçüm gürültüsü (model doğru)
            B) Yanlış gürültü modeli: filtre R varsayar, gerçek gürültü 2R (varsayılan R gerçeğin yarısı).
               Lin'in bulanık gürültü tahmincisi (FNE) tam bu durumu düzeltmek için tasarlandı.
Çalıştır (proje kökünden):  python -m kaba_uygulama.lin_demo"""
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import fastslam1, lin_itufastslam
from .ortak import simulate

M, ADIM, TEKRAR = 20, 300, 3
YONTEMLER = {"FastSLAM 1.0": fastslam1.step, "Lin 2019 (kaba)": lin_itufastslam.step}
SENARYOLAR = {"A) Gauss gürültü": 1.0, "B) Yanlış R (R_filtre = R_gerçek/2)": 2.0}


def kos(is_):
    sen, ad, seed = is_
    return is_, simulate(YONTEMLER[ad], seed, M=M, steps=ADIM, r_olcek=SENARYOLAR[sen], iz=(seed == 0))


if __name__ == "__main__":
    isler = [(s, a, k) for s in SENARYOLAR for a in YONTEMLER for k in range(TEKRAR)]
    with ProcessPoolExecutor() as ex:
        sonuc = dict(ex.map(kos, isler))
    print(f"\nLin 2019 demosu ({M} parçacık, {ADIM} adım, {TEKRAR} tekrar)")
    print(f"{'Senaryo':38s} {'Yöntem':18s} {'Poz RMSE (m)':>15s} {'LM RMSE (m)':>12s} {'s/koşu':>7s}")
    for s in SENARYOLAR:
        for a in YONTEMLER:
            r = np.array([sonuc[(s, a, k)][:3] for k in range(TEKRAR)])
            print(f"{s:38s} {a:18s} {r[:,0].mean():7.3f} ± {r[:,0].std():.3f} {r[:,1].mean():12.3f} {r[:,2].mean():7.1f}")
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
    for ax, s in zip(axs, SENARYOLAR):
        g, _, lm = sonuc[(s, "FastSLAM 1.0", 0)][3]
        ax.plot(g[:, 0], g[:, 1], "k-", lw=2, label="Gerçek yörünge")
        for a, c in zip(YONTEMLER, ["tab:red", "tab:blue"]):
            ax.plot(*sonuc[(s, a, 0)][3][1].T, "--", color=c, label=a)
        ax.plot(lm[:, 0], lm[:, 1], "k*", ms=9, label="Landmark")
        ax.set_title(s); ax.axis("equal"); ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.suptitle("Lin 2019 (ITUFastSLAM) vs FastSLAM 1.0 — tekrar 0")
    yol = os.path.join(os.path.dirname(__file__), "sekiller", "lin_sonuc.png")
    fig.tight_layout(); fig.savefig(yol, dpi=120); print(f"\nŞekil: {yol}")
