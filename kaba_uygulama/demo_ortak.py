# -*- coding: utf-8 -*-
"""lin_demo ve tang_demo'nun ortak kısmı: koşuları paralel çalıştır, tabloyu yaz, yörünge şeklini çiz."""
import os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RENK = {"FastSLAM 1.0": "tab:red", "UFastSLAM": "tab:orange", "Lin 2019": "tab:blue", "Tang 2024": "tab:green"}


def calistir(kos, isler):
    """İşleri uzundan kısaya sırala (paralel paketleme daha iyi olur) ve süreç havuzunda çalıştır."""
    with ProcessPoolExecutor() as ex:
        return dict(ex.map(kos, isler[::-1]))


def tablo(baslik, sonuc, senaryolar, yontemler, tekrar):
    print(f"\n{baslik}")
    print(f"{'Senaryo':38s} {'Yöntem':24s} {'Poz RMSE (m)':>15s} {'LM RMSE (m)':>12s} {'s/koşu':>7s}")
    for s in senaryolar:
        for a in yontemler:
            r = np.array([sonuc[(s, a, k)][:3] for k in range(tekrar)])
            print(f"{s:38s} {a:24s} {r[:,0].mean():7.3f} ± {r[:,0].std():.3f} {r[:,1].mean():12.3f} {r[:,2].mean():7.1f}")


def yorunge_ciz(ax, sonuc, s, ciz):
    g, _, lm, _ = sonuc[(s, ciz[0], 0)][3]
    ax.plot(g[:, 0], g[:, 1], "k-", lw=2, label="Gerçek yörünge")
    for a in ciz:
        ax.plot(*sonuc[(s, a, 0)][3][1].T, "--", color=RENK[a], label=a)
    ax.plot(lm[:, 0], lm[:, 1], "k*", ms=9, label="Landmark")
    ax.set_title(s, fontsize=10); ax.axis("equal"); ax.grid(alpha=.3); ax.legend(fontsize=8)


def kaydet(fig, ad):
    yol = os.path.join(os.path.dirname(__file__), "sekiller", ad)
    fig.tight_layout(); fig.savefig(yol, dpi=120); print(f"\nŞekil: {yol}")
