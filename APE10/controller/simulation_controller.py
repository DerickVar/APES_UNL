"""
Controlador principal de la simulación automática.
Coordina la generación de muestras, los cálculos estadísticos y las gráficas.
"""

import sys
from pathlib import Path
from typing import Dict, Optional

# Añade la carpeta del proyecto para resolver las importaciones absolutas.
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from model.parameters import DISTRIBUTION_CONFIGS, DISTRIBUTION_NAMES
from model.distributions import DistributionSampler
from model.statistics import StatisticsCalculator, format_comparison_table
from view.plots import DistributionPlotter, create_summary_figure


class SimulationController:
    """
    Organiza las etapas de la simulación automática.
    Conecta los componentes del modelo con la vista de gráficas.
    """

    def __init__(self, seed: int = 42):
        """Conecta el generador, el calculador estadístico y la vista de gráficas.

        Recibe la semilla del experimento y prepara diccionarios vacíos para
        muestras y resultados, marcando la simulación como pendiente.
        """
        self.seed = seed
        self.sampler = DistributionSampler(seed)
        self.calculator = StatisticsCalculator()
        self.plotter = DistributionPlotter()

        # Prepara el almacenamiento de muestras y resultados de esta instancia.
        self.samples: Dict[str, 'np.ndarray'] = {}
        self.results: Dict[str, Dict] = {}
        self._is_simulated = False

    def run_simulation(self) -> Dict[str, Dict]:
        """Coordina la generación y comparación de las nueve distribuciones.

        Guarda las muestras y estadísticas en esta instancia, informa el avance
        por consola y devuelve el diccionario de comparaciones.
        """
        print("[INICIO] Iniciando simulacion de 9 distribuciones...")
        print(f"   Semilla: {self.seed} | Tamano muestra: 10,000")

        # Paso 1: genera las muestras de las nueve distribuciones.
        self.samples = self.sampler.generate_all_samples()
        print(f"  [OK] Muestras generadas para {len(self.samples)} distribuciones")

        # Paso 2: compara las estadísticas experimentales con las teóricas.
        self.results = self.calculator.compare_all(self.samples)
        print("  [OK] Estadisticas calculadas (experimental vs teorico)")

        self._is_simulated = True
        print("[OK] Simulacion completada exitosamente.")

        return self.results

    def get_comparison_table(self) -> str:
        """Devuelve la tabla de texto de la simulación ya ejecutada.

        Comprueba que existan resultados y lanza RuntimeError si todavía no se
        ha llamado a run_simulation.
        """
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return format_comparison_table(self.results)

    def get_results(self) -> Dict[str, Dict]:
        """Entrega el diccionario de resultados almacenado por el controlador.

        Lanza RuntimeError si la simulación aún no se ha ejecutado. Devuelve
        el mismo diccionario, sin crear una copia.
        """
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return self.results

    def get_samples(self) -> Dict[str, 'np.ndarray']:
        """Entrega los arreglos de muestras almacenados por distribución.

        Lanza RuntimeError si la simulación aún no se ha ejecutado. Devuelve
        el diccionario existente, sin volver a generar datos.
        """
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")
        return self.samples

    def generate_individual_plots(self, output_dir: str = '.', show: bool = False) -> Dict:
        """Solicita a la vista una gráfica por distribución ya simulada.

        Recibe la carpeta de salida y si deben mostrarse ventanas. Devuelve
        las figuras y lanza RuntimeError cuando todavía no hay simulación.
        """
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")

        return self.plotter.plot_all_distributions(
            self.samples, self.results, output_dir, show
        )

    def generate_summary_plot(self, output_path: str = 'summary_all_distributions.png') -> 'plt.Figure':
        """Solicita la figura resumen de nueve paneles en la ruta recibida.

        Utiliza las muestras y resultados existentes y devuelve la figura.
        Requiere haber ejecutado antes la simulación.
        """
        if not self._is_simulated:
            raise RuntimeError("Primero debe ejecutar run_simulation()")

        return create_summary_figure(self.samples, self.results, output_path)

    def get_distribution_details(self, dist_name: str) -> Dict:
        """Consulta parámetros, descripción, aplicación y momentos de dist_name.

        Devuelve un diccionario y añade los resultados experimentales cuando
        están disponibles. Lanza ValueError si el nombre no está configurado.
        """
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
        """Ejecuta la simulación y muestra su tabla sin interacción del usuario.

        Recibe si se dibujan gráficas y dónde guardarlas; en ese caso genera
        los nueve archivos individuales y el resumen. Devuelve las comparaciones;
        la exportación del CSV se realiza desde el punto de entrada.
        """
        self.run_simulation()

        # Muestra la tabla comparativa en consola.
        print(self.get_comparison_table())

        if generate_plots:
            print("\n[GRAFICOS] Generando graficos...")
            self.generate_individual_plots(output_dir)
            self.generate_summary_plot(f"{output_dir}/summary_all_distributions.png")

        return self.results


# Función auxiliar para ejecutar esta operación mediante una llamada directa.
def run_simulation(seed: int = 42, generate_plots: bool = True) -> Dict:
    """Permite ejecutar la simulación completa mediante una llamada directa.

    Crea un controlador con la semilla recibida, decide si genera gráficas
    y devuelve los resultados de su ejecución automática.
    """
    controller = SimulationController(seed)
    return controller.run_headless(generate_plots=generate_plots)
