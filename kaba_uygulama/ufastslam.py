# -*- coding: utf-8 -*-
"""Karşılaştırma tabanı 2: UFastSLAM (Kim vd. 2008) = UKF'li FastSLAM 2.0.
Poz, ölçümlerle UKF'de düzeltilmiş dağılımdan örneklenir; landmark'lar UKF ile güncellenir; normal yeniden örnekleme.
Lin ve Tang bu yapının ÜZERİNE kurulu. Ayrı kod yazmamak için Lin'in adımı FNE ve AGA kapalı çağrılır
(λ = 0 kalır -> R ve Q değişmez). Böylece 'UFastSLAM -> Lin/Tang' farkı yalnızca makalelerin katkısını gösterir."""
from . import lin_itufastslam


def step(P, u, zs, rng):
    return lin_itufastslam.step(P, u, zs, rng, fne_acik=False, aga_acik=False)
