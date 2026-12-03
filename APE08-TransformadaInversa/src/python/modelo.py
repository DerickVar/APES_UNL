"""Generación uniforme y transformada inversa exponencial de la guía 008."""
import numpy as np


def generar_uniformes(n, semilla):
    if n <= 0:
        raise ValueError('N debe ser positivo.')
    rng = np.random.default_rng(semilla)
    u = rng.random(n)
    # La guía usa (0, 1): si aparece exactamente cero, se vuelve a generar.
    while np.any(u == 0):
        ceros = u == 0
        u[ceros] = rng.random(np.count_nonzero(ceros))
    return u


def transformar(u, tasa):
    if not np.isfinite(tasa) or tasa <= 0:
        raise ValueError('Lambda debe ser positivo y finito.')
    u = np.asarray(u)
    if np.any((u <= 0) | (u >= 1) | ~np.isfinite(u)):
        raise ValueError('U debe pertenecer a (0, 1).')
    return -np.log1p(-u) / tasa


def estadisticas(x, tasa):
    media, varianza = float(np.mean(x)), float(np.var(x, ddof=0))
    mt, vt = 1 / tasa, 1 / tasa**2
    return [tasa, mt, media, vt, varianza,
            abs(media - mt) / mt * 100, abs(varianza - vt) / vt * 100]
