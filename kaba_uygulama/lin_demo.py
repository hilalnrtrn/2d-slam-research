# -*- coding: utf-8 -*-
"""Lin 2019 (ITUFastSLAM) demosu. Aynı veride 5 yöntem:
  FastSLAM 1.0 | UFastSLAM (FastSLAM 2.0 tipi taban) | Lin: yalnız FNE | Lin: yalnız AGA (ablasyon) | Lin 2019 (FNE + AGA)
Senaryolar: A) Gauss ölçüm gürültüsü (model doğru)
            B) Yanlış gürültü modeli: filtre R varsayar, gerçek gürültü 2R (varsayılan R gerçeğin yarısı).
Okuma: 1.0 -> UFastSLAM farkı = ölçümlü öneri dağılımı; UFastSLAM -> Lin farkı = makalenin katkısı (FNE, AGA).
Çalıştır (proje kökünden):  python -m kaba_uygulama.lin_demo"""
from functools import partial
import numpy as np
import matplotlib.pyplot as plt
from . import fastslam1, ufastslam, lin_itufastslam
from .ortak import simulate
from .demo_ortak import calistir, tablo, yorunge_ciz, kaydet

M, ADIM, TEKRAR = 20, 300, 3
YONTEMLER = {"FastSLAM 1.0": fastslam1.step, "UFastSLAM": ufastslam.step,
             "Lin: yalnız FNE": partial(lin_itufastslam.step, aga_acik=False),
             "Lin: yalnız AGA": partial(lin_itufastslam.step, fne_acik=False), "Lin 2019": lin_itufastslam.step}
SENARYOLAR = {"A) Gauss gürültü": 1.0, "B) Yanlış R (R_filtre = R_gerçek/2)": 2.0}


def kos(is_):
    sen, ad, seed = is_
    return is_, simulate(YONTEMLER[ad], seed, M=M, steps=ADIM, r_olcek=SENARYOLAR[sen], iz=(seed == 0))


if __name__ == "__main__":
    sonuc = calistir(kos, [(s, a, k) for s in SENARYOLAR for a in YONTEMLER for k in range(TEKRAR)])
    tablo(f"Lin 2019 demosu ({M} parçacık, {ADIM} adım, {TEKRAR} tekrar)", sonuc, SENARYOLAR, YONTEMLER, TEKRAR)
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.2))
    for ax, s in zip(axs, SENARYOLAR):
        yorunge_ciz(ax, sonuc, s, ["FastSLAM 1.0", "UFastSLAM", "Lin 2019"])
    for s, c in zip(SENARYOLAR, ["tab:gray", "tab:blue"]):
        lam = sonuc[(s, "Lin 2019", 0)][3][3]
        axs[2].plot(lam, color=c, alpha=.25, lw=.8)
        axs[2].plot(np.convolve(lam, np.ones(20) / 20, "valid"), color=c, lw=2, label=f"{s[:2]} ort. λ = {lam.mean():.2f}")
    axs[2].axhline(1.0, color="k", ls=":", label="B için ideal λ = 1  ((1+λ)R = 2R)")
    axs[2].set_title("FNE çıktısı: parçacık ort. λ(t), 20 adımlık hareketli ort.", fontsize=10)
    axs[2].set_xlabel("adım"); axs[2].set_ylabel("λ"); axs[2].grid(alpha=.3); axs[2].legend(fontsize=8)
    fig.suptitle("Lin 2019 (ITUFastSLAM) vs FastSLAM 1.0 ve UFastSLAM — tekrar 0")
    kaydet(fig, "lin_sonuc.png")
