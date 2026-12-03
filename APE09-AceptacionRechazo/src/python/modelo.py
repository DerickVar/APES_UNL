"""Aceptación-rechazo para f(x)=2x y, como complemento, f(x)=3x²."""
import numpy as np


def simular(n, potencia, semilla):
    if n <= 0 or potencia not in (1, 2):
        raise ValueError('N positivo; potencia 1 o 2.')
    rng = np.random.default_rng(semilla)
    pares = rng.random((n, 2))
    x, u = pares[:, 0], pares[:, 1]
    m = potencia + 1
    f = m * x**potencia
    g = np.ones(n)
    r = f / (m * g)
    aceptado = u <= r
    return x, u, r, aceptado
