# -*- coding: utf-8 -*-
"""KABA Tang 2024 — IGCLUFastSLAM (IJCAS 22(3):976-988).
Makaledeki katkılar -> koddaki karşılığı:
  1) GCL-UKF önem örneklemesi : UKF ölçüm güncellemesinde kare hata yerine genelleştirilmiş korentropi kaybı (GCL).
     Çekirdek G_{α,β}(e) = exp(−|e/β|^α); α şekil, β ölçek (γ = 1/β^α). Sabit-nokta iterasyonu:
     her adımda normalize artık e = B_R⁻¹(z − h(x̂)) hesaplanır, R̃ = B_R diag(1/G(e)) B_Rᵀ ile ölçüm gürültüsü
     büyütülür -> aykırı ölçümün etkisi otomatik azalır. α = 2 ve β -> ∞ olunca standart UKF'ye döner.
  2) AGA : Lin'deki iskelet, ama mutasyon olasılığı N_eff'e göre:
           p_M = p_M1                                    , N_eff < 2N/3
           p_M = p_M1 − (p_M1 − p_M2)(N_eff − 2N/3)/(N/3), N_eff ≥ 2N/3
Basitleştirme: durum kısmının (B_P) ağırlıkları 1 alındı, yalnız ölçüm kısmı korentropiyle ağırlıklandırıldı.

DÜZELTME (makalede yok, bizim eklememiz): İlk sürümde yeni landmark İLK ölçümle başlatılıyordu; o ölçüm aykırıysa
landmark yanlış yerde doğuyor ve korentropi bunu sonradan düzeltemiyordu (landmark RMSE yüksekti). Artık her parçacık
ilk N_BASLAT=3 ölçümü tamponda biriktirir; landmark bu 3 noktanın (bileşen bazında) MEDYANI ile başlatılır ve
kovaryansı BASLAT_KOV=2 kat büyük tutulur. Tek bir aykırı ölçüm medyanı bozamaz."""
import numpy as np
from .ortak import (Q, R, h, H_m, h_inv, wrap, gauss, ut_motion_prior, ut_measurement,
                    normalize, n_eff, crossover_mutation, systematic_resample)

ALPHA, BETA, ITER, TOL = 2.0, 3.0, 5, 1e-4
N_BASLAT, BASLAT_KOV = 3, 2.0


def saglam_baslat(p, i, z):
    """Landmark'ı ilk N_BASLAT ölçümün medyanıyla başlat (aykırı ölçüme karşı koruma)."""
    buf = p.setdefault('buf', {}).setdefault(i, [])
    buf.append(h_inv(p['s'], z))
    if len(buf) < N_BASLAT:
        return
    p['mu'][i] = np.median(np.array(buf), axis=0)
    Hi = np.linalg.inv(H_m(p['s'], p['mu'][i]))
    p['Sig'][i] = BASLAT_KOV * Hi @ R @ Hi.T
    p['seen'][i] = True; del p['buf'][i]


def gcl_ukf_update(mu, P, z, f, Rn, angle_state=False):
    zh, Pzz, Pxz = ut_measurement(mu, P, f, angle_state)
    Br = np.linalg.cholesky(Rn); x = mu.copy()
    for _ in range(ITER):                                                # sabit-nokta iterasyonu
        e = z - f(x); e[1] = wrap(e[1]); e = np.linalg.solve(Br, e)
        G = np.exp(-np.abs(e / BETA) ** ALPHA) + 1e-6                     # genelleştirilmiş korentropi çekirdeği
        Rt = Br @ np.diag(1 / G) @ Br.T                                  # R̃: aykırı ölçüm -> büyük gürültü
        S = Pzz + Rt; K = Pxz @ np.linalg.inv(S)
        nu = z - zh; nu[1] = wrap(nu[1])
        x_new = mu + K @ nu
        if angle_state:
            x_new[2] = wrap(x_new[2])
        done = np.linalg.norm(x_new - x) < TOL; x = x_new
        if done:
            break
    P2 = P - K @ S @ K.T
    return x, (P2 + P2.T) / 2, nu, S


def aga(P, w, rng, eta=0.3, pM1=0.1, pM2=0.005):
    M = len(P); ne = n_eff(w)
    pM = pM1 if ne < 2 * M / 3 else pM1 - (pM1 - pM2) * (ne - 2 * M / 3) / (M / 3)
    return crossover_mutation(P, w, rng, eta, lambda i: pM)


def step(P, u, zs, rng, aga_acik=True):
    """aga_acik=False -> ablasyon 'yalnız GCL' (AGA yerine sistematik yeniden örnekleme)."""
    for p in P:
        mu, Ps = ut_motion_prior(p['s'], u, Q)
        for i, z in zs:                                                   # GCL-UKF ile önem örneklemesi
            if p['seen'][i]:
                m = p['mu'][i]; Hm = H_m(mu, m)
                mu, Ps, _, _ = gcl_ukf_update(mu, Ps, z, lambda s, m=m: h(s, m), R + Hm @ p['Sig'][i] @ Hm.T, True)
        p['s'] = rng.multivariate_normal(mu, Ps); p['s'][2] = wrap(p['s'][2])
        for i, z in zs:
            if not p['seen'][i]:
                saglam_baslat(p, i, z); continue
            p['mu'][i], p['Sig'][i], nu, S = gcl_ukf_update(p['mu'][i], p['Sig'][i], z, lambda m: h(p['s'], m), R)
            p['w'] *= gauss(nu, S)                                        # S, büyütülmüş R̃ içerir -> aykırı ölçüm ağırlığı öldürmez
    w = normalize(P)
    if n_eff(w) >= len(P) / 1.5:
        return P
    return aga(P, w, rng) if aga_acik else systematic_resample(P, w, rng)
