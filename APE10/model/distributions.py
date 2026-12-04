"""
Módulo de generación de muestras de las distribuciones.
Genera las muestras de las nueve distribuciones mediante NumPy y la transformación de Johnson SU.
"""

import numpy as np
from scipy import stats
from typing import Dict, Tuple, Optional
from .parameters import DISTRIBUTION_CONFIGS, SEED


class DistributionSampler:
    """
    Gestiona la generación y el almacenamiento de muestras de las distribuciones.
    Utiliza la semilla recibida para poder reproducir la secuencia.
    """

    def __init__(self, seed: int = SEED):
        """Prepara el generador de NumPy con la semilla recibida.

        Conserva la semilla e inicia una caché vacía para reutilizar las muestras
        generadas durante la sesión.
        """
        self.seed = seed
        self._rng = np.random.default_rng(seed)
        self._samples_cache: Dict[str, np.ndarray] = {}

    def generate_samples(self, dist_name: str, force_regenerate: bool = False) -> np.ndarray:
        """Genera las muestras de la distribución indicada por dist_name.

        Lee sus parámetros de la configuración y devuelve un arreglo de NumPy.
        Reutiliza la caché salvo que force_regenerate sea True; al regenerar,
        continúa el estado actual del generador en lugar de reiniciar la semilla.
        """
        if dist_name in self._samples_cache and not force_regenerate:
            return self._samples_cache[dist_name]

        config = DISTRIBUTION_CONFIGS[dist_name]
        params = config.params.copy()
        size = params.pop('size')

        if dist_name == 'johnson':
            # Johnson SU: transforma una variable normal estándar.
            samples = self._generate_johnson_su(params, size)
        else:
            # Utiliza el generador de NumPy indicado en la configuración.
            generator = getattr(self._rng, config.numpy_generator)
            samples = generator(**params, size=size)

        self._samples_cache[dist_name] = samples
        return samples

    def _generate_johnson_su(self, params: Dict, size: int) -> np.ndarray:
        """Genera size muestras Johnson SU a partir de normales estándar.

        Recibe gamma, delta, xi y lambda en params y aplica
        X = xi + lambda * sinh((Z - gamma) / delta). Devuelve el arreglo
        transformado utilizando el generador de esta instancia.
        """
        gamma = params['gamma']
        delta = params['delta']
        xi = params['xi']
        lambda_ = params['lambda']

        z = self._rng.standard_normal(size)
        x = xi + lambda_ * np.sinh((z - gamma) / delta)
        return x

    def generate_all_samples(self) -> Dict[str, np.ndarray]:
        """Obtiene las muestras de las nueve distribuciones en el orden configurado.

        Devuelve un diccionario que relaciona cada nombre con su arreglo;
        generate_samples gestiona la generación y la reutilización de la caché.
        """
        return {name: self.generate_samples(name) for name in DISTRIBUTION_CONFIGS.keys()}

    def clear_cache(self):
        """Elimina las muestras almacenadas para permitir generarlas de nuevo.

        Mantiene la semilla registrada y el estado actual del generador; no
        reinicia la secuencia pseudoaleatoria.
        """
        self._samples_cache.clear()


# Función auxiliar para ejecutar esta operación mediante una llamada directa.
def get_samples(dist_name: str, seed: int = SEED) -> np.ndarray:
    """Obtiene las muestras de una distribución mediante una instancia nueva.

    Recibe el nombre y la semilla, crea un DistributionSampler y devuelve
    el arreglo generado sin conservar esa instancia para llamadas posteriores.
    """
    sampler = DistributionSampler(seed)
    return sampler.generate_samples(dist_name)
