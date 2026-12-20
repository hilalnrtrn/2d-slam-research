# -*- coding: utf-8 -*-
"""Karşılaştırma tabanı: FastSLAM 1.0 (Montemerlo 2002). Öneri = sadece hareket modeli, landmark = EKF."""
import numpy as np
from .ortak import Q, R, motion, h, H_m, wrap, gauss, init_landmark, normalize, n_eff, systematic_resample


def step(P, u, zs, rng):
    for p in P:
        p['s'] = motion(p['s'], u + rng.multivariate_normal([0, 0], Q))
        for i, z in zs:
            if not p['seen'][i]:
                init_landmark(p, i, z, R); continue
            m, Sg = p['mu'][i], p['Sig'][i]; H = H_m(p['s'], m); S = H @ Sg @ H.T + R
            nu = z - h(p['s'], m); nu[1] = wrap(nu[1]); K = Sg @ H.T @ np.linalg.inv(S)
            p['mu'][i] = m + K @ nu; p['Sig'][i] = (np.eye(2) - K @ H) @ Sg
            p['w'] *= gauss(nu, S)
    w = normalize(P)
    return systematic_resample(P, w, rng) if n_eff(w) < len(P) / 1.5 else P
