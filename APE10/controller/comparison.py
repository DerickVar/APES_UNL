"""Compara resultados experimentales y teóricos."""

import sys
from pathlib import Path
import numpy as np
from typing import Dict, List

# Añade la ruta del proyecto.
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from model.parameters import DISTRIBUTION_CONFIGS, DISTRIBUTION_NAMES


class ResultsAnalyzer:
    """Analiza los resultados y genera informes."""

    def __init__(self, results: Dict[str, Dict]):
        """Inicializa los componentes y los datos de la instancia."""
        self.results = results

    def get_overall_accuracy(self) -> Dict[str, float]:
        """Calcula el promedio y el máximo de los errores porcentuales."""
        mean_errors = []
        var_errors = []
        std_errors = []

        for result in self.results.values():
            err = result['errors']
            mean_errors.append(err['mean_rel_error_pct'])
            var_errors.append(err['variance_rel_error_pct'])
            std_errors.append(err['std_dev_rel_error_pct'])

        return {
            'mean_error_avg': np.mean(mean_errors),
            'mean_error_max': np.max(mean_errors),
            'variance_error_avg': np.mean(var_errors),
            'variance_error_max': np.max(var_errors),
            'std_error_avg': np.mean(std_errors),
            'std_error_max': np.max(std_errors),
        }

    def get_best_worst_distributions(self) -> Dict[str, Dict[str, str]]:
        """Identifica las distribuciones con menor y mayor error en media y varianza."""
        mean_errors = {name: res['errors']['mean_rel_error_pct']
                      for name, res in self.results.items()}

        best_mean = min(mean_errors, key=mean_errors.get)
        worst_mean = max(mean_errors, key=mean_errors.get)

        var_errors = {name: res['errors']['variance_rel_error_pct']
                     for name, res in self.results.items()}
        best_var = min(var_errors, key=var_errors.get)
        worst_var = max(var_errors, key=var_errors.get)

        display_names = {name: DISTRIBUTION_CONFIGS[name].display_name for name in DISTRIBUTION_NAMES}

        return {
            'best_mean_accuracy': {'name': best_mean, 'display': display_names[best_mean], 'error_pct': mean_errors[best_mean]},
            'worst_mean_accuracy': {'name': worst_mean, 'display': display_names[worst_mean], 'error_pct': mean_errors[worst_mean]},
            'best_var_accuracy': {'name': best_var, 'display': display_names[best_var], 'error_pct': var_errors[best_var]},
            'worst_var_accuracy': {'name': worst_var, 'display': display_names[worst_var], 'error_pct': var_errors[worst_var]},
        }

    def analyze_sample_size_effect(self, sample_sizes: List[int] = None) -> Dict:
        """Explica el efecto del tamaño de muestra con la escala teórica 1/sqrt(n)."""
        if sample_sizes is None:
            sample_sizes = [100, 1000, 10000, 100000]

        analysis = {
            'explanation': (
                "Al aumentar el tamaño de muestra, las estimaciones tienden a "
                "aproximarse a sus valores teoricos bajo los supuestos correspondientes. "
                "Para la media de muestras independientes con varianza finita, el error "
                "estandar es sigma/sqrt(n). La escala 1/sqrt(n) no es un porcentaje "
                "de error relativo ni garantiza que cada corrida mejore."
            ),
            'expected_error_reduction': {
                str(n): f"{1/np.sqrt(n):.6f}" for n in sample_sizes
            },
            'recommendation': (
                "Se usan las 10,000 muestras indicadas en la guia. El error observado "
                "depende de la distribucion, de la medida estimada y de la corrida; "
                "no se garantiza un error del 1%. Estos valores de escala son teoricos, "
                "no resultados de simulaciones con otros tamaños de muestra."
            )
        }
        return analysis

    def generate_interpretation_report(self) -> str:
        """Genera el informe de interpretación de resultados."""
        lines = []
        lines.append("=" * 70)
        lines.append("INFORME DE INTERPRETACION DE RESULTADOS")
        lines.append("=" * 70)

        # Resume los errores.
        accuracy = self.get_overall_accuracy()
        lines.append(f"\n[ESTADISTICAS] PRECISION GLOBAL (promedio sobre 9 distribuciones):")
        lines.append(f"   Error medio en media:      {accuracy['mean_error_avg']:.2f}% (max: {accuracy['mean_error_max']:.2f}%)")
        lines.append(f"   Error medio en varianza:   {accuracy['variance_error_avg']:.2f}% (max: {accuracy['variance_error_max']:.2f}%)")
        lines.append(f"   Error medio en desv. est.: {accuracy['std_error_avg']:.2f}% (max: {accuracy['std_error_max']:.2f}%)")

        # Compara los errores en la media.
        bw = self.get_best_worst_distributions()
        lines.append(f"\n[MEJOR] MEJOR PRECISION EN MEDIA: {bw['best_mean_accuracy']['display']} "
                     f"(error: {bw['best_mean_accuracy']['error_pct']:.2f}%)")
        lines.append(f"[ALERTA] MENOR PRECISION EN MEDIA: {bw['worst_mean_accuracy']['display']} "
                     f"(error: {bw['worst_mean_accuracy']['error_pct']:.2f}%)")

        # Explica el efecto del tamaño de muestra.
        ss_analysis = self.analyze_sample_size_effect()
        lines.append(f"\n[ANALISIS] EFECTO DEL TAMANO DE MUESTRA:")
        lines.append(f"   {ss_analysis['explanation']}")
        lines.append(f"   Escala teorica 1/sqrt(n), sin unidades:")
        for n, err in ss_analysis['expected_error_reduction'].items():
            lines.append(f"      n={n:>6}: escala = {err}")
        lines.append(f"   {ss_analysis['recommendation']}")

        # Añade notas por distribución.
        lines.append(f"\n[NOTAS] NOTAS POR DISTRIBUCION:")
        for name in DISTRIBUTION_NAMES:
            config = DISTRIBUTION_CONFIGS[name]
            result = self.results[name]
            err = result['errors']['mean_rel_error_pct']
            note = self._get_distribution_note(name, err)
            lines.append(f"   * {config.display_name:12}: error={err:5.2f}% - {note}")

        lines.append("\n" + "=" * 70)
        return "\n".join(lines)

    def _get_distribution_note(self, dist_name: str, error_pct: float) -> str:
        """Devuelve una nota descriptiva según la distribución y su error."""
        notes = {
            'uniform': "Muy precisa: distribucion simple, generador nativo exacto",
            'beta': "Buena precision: generador nativo de NumPy bien implementado",
            'erlang': "Buena: caso especial de Gamma con forma entera",
            'triangular': "Precision moderada: forma asimetrica requiere mas muestras",
            'exponential': "Muy precisa: generador nativo optimizado",
            'gamma': "Buena: forma no entera bien manejada por NumPy",
            'poisson': "Buena para media: varianza igual a media en Poisson",
            'johnson': "Menor precision: transformacion compleja, colas pesadas",
            'normal': "Muy precisa: generador nativo (Box-Muller/Ziggurat) optimo"
        }
        base_note = notes.get(dist_name, "")
        if error_pct > 5:
            return f"{base_note} [ALERTA] Error alto - revisar parametros o aumentar n"
        elif error_pct > 2:
            return f"{base_note} [OK] Error aceptable para n=10,000"
        else:
            return f"{base_note} [EXCELENTE] Excelente precision"

    def export_results_csv(self, filepath: str = 'results_comparison.csv') -> str:
        """Exporta la tabla comparativa a CSV."""
        import csv

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Distribución', 'Tipo',
                'Media_Teo', 'Media_Exp', 'Error_Media_%',
                'Var_Teo', 'Var_Exp', 'Error_Var_%',
                'Std_Teo', 'Std_Exp', 'Error_Std_%'
            ])

            for name in DISTRIBUTION_NAMES:
                config = DISTRIBUTION_CONFIGS[name]
                res = self.results[name]
                exp = res['experimental']
                theo = res['theoretical']
                err = res['errors']

                writer.writerow([
                    config.display_name,
                    'Discreta' if config.is_discrete else 'Continua',
                    f"{theo['mean']:.6f}", f"{exp['mean']:.6f}", f"{err['mean_rel_error_pct']:.4f}",
                    f"{theo['variance']:.6f}", f"{exp['variance']:.6f}", f"{err['variance_rel_error_pct']:.4f}",
                    f"{theo['std_dev']:.6f}", f"{exp['std_dev']:.6f}", f"{err['std_dev_rel_error_pct']:.4f}"
                ])

        return f"Resultados exportados a: {filepath}"


def analyze_results(results: Dict[str, Dict]) -> ResultsAnalyzer:
    """Crea el analizador de resultados."""
    return ResultsAnalyzer(results)
