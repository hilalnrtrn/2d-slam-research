# -*- coding: utf-8 -*-
"""KABA Lin 2019 — ITUFastSLAM (IEEE TIE 66(5):3583-3594).
Makaledeki 3 katkı -> koddaki karşılığı:
  1) ITUKF önem örneklemesi : poz, gözlemlerle UKF ile düzeltilip N(ŝ_t, P_t)'den örneklenir (FastSLAM 2.0 mantığı, Denk. 47).
  2) FNE                     : artık r_t = z_t − ẑ_t'nin büyüklüğüne göre bulanık kurallarla λ ≥ 0;
                               R* = (1+λ)R, Q* = (1+λ)Q  (Denk. 11).
  3) AGA                     : W_T eşiğiyle yüksek/düşük grup, çaprazlama (η) ve ağırlığa göre uyarlamalı mutasyon
                               p_M = p_max − (p_max−p_min)(w−w_avg)/(w_max−w_avg)  (Denk. 64-68).
Basitleştirme: TUKF'nin dönüştürülmüş sigma noktaları ve QR/kare-kök yapısı yok; FNE 3 kurallı; zaman penceresi q=1."""
import numpy as np
from .ortak import (Q, R, h, H_m, wrap, gauss, ut_motion_prior, ukf_update, init_landmark,
                    normalize, n_eff, crossover_mutation, systematic_resample)


def fne(ratio):
    """ratio = NIS / boyut (1 civarı: gürültü modeli doğru). Üyelik: normal / orta / büyük -> λ = 0 / 0.5 / 1.5."""
    mu = np.array([np.clip(2.0 - ratio, 0, 1), np.clip(1 - abs(ratio - 2.5) / 1.5, 0, 1),
                   np.clip((ratio - 2.5) / 2.0, 0, 1)]) + 1e-12
    return float(mu @ [0.0, 0.5, 1.5] / mu.sum())      # ağırlık merkezi ile durulaştırma


def aga(P, w, rng, eta=0.3, pmax=0.1, pmin=0.005):
    wmax, wavg = w.max(), w.mean()
    pM = lambda i: pmax if w[i] <= wavg else pmax - (pmax - pmin) * (w[i] - wavg) / (wmax - wavg + 1e-300)
    return crossover_mutation(P, w, rng, eta, pM)


def step(P, u, zs, rng, fne_acik=True, aga_acik=True):
    """fne_acik=False ve aga_acik=False -> UFastSLAM (Kim 2008); yalnız aga_acik=False -> ablasyon 'yalnız FNE'."""
    for p in P:
        Qs, Rs = (1 + p['lam']) * Q, (1 + p['lam']) * R                  # FNE ile ayarlanmış gürültüler
        mu, Ps = ut_motion_prior(p['s'], u, Qs)
        for i, z in zs:                                                   # ITUKF düzeltmesi
            if p['seen'][i]:
                m = p['mu'][i]; Hm = H_m(mu, m)
                mu, Ps, _, _ = ukf_update(mu, Ps, z, lambda s, m=m: h(s, m), Rs + Hm @ p['Sig'][i] @ Hm.T, True)
        p['s'] = rng.multivariate_normal(mu, Ps); p['s'][2] = wrap(p['s'][2])
        nis = []
        for i, z in zs:                                                   # landmark UKF + ağırlık
            if not p['seen'][i]:
                init_landmark(p, i, z, Rs); continue
            p['mu'][i], p['Sig'][i], nu, S = ukf_update(p['mu'][i], p['Sig'][i], z, lambda m: h(p['s'], m), Rs)
            p['w'] *= gauss(nu, S); nis.append(nu @ np.linalg.solve(S, nu) / 2)
        if nis and fne_acik:
            p['lam'] = fne(np.mean(nis))
    w = normalize(P)
    if n_eff(w) >= len(P) / 1.5:
        return P
    return aga(P, w, rng) if aga_acik else systematic_resample(P, w, rng)
