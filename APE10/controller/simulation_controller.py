"""Controlador principal de la simulación automática."""

import sys
from pathlib import Path
from typing import Dict, Optional

# Ruta del proyecto.
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from model.parameters import DISTRIBUTION_CONFIGS, DISTRIBUTION_NAMES
from model.distributions import DistributionSampler
from model.statistics import StatisticsCalculator, format_comparison_table
from view.plots import DistributionPlotter, create_summary_figure


class SimulationController:
    """Organiza las etapas de la simulación automática."""

    def __init__(self, seed: int = 42):
        """Inicializa los componentes y los datos de la instancia."""
        self.seed = seed
        self.sampler = DistributionSampler(seed)
        self.calculator = StatisticsCalculator()
        self.plotter = DistributionPlotter()

        # Inicializa muestras y resultados.
        self.samples: Dict[str, 'np.ndarray'] = {}
        self.results: Dict[str, Dict] = {}
        self._is_simulated = False

    def run_simulation(self) -> Dict[str, Dict]:
        """Genera las muestras y calcula sus estadísticas."""
        print("[INICIO] Iniciando simulacion de 9 distribuciones...")
        print(f"   Semilla: {self.seed} | Tamano muestra: 10,000")

        # Genera las muestras.
        self.samples = self.sampler.generate_all_samples()
        print(f"  [OK] Muestras generadas para {len(self.samples)} distribuciones")

        # Compara las estadísticas.
        self.results = self.calculator.compare_all(self.samples)
        print("  [OK] Estadisticas calculadas (experimental vs teorico)")

        self._is_simulated = True
        print("[OK] Simulacion completada exitosamente.")

        return self.results

    def get_comparison_table(self) -> str:
        """Devuelve la tabla comparativa."""
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return format_comparison_table(self.results)

    def get_results(self) -> Dict[str, Dict]:
        """Devuelve los resultados de la simulación."""
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return self.results

    def get_samples(self) -> Dict[str, 'np.ndarray']:
        """Obtiene las muestras de una distribución."""
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return self.samples

    def generate_individual_plots(self, output_dir: str = '.', show: bool = False) -> Dict:
        """Genera las nueve gráficas individuales."""
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")

        return self.plotter.plot_all_distributions(
            self.samples, self.results, output_dir, show
        )

    def generate_summary_plot(self, output_path: str = 'summary_all_distributions.png') -> 'plt.Figure':
        """Genera la gráfica resumen 3x3."""
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")

        return create_summary_figure(self.samples, self.results, output_path)

    def get_distribution_details(self, dist_name: str) -> Dict:
        """Devuelve los detalles de una distribución."""
        if dist_name not in DISTRIBUTION_CONFIGS:
            raise ValueError(f"Distribución desconocida: {dist_name}")

        config = DISTRIBUTION_CONFIGS[dist_name]
        details = {
            'name': config.name,
            'display_name': config.display_name,
            'description': config.description,
            'parameters': {k: v for k, v in config.params.items() if k != 'size'},
            'theoretical': {
                'mean': config.theoretical_mean,
                'variance': config.theoretical_variance,
                'std_dev': config.theoretical_variance ** 0.5
            },
            'application': config.application,
            'is_discrete': config.is_discrete
        }

        if self._is_simulated and dist_name in self.results:
            details['experimental'] = self.results[dist_name]['experimental']
            details['errors'] = self.results[dist_name]['errors']

        return details

    def run_headless(self, generate_plots: bool = True, output_dir: str = '.') -> Dict:
        """Ejecuta la simulación automática y las gráficas opcionales."""
        self.run_simulation()

        # Muestra la tabla comparativa.
        print(self.get_comparison_table())

        if generate_plots:
            print("\n[GRAFICOS] Generando graficos...")
            self.generate_individual_plots(output_dir)
            self.generate_summary_plot(f"{output_dir}/summary_all_distributions.png")

        return self.results



def run_simulation(seed: int = 42, generate_plots: bool = True) -> Dict:
    """Genera las muestras y calcula sus estadísticas."""
    controller = SimulationController(seed)
    return controller.run_headless(generate_plots=generate_plots)
