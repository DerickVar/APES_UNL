"""Módulo de generación de muestras de las distribuciones."""

import numpy as np
from scipy import stats
from typing import Dict, Tuple, Optional
from .parameters import DISTRIBUTION_CONFIGS, SEED


class DistributionSampler:
    """Gestiona la generación y el almacenamiento de muestras de las distribuciones."""

    def __init__(self, seed: int = SEED):
        """Inicializa los componentes y los datos de la instancia."""
        self.seed = seed
        self._rng = np.random.default_rng(seed)
        self._samples_cache: Dict[str, np.ndarray] = {}

    def generate_samples(self, dist_name: str, force_regenerate: bool = False) -> np.ndarray:
        """Genera muestras o reutiliza las almacenadas."""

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
        """Genera muestras Johnson SU transformando normales estándar."""
        gamma = params['gamma']
        delta = params['delta']
        xi = params['xi']
        lambda_ = params['lambda']

        z = self._rng.standard_normal(size)
        x = xi + lambda_ * np.sinh((z - gamma) / delta)
        return x

    def generate_all_samples(self) -> Dict[str, np.ndarray]:
        """Obtiene muestras de las nueve distribuciones."""
        return {name: self.generate_samples(name) for name in DISTRIBUTION_CONFIGS.keys()}

    def clear_cache(self):
        """Borra las muestras almacenadas sin reiniciar el generador."""
        self._samples_cache.clear()



def get_samples(dist_name: str, seed: int = SEED) -> np.ndarray:
    """Obtiene las muestras de una distribución."""
    sampler = DistributionSampler(seed)
    return sampler.generate_samples(dist_name)
