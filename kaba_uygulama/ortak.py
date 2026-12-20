# -*- coding: utf-8 -*-
"""Ortak parçalar: modeller, UT (unscented dönüşüm), parçacık işlemleri, simülasyon.
Gösterim Lin 2019 / Tang 2024 ile aynı: s = robot pozu, θ_l = landmark, M = parçacık sayısı,
Q = SÜREÇ (kontrol) gürültüsü, R = ÖLÇÜM gürültüsü (PythonRobotics'te bu ikisi ters adlandırılır)."""
import time
import numpy as np

DT, MAX_RANGE = 0.1, 15.0
Q = np.diag([0.3, np.deg2rad(5.0)]) ** 2      # süreç gürültüsü (v, ω)
R = np.diag([0.3, np.deg2rad(3.0)]) ** 2      # ölçüm gürültüsü (menzil, açı)


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def motion(s, u):                              # s=[x,y,yaw], u=[v,ω]
    return np.array([s[0] + u[0] * DT * np.cos(s[2]), s[1] + u[0] * DT * np.sin(s[2]), wrap(s[2] + u[1] * DT)])


def h(s, m):                                   # ölçüm modeli: z = [menzil, açı]
    d = m - s[:2]
    return np.array([np.hypot(*d), wrap(np.arctan2(d[1], d[0]) - s[2])])


def H_m(s, m):                                 # ∂h/∂θ (landmark'a göre Jacobian)
    d = m - s[:2]; q = d @ d; r = np.sqrt(q)
    return np.array([[d[0] / r, d[1] / r], [-d[1] / q, d[0] / q]])


def h_inv(s, z):
    return s[:2] + z[0] * np.array([np.cos(s[2] + z[1]), np.sin(s[2] + z[1])])


def gauss(nu, S):
    return np.exp(-0.5 * nu @ np.linalg.solve(S, nu)) / (2 * np.pi * np.sqrt(np.linalg.det(S)))


# ---------- Unscented dönüşüm ----------
def sigma_points(mu, P):
    """Standart UT (Julier): λ = α²(n+κ) − n, α=1, κ=3−n. (Lin'in TUKF'si bu noktaları ayrıca dönüştürür.)"""
    n = len(mu); lam = 3 - n
    L = np.linalg.cholesky((n + lam) * (P + 1e-9 * np.eye(n)))
    X = np.vstack([mu, mu + L.T, mu - L.T])
    w = np.full(2 * n + 1, 1 / (2 * (n + lam))); w[0] = lam / (n + lam)
    return X, w


def ut_measurement(mu, P, f, angle_state=False):
    """Sigma noktalarını ölçüm uzayına taşı: tahmini ölçüm ẑ, P_zz (R hariç), P_xz."""
    X, w = sigma_points(mu, P)
    Z = np.array([f(x) for x in X])
    d0 = Z - Z[0]; d0[:, 1] = wrap(d0[:, 1])
    zh = Z[0] + w @ d0; zh[1] = wrap(zh[1])
    dz = Z - zh; dz[:, 1] = wrap(dz[:, 1])
    dX = X - mu
    if angle_state:
        dX[:, 2] = wrap(dX[:, 2])
    return zh, (w * dz.T) @ dz, (w * dX.T) @ dz


def ukf_update(mu, P, z, f, Rn, angle_state=False):
    zh, Pzz, Pxz = ut_measurement(mu, P, f, angle_state)
    S = Pzz + Rn; K = Pxz @ np.linalg.inv(S)
    nu = z - zh; nu[1] = wrap(nu[1])
    mu2 = mu + K @ nu
    if angle_state:
        mu2[2] = wrap(mu2[2])
    P2 = P - K @ S @ K.T
    return mu2, (P2 + P2.T) / 2, nu, S


def ut_motion_prior(s, u, Qs):
    """Kontrol gürültüsünü UT ile poza yay: p(s_t | s_{t-1}, u_t) ≈ N(mu, P)."""
    U, w = sigma_points(u, Qs)
    X = np.array([motion(s, uu) for uu in U])
    d = X - X[0]; d[:, 2] = wrap(d[:, 2])
    mu = X[0] + w @ d; mu[2] = wrap(mu[2])
    dd = X - mu; dd[:, 2] = wrap(dd[:, 2])
    return mu, (w * dd.T) @ dd + np.diag([1e-4, 1e-4, 1e-6])


# ---------- Parçacıklar ----------
def new_particles(M, nl):
    return [dict(s=np.zeros(3), mu=np.zeros((nl, 2)), Sig=np.zeros((nl, 2, 2)),
                 seen=np.zeros(nl, bool), w=1.0 / M, lam=0.0) for _ in range(M)]


def copy_p(p):
    """DERİN kopya. PythonRobotics'teki hata: kopyalanan parçacıklar aynı landmark dizisini paylaşıyordu."""
    q = dict(s=p['s'].copy(), mu=p['mu'].copy(), Sig=p['Sig'].copy(), seen=p['seen'].copy(), w=p['w'], lam=p['lam'])
    if 'buf' in p:                             # Tang: başlatılmayı bekleyen landmark ölçümleri
        q['buf'] = {k: list(v) for k, v in p['buf'].items()}
    return q


def normalize(P):
    w = np.array([p['w'] for p in P]) + 1e-300; w /= w.sum()
    for p, wi in zip(P, w):
        p['w'] = wi
    return w


def n_eff(w):
    return 1.0 / np.sum(w ** 2)


def systematic_resample(P, w, rng):
    M = len(P); idx = np.minimum(np.searchsorted(np.cumsum(w), (rng.random() + np.arange(M)) / M), M - 1)
    out = [copy_p(P[i]) for i in idx]
    for p in out:
        p['w'] = 1.0 / M
    return out


def init_landmark(p, i, z, Rn):
    p['mu'][i] = h_inv(p['s'], z)
    Hi = np.linalg.inv(H_m(p['s'], p['mu'][i]))
    p['Sig'][i] = Hi @ Rn @ Hi.T
    p['seen'][i] = True


def crossover_mutation(P, w, rng, eta, pM_of):
    """Lin ve Tang'ın ortak AGA iskeleti: ağırlığa göre yüksek/düşük grup; düşükler yüksekle çaprazlanır,
    sonra mutasyona uğrar. pM_of(i) her makalenin kendi uyarlamalı mutasyon kuralıdır."""
    M = len(P); WT = 1.0 / M
    high = [i for i in range(M) if w[i] >= WT]; low = [i for i in range(M) if w[i] < WT]
    out = [copy_p(P[i]) for i in high]
    for i in low:
        j = high[rng.integers(len(high))]
        c = copy_p(P[j])                                            # harita iyi ebeveynden
        c['s'] = eta * P[i]['s'] + (1 - eta) * P[j]['s']             # çaprazlama
        if rng.random() <= pM_of(i):                                # mutasyon: s_M = 2 s_H − s_C (Lin Denk. 67)
            c['s'] = 2 * P[j]['s'] - c['s']
        c['s'][2] = wrap(c['s'][2]); out.append(c)
    for p in out:
        p['w'] = 1.0 / M
    return out


# ---------- Simülasyon ----------
def simulate(step_fn, seed, M=20, steps=400, outliers=False, r_olcek=1.0, iz=False):
    """outliers=False: Gauss ölçüm gürültüsü. outliers=True: %10 olasılıkla büyük sıçrama (Gauss-dışı, Tang'ın senaryosu).
    r_olcek: GERÇEK ölçüm gürültüsü = r_olcek·R; filtre yine R varsayar (r_olcek=2 -> varsayılan R gerçeğin yarısı).
    iz=True: ayrıca (gerçek yörünge, tahmini yörünge, landmark'lar, ortalama λ(t)) döner (çizim için)."""
    rng = np.random.default_rng(seed); nz = np.random.default_rng(1000 + seed)
    lm = np.random.default_rng(100).uniform([-10, -2], [10, 22], (15, 2))
    truth = np.zeros(3); P = new_particles(M, len(lm)); u_true = np.array([1.0, 0.1]); err = []
    yol_g, yol_t, lam = [], [], []
    t0 = time.perf_counter()
    for _ in range(steps):
        truth = motion(truth, u_true)
        u_odo = u_true + nz.multivariate_normal([0, 0], Q)
        zs = []
        for i, m in enumerate(lm):
            z = h(truth, m)
            if z[0] < MAX_RANGE:
                z = z + nz.multivariate_normal([0, 0], r_olcek * R)
                if outliers and nz.random() < 0.10:
                    z = z + nz.normal(0, [3.0, np.deg2rad(20.0)])
                z[1] = wrap(z[1]); zs.append((i, z))
        P = step_fn(P, u_odo, zs, rng)
        w = np.array([p['w'] for p in P]); w /= w.sum()
        est = w @ np.array([p['s'][:2] for p in P])
        err.append(np.sum((est - truth[:2]) ** 2)); yol_g.append(truth[:2].copy()); yol_t.append(est)
        lam.append(np.mean([p['lam'] for p in P]))
    best = P[int(np.argmax([p['w'] for p in P]))]
    lm_rmse = np.sqrt(np.mean(np.sum((best['mu'][best['seen']] - lm[best['seen']]) ** 2, axis=1)))
    sonuc = (np.sqrt(np.mean(err)), lm_rmse, time.perf_counter() - t0)
    return sonuc + ((np.array(yol_g), np.array(yol_t), lm, np.array(lam)),) if iz else sonuc
