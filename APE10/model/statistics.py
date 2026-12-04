"""
Módulo de cálculos estadísticos.
Calcula las estadísticas de las muestras y consulta los momentos teóricos configurados.
"""

import numpy as np
from scipy import stats
from typing import Dict, Tuple
from .parameters import DISTRIBUTION_CONFIGS


class StatisticsCalculator:
    """
    Calcula estadísticas experimentales y obtiene las teóricas para compararlas.
    """

    @staticmethod
    def calculate_experimental(samples: np.ndarray) -> Dict[str, float]:
        """Resume el arreglo de muestras mediante sus estadísticas descriptivas.

        Devuelve media, varianza, desviación estándar y cantidad de datos.
        La varianza y la desviación utilizan divisor N, mediante ddof=0.
        """
        return {
            'mean': float(np.mean(samples)),
            'variance': float(np.var(samples, ddof=0)),  # Varianza descriptiva de las muestras, con divisor n.
            'std_dev': float(np.std(samples, ddof=0)),
            'sample_size': len(samples)
        }

    @staticmethod
    def get_theoretical(dist_name: str) -> Dict[str, float]:
        """Consulta los momentos teóricos de la distribución indicada.

        Devuelve la media y varianza configuradas y la desviación estándar
        calculada como la raíz cuadrada de la varianza.
        """
        config = DISTRIBUTION_CONFIGS[dist_name]
        return {
            'mean': config.theoretical_mean,
            'variance': config.theoretical_variance,
            'std_dev': np.sqrt(config.theoretical_variance)
        }

    @staticmethod
    def calculate_errors(experimental: Dict[str, float], theoretical: Dict[str, float]) -> Dict[str, float]:
        """Compara las estadísticas experimentales con las teóricas recibidas.

        Devuelve el error absoluto y el porcentual de media, varianza y
        desviación estándar. Divide por el valor absoluto teórico; cuando
        este es cero representa el error relativo mediante infinito.
        """
        errors = {}
        for key in ['mean', 'variance', 'std_dev']:
            exp_val = experimental[key]
            theo_val = theoretical[key]
            abs_error = abs(exp_val - theo_val)
            rel_error = abs_error / abs(theo_val) * 100 if theo_val != 0 else float('inf')
            errors[f'{key}_abs_error'] = abs_error
            errors[f'{key}_rel_error_pct'] = rel_error
        return errors

    @staticmethod
    def compare_distribution(dist_name: str, samples: np.ndarray) -> Dict:
        """Reúne la comparación estadística de una distribución y sus muestras.

        Calcula estadísticas experimentales, consulta las teóricas y obtiene
        los errores. Devuelve los tres grupos junto con el nombre de distribución.
        """
        experimental = StatisticsCalculator.calculate_experimental(samples)
        theoretical = StatisticsCalculator.get_theoretical(dist_name)
        errors = StatisticsCalculator.calculate_errors(experimental, theoretical)

        return {
            'distribution': dist_name,
            'experimental': experimental,
            'theoretical': theoretical,
            'errors': errors
        }

    @staticmethod
    def compare_all(samples_dict: Dict[str, np.ndarray]) -> Dict[str, Dict]:
        """Compara cada arreglo del diccionario de muestras con su distribución.

        Devuelve un diccionario de resultados por nombre, delegando los cálculos
        de cada entrada en compare_distribution.
        """
        return {
            name: StatisticsCalculator.compare_distribution(name, samples)
            for name, samples in samples_dict.items()
        }


def format_comparison_table(results: Dict[str, Dict]) -> str:
    """Convierte el diccionario de comparaciones en una tabla de texto.

    Presenta media, varianza, desviación estándar y errores porcentuales
    con redondeo para consola. Devuelve el texto sin modificar los resultados.
    """
    lines = []
    lines.append("=" * 110)
    lines.append("TABLA COMPARATIVA: VALORES TEÓRICOS vs EXPERIMENTALES (n=10,000)")
    lines.append("=" * 110)
    lines.append(f"{'Distribución':<15} {'Media Teo.':>12} {'Media Exp.':>12} {'Error %':>10}  "
                 f"{'Var Teo.':>12} {'Var Exp.':>12} {'Error %':>10}  "
                 f"{'Std Teo.':>10} {'Std Exp.':>10} {'Error %':>10}")
    lines.append("-" * 110)

    display_names = {
        'uniform': 'Uniforme',
        'beta': 'Beta',
        'erlang': 'Erlang',
        'triangular': 'Triangular',
        'exponential': 'Exponencial',
        'gamma': 'Gamma',
        'poisson': 'Poisson',
        'johnson': 'Johnson SU',
        'normal': 'Normal'
    }

    for dist_name, result in results.items():
        disp_name = display_names.get(dist_name, dist_name)
        exp = result['experimental']
        theo = result['theoretical']
        err = result['errors']

        lines.append(
            f"{disp_name:<15} "
            f"{theo['mean']:>12.4f} {exp['mean']:>12.4f} {err['mean_rel_error_pct']:>9.2f}%  "
            f"{theo['variance']:>12.4f} {exp['variance']:>12.4f} {err['variance_rel_error_pct']:>9.2f}%  "
            f"{theo['std_dev']:>10.4f} {exp['std_dev']:>10.4f} {err['std_dev_rel_error_pct']:>9.2f}%"
        )

    lines.append("=" * 110)
    return "\n".join(lines)
