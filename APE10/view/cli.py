"""Módulo de la interfaz de consola."""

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
import numpy as np


class CLIView:
    """Interfaz de consola para utilizar el simulador."""

    def __init__(self, seed: int = 42):
        """Inicializa los componentes y los datos de la instancia."""
        self.sampler = DistributionSampler(seed)
        self.calculator = StatisticsCalculator()
        self.plotter = DistributionPlotter()
        self.samples_cache: Dict = {}
        self.results_cache: Dict = {}
        self.output_dir = PROJECT_ROOT / 'resultados'

    def run(self):
        """Atiende las opciones del menú hasta salir."""
        self.print_header()

        while True:
            self.print_menu()
            choice = input("\nSeleccione una opción (1-6): ").strip()

            if choice == '1':
                self.run_full_simulation()
            elif choice == '2':
                self.show_comparison_table()
            elif choice == '3':
                self.generate_individual_plots()
            elif choice == '4':
                self.generate_summary_plot()
            elif choice == '5':
                self.show_distribution_info()
            elif choice == '6':
                print("\n¡Gracias por usar el simulador! Hasta luego.")
                break
            else:
                print("[ERROR] Opcion invalida. Intente de nuevo.")

    def print_header(self):
        """Muestra la presentación del simulador."""
        print("\n" + "=" * 60)
        print("  SIMULADOR DE DISTRIBUCIONES DE PROBABILIDAD")
        print("  Práctica 10 - Análisis y Generación Computacional")
        print("  UNL - Ingeniería en Computación - Ciclo 5")
        print("=" * 60)
        print(f"\nDistribuciones disponibles: {len(DISTRIBUTION_NAMES)}")
        for i, name in enumerate(DISTRIBUTION_NAMES, 1):
            print(f"  {i}. {DISTRIBUTION_CONFIGS[name].display_name}")
        print(f"\nTamaño de muestra: 10,000 | Semilla fija: {self.sampler.seed} (reproducible)")

    def print_menu(self):
        """Muestra las opciones del menú."""
        print("\n" + "-" * 40)
        print("MENÚ PRINCIPAL")
        print("-" * 40)
        print("1. Ejecutar simulación completa (generar todo)")
        print("2. Mostrar tabla comparativa (teórico vs experimental)")
        print("3. Generar 9 gráficos individuales (PNG)")
        print("4. Generar gráfico resumen 3x3 (PNG)")
        print("5. Ver información de una distribución")
        print("6. Salir")

    def run_full_simulation(self):
        """Genera muestras, calcula estadísticas y muestra la tabla."""
        print("\n[INICIO] Ejecutando simulacion completa...")

        # Genera las muestras.
        self.samples_cache = self.sampler.generate_all_samples()
        print(f"  [OK] Generadas muestras para {len(self.samples_cache)} distribuciones")

        # Compara las estadísticas.
        self.results_cache = self.calculator.compare_all(self.samples_cache)
        print("  [OK] Calculadas estadisticas experimentales y teoricas")

        # Muestra la tabla comparativa.
        table = format_comparison_table(self.results_cache)
        print("\n" + table)

        print("\n[OK] Simulacion completa finalizada.")
        print("   Use opciones 3 o 4 para generar graficos.")

    def show_comparison_table(self):
        """Muestra la tabla comparativa."""
        if not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        table = format_comparison_table(self.results_cache)
        print("\n" + table)

    def generate_individual_plots(self):
        """Guarda las nueve gráficas en resultados y reemplaza las anteriores."""
        if not self.samples_cache or not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        print("\n[GRAFICOS] Generando 9 graficos individuales...")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.plotter.plot_all_distributions(
            self.samples_cache,
            self.results_cache,
            output_dir=str(self.output_dir),
            show=False
        )
        print(f"[OK] Graficos individuales generados en: {self.output_dir}")

    def generate_summary_plot(self):
        """Guarda el resumen 3x3 en resultados y reemplaza el anterior."""
        if not self.samples_cache or not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        print("\n[GRAFICOS] Generando grafico resumen 3x3...")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / 'summary_all_distributions.png'
        create_summary_figure(
            self.samples_cache,
            self.results_cache,
            output_path=str(output_path)
        )
        print(f"[OK] Grafico resumen generado: {output_path}")

    def show_distribution_info(self):
        """Permite consultar una distribución."""
        print("\nDistribuciones disponibles:")
        for i, name in enumerate(DISTRIBUTION_NAMES, 1):
            print(f"  {i}. {DISTRIBUTION_CONFIGS[name].display_name}")

        try:
            choice = int(input("\nSeleccione numero (1-9): ").strip())
            if 1 <= choice <= 9:
                dist_name = DISTRIBUTION_NAMES[choice - 1]
                self._print_distribution_details(dist_name)
            else:
                print("[ERROR] Numero fuera de rango.")
        except ValueError:
            print("[ERROR] Entrada invalida.")

    def _print_distribution_details(self, dist_name: str):
        """Muestra los detalles de la distribución elegida."""
        config = DISTRIBUTION_CONFIGS[dist_name]

        print("\n" + "=" * 50)
        print(f"  DETALLES: {config.display_name.upper()}")
        print("=" * 50)
        print(f"\n[DESCRIPCION] {config.description}")
        print(f"\n[PARAMETROS] Parametros utilizados:")
        for param, value in config.params.items():
            if param != 'size':
                print(f"      {param} = {value}")
        print(f"\n[ESTADISTICAS] Estadisticas teoricas:")
        print(f"      Media (μ)      = {config.theoretical_mean:.4f}")
        print(f"      Varianza (σ²)  = {config.theoretical_variance:.4f}")
        print(f"      Desv. Est. (σ) = {np.sqrt(config.theoretical_variance):.4f}")
        print(f"\n[APLICACION] Aplicacion en Computacion:")
        print(f"      {config.application}")
        print(f"\n[TIPO] {'Discreta' if config.is_discrete else 'Continua'}")
        print("=" * 50)


def run_cli(seed: int = 42):
    """Inicia el menú interactivo."""
    cli = CLIView(seed=seed)
    cli.run()


if __name__ == '__main__':
    run_cli()
