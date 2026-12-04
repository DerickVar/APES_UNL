"""
Configuración de los parámetros de las distribuciones.
Cada distribución incluye parámetros documentados y su aplicación.
Todas las distribuciones utilizan 10 000 muestras y una semilla fija para reproducir la corrida.
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, Any, Tuple
from scipy import stats


@dataclass
class DistributionConfig:
    """Agrupa los parámetros, momentos teóricos y opciones de una distribución."""
    name: str
    display_name: str
    is_discrete: bool
    numpy_generator: str  # Nombre del método de generación de numpy.random.
    params: Dict[str, Any]
    theoretical_mean: float
    theoretical_variance: float
    description: str
    application: str
    # Opciones utilizadas para dibujar las gráficas.
    x_range: Tuple[float, float] = None
    bins: int = 50


# Semilla predeterminada para reproducir el experimento.
SEED = 42
SAMPLE_SIZE = 10_000

# Configura el generador global heredado de NumPy; el muestreador usa su propio Generator.
np.random.seed(SEED)


def get_distribution_configs() -> Dict[str, DistributionConfig]:
    """Construye la configuración de las nueve distribuciones de la práctica.

    Define sus parámetros, 10 000 muestras, momentos teóricos, aplicaciones
    y opciones de dibujo. Devuelve un diccionario de objetos DistributionConfig
    identificados por el nombre interno de cada distribución.
    """
    configs = {}

    # 1. Distribución uniforme.
    # La densidad es constante en [a, b]; intervalos de igual longitud tienen igual probabilidad.
    # Aplicación: balanceo de carga aleatorio y distribución uniforme de claves mediante funciones de dispersión.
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

    # 2. Distribución beta.
    # Modela variables acotadas entre 0 y 1.
    # Aplicación: proporciones de uso de CPU o memoria y distribuciones previas bayesianas.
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

    # 3. Distribución Erlang.
    # Suma de k variables exponenciales independientes; es el caso de Gamma con forma entera k.
    # Aplicación: tiempos de servicio en colas y procesamiento por etapas.
    k, rate = 3, 1.5  # Forma entera k y tasa de las etapas exponenciales.
    configs['erlang'] = DistributionConfig(
        name='erlang',
        display_name='Erlang',
        is_discrete=False,
        numpy_generator='gamma',  # Erlang corresponde a Gamma con forma entera.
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

    # 4. Distribución triangular.
    # Se conocen el mínimo, el máximo y el valor más probable (moda).
    # Aplicación: duración de tareas con estimaciones mínima, más probable y máxima.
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

    # 5. Distribución exponencial.
    # Tiempo entre eventos independientes con una tasa constante.
    # Aplicación: tiempos entre llegadas, entre fallos y entre paquetes de red.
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

    # 6. Distribución gamma.
    # Generaliza Erlang: el parámetro de forma también puede ser no entero.
    # Aplicación: tiempos de espera o procesamiento y consumo de recursos.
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

    # 7. Distribución de Poisson (discreta).
    # Número de eventos que ocurren en un intervalo fijo.
    # Aplicación: solicitudes por minuto, errores de transmisión o reportes de fallos.
    lam = 4.0  # Cantidad media esperada de eventos por intervalo.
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

    # 8. Distribución Johnson SU.
    # Familia flexible que representa diferentes formas de asimetría y curtosis.
    # Aplicación: datos no normales y mediciones centradas de rendimiento con asimetría.
    # Parámetros: gamma y delta controlan la forma; xi, la ubicación; lambda, la escala.
    gamma_j, delta_j, xi_j, lambda_j = 0.5, 1.0, 0.0, 1.0
    configs['johnson'] = DistributionConfig(
        name='johnson',
        display_name='Johnson SU',
        is_discrete=False,
        numpy_generator='standard_normal',  # La muestra se obtiene transformando una normal estándar.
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

    # 9. Distribución normal.
    # Curva simétrica de campana; relacionada con el teorema del límite central.
    # Aplicación: errores de medición y variaciones aproximadamente simétricas de rendimiento.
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


# Construye las configuraciones y sus nombres al cargar este módulo.
DISTRIBUTION_CONFIGS = get_distribution_configs()
DISTRIBUTION_NAMES = list(DISTRIBUTION_CONFIGS.keys())
