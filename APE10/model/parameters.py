"""
Distribution parameters configuration.
Each distribution has documented parameters with justifications.
All distributions use 10,000 samples with a fixed seed for reproducibility.
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, Any, Tuple
from scipy import stats


@dataclass
class DistributionConfig:
    """Configuration for a single distribution."""
    name: str
    display_name: str
    is_discrete: bool
    numpy_generator: str  # numpy.random method name
    params: Dict[str, Any]
    theoretical_mean: float
    theoretical_variance: float
    description: str
    application: str
    # For plotting
    x_range: Tuple[float, float] = None
    bins: int = 50


# Fixed seed for reproducibility
SEED = 42
SAMPLE_SIZE = 10_000

# Set global seeds
np.random.seed(SEED)


def get_distribution_configs() -> Dict[str, DistributionConfig]:
    """Construye la configuración de las nueve distribuciones de la práctica.

    Define sus parámetros, 10 000 muestras, momentos teóricos, aplicaciones
    y opciones de dibujo. Devuelve un diccionario de objetos DistributionConfig
    identificados por el nombre interno de cada distribución.
    """
    configs = {}

    # 1. Uniform Distribution
    # All values in [a, b] have equal probability
    # Application: Random load balancing, hash function distribution
    a, b = 0.0, 10.0
    configs['uniform'] = DistributionConfig(
        name='uniform',
        display_name='Uniforme',
        is_discrete=False,
        numpy_generator='uniform',
        params={'low': a, 'high': b, 'size': SAMPLE_SIZE},
        theoretical_mean=(a + b) / 2,
        theoretical_variance=(b - a) ** 2 / 12,
        description="Todos los valores en el intervalo [a, b] tienen la misma probabilidad. "
                    "Útil cuando no hay información previa sobre la distribución.",
        application="Balanceo de carga aleatorio: distribución uniforme de solicitudes entre "
                    "servidores disponibles; funciones hash que distribuyen claves uniformemente.",
        x_range=(a - 1, b + 1),
        bins=40
    )

    # 2. Beta Distribution
    # Models variables bounded between 0 and 1
    # Application: CPU utilization, memory usage percentages, Bayesian priors
    alpha, beta_param = 2.0, 5.0
    configs['beta'] = DistributionConfig(
        name='beta',
        display_name='Beta',
        is_discrete=False,
        numpy_generator='beta',
        params={'a': alpha, 'b': beta_param, 'size': SAMPLE_SIZE},
        theoretical_mean=alpha / (alpha + beta_param),
        theoretical_variance=(alpha * beta_param) / ((alpha + beta_param) ** 2 * (alpha + beta_param + 1)),
        description="Modela variables continuas limitadas al intervalo [0, 1]. "
                    "Flexible para diferentes formas de asimetría.",
        application="Uso de CPU/ memoria: modelar porcentajes de utilización de recursos "
                    "del sistema; priors bayesianos en machine learning; tasas de éxito.",
        x_range=(0, 1),
        bins=40
    )

    # 3. Erlang Distribution
    # Sum of k exponential variables (special case of Gamma with integer k)
    # Application: Service times in queues, pipeline processing stages
    k, rate = 3, 1.5  # shape (integer), rate parameter
    configs['erlang'] = DistributionConfig(
        name='erlang',
        display_name='Erlang',
        is_discrete=False,
        numpy_generator='gamma',  # Erlang is Gamma with integer shape
        params={'shape': k, 'scale': 1/rate, 'size': SAMPLE_SIZE},
        theoretical_mean=k / rate,
        theoretical_variance=k / (rate ** 2),
        description="Caso especial de Gamma con forma entera k. Modela suma de k "
                    "variables exponenciales independientes (etapas en serie).",
        application="Tiempos de servicio en colas: procesamiento de solicitudes que "
                    "pasan por k etapas secuenciales (ej. pipeline de CI/CD con 3 etapas).",
        x_range=(0, 10),
        bins=40
    )

    # 4. Triangular Distribution
    # Known min, max, and most likely (mode) values
    # Application: Project estimation, task duration when only 3-point estimates available
    left, mode, right = 2.0, 5.0, 12.0
    configs['triangular'] = DistributionConfig(
        name='triangular',
        display_name='Triangular',
        is_discrete=False,
        numpy_generator='triangular',
        params={'left': left, 'mode': mode, 'right': right, 'size': SAMPLE_SIZE},
        theoretical_mean=(left + mode + right) / 3,
        theoretical_variance=(left**2 + mode**2 + right**2 - left*mode - left*right - mode*right) / 18,
        description="Definida por mínimo, máximo y valor más probable (moda). "
                    "Útil cuando solo se tienen estimaciones de tres puntos.",
        application="Estimación de duración de tareas de desarrollo: optimista (2h), "
                    "más probable (5h), pesimista (12h); planificación de sprints.",
        x_range=(left - 1, right + 1),
        bins=40
    )

    # 5. Exponential Distribution
    # Time between independent events at constant rate
    # Application: Inter-arrival times, failure times, network packet intervals
    rate = 0.8
    configs['exponential'] = DistributionConfig(
        name='exponential',
        display_name='Exponencial',
        is_discrete=False,
        numpy_generator='exponential',
        params={'scale': 1/rate, 'size': SAMPLE_SIZE},
        theoretical_mean=1 / rate,
        theoretical_variance=1 / (rate ** 2),
        description="Modela tiempos entre eventos independientes a tasa constante. "
                    "Propiedad de falta de memoria (memoryless).",
        application="Llegadas de solicitudes a servidor web (Poisson process); "
                    "tiempos entre fallos de hardware; intervalos de paquetes de red.",
        x_range=(0, 15),
        bins=40
    )

    # 6. Gamma Distribution
    # Generalization of Erlang (shape can be non-integer)
    # Application: Wait times, aggregated processing times, resource consumption
    shape, scale = 2.5, 2.0
    configs['gamma'] = DistributionConfig(
        name='gamma',
        display_name='Gamma',
        is_discrete=False,
        numpy_generator='gamma',
        params={'shape': shape, 'scale': scale, 'size': SAMPLE_SIZE},
        theoretical_mean=shape * scale,
        theoretical_variance=shape * (scale ** 2),
        description="Generaliza Erlang permitiendo forma no entera. Modela tiempo "
                    "hasta el k-ésimo evento en proceso de Poisson.",
        application="Consumo agregado de recursos (CPU+RAM+disco); tiempo total "
                    "de procesamiento de jobs con variabilidad; modelado de tráfico de red.",
        x_range=(0, 20),
        bins=40
    )

    # 7. Poisson Distribution (DISCRETE)
    # Number of events in fixed interval
    # Application: Request count per minute, error count, bug arrivals
    lam = 4.0  # average rate
    configs['poisson'] = DistributionConfig(
        name='poisson',
        display_name='Poisson',
        is_discrete=True,
        numpy_generator='poisson',
        params={'lam': lam, 'size': SAMPLE_SIZE},
        theoretical_mean=lam,
        theoretical_variance=lam,
        description="Modela número de eventos en intervalo fijo de tiempo/espacio. "
                    "Eventos independientes, tasa promedio constante λ.",
        application="Cantidad de solicitudes por minuto a API; número de errores "
                    "en transmisión de datos; bugs reportados por día; accesos a base de datos.",
        x_range=(0, 15),
        bins=15
    )

    # 8. Johnson SU Distribution
    # Flexible family covering various shapes (skewness, kurtosis)
    # Application: Modeling non-normal data, financial returns, latency distributions
    # Parameters: gamma (shape1), delta (shape2), xi (location), lambda (scale)
    gamma_j, delta_j, xi_j, lambda_j = 0.5, 1.0, 0.0, 1.0
    configs['johnson'] = DistributionConfig(
        name='johnson',
        display_name='Johnson SU',
        is_discrete=False,
        numpy_generator='standard_normal',  # We'll transform manually
        params={'gamma': gamma_j, 'delta': delta_j, 'xi': xi_j, 'lambda': lambda_j, 'size': SAMPLE_SIZE},
        theoretical_mean=xi_j - lambda_j * np.sinh(gamma_j/delta_j) * np.exp(0.5/delta_j**2),
        theoretical_variance=lambda_j**2 / 2 * (np.exp(1/delta_j**2) - 1) *
            (np.exp(1/delta_j**2) * np.cosh(2*gamma_j/delta_j) + 1),
        description="Familia flexible (SU: unbounded) que captura asimetría y curtosis "
                    "variables. Transformación de normal estándar.",
        application="Latencias de red con colas pesadas; modelado de datos no normales "
                    "en monitoreo de rendimiento; distribución de tamaños de archivos.",
        x_range=(-5, 5),
        bins=40
    )

    # 9. Normal Distribution
    # Symmetric bell curve, Central Limit Theorem
    # Application: Measurement errors, response times, natural phenomena
    mu, sigma = 10.0, 2.5
    configs['normal'] = DistributionConfig(
        name='normal',
        display_name='Normal',
        is_discrete=False,
        numpy_generator='normal',
        params={'loc': mu, 'scale': sigma, 'size': SAMPLE_SIZE},
        theoretical_mean=mu,
        theoretical_variance=sigma ** 2,
        description="Distribución simétrica en campana. Teorema del Límite Central: "
                    "suma de muchas variables independientes tiende a normal.",
        application="Tiempos de respuesta de aplicaciones (promedio de muchos factores); "
                    "errores de medición en sensores; benchmarks de rendimiento; notas de exámenes.",
        x_range=(mu - 4*sigma, mu + 4*sigma),
        bins=40
    )

    return configs


# Pre-computed configs for easy access
DISTRIBUTION_CONFIGS = get_distribution_configs()
DISTRIBUTION_NAMES = list(DISTRIBUTION_CONFIGS.keys())
