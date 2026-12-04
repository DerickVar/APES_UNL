"""
Módulo de la interfaz de consola.
Permite ejecutar la simulación y consultar los resultados mediante un menú de texto.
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
import numpy as np


class CLIView:
    """
    Interfaz de consola para utilizar el simulador.
    Presenta un menú y atiende las opciones seleccionadas por el usuario.
    """

    def __init__(self, seed: int = 42):
        """Prepara los componentes que utiliza el menú interactivo.

        Recibe la semilla, la pasa al generador de muestras y crea las cachés
        de muestras y resultados inicialmente vacías.
        """
        self.sampler = DistributionSampler(seed)
        self.calculator = StatisticsCalculator()
        self.plotter = DistributionPlotter()
        self.samples_cache: Dict = {}
        self.results_cache: Dict = {}

    def run(self):
        """Mantiene activo el menú hasta que el usuario elige salir.

        Lee opciones de consola y llama a la operación correspondiente;
        avisa cuando una opción no pertenece a las seis disponibles.
        """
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
        """Muestra la presentación del simulador al iniciar el menú.

        Enumera las distribuciones disponibles e indica el tamaño de muestra
        y la semilla que realmente utiliza el generador de esta sesión.
        """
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
        """Muestra las seis operaciones disponibles en la interfaz de consola.

        Solo imprime el menú; la lectura de la opción y su ejecución se
        realizan en run.
        """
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
        """Genera las nueve muestras y calcula sus comparaciones estadísticas.

        Conserva ambas en las cachés de la vista y muestra la tabla. Las
        opciones de gráficas se ejecutan por separado desde el menú.
        """
        print("\n[INICIO] Ejecutando simulacion completa...")

        # Obtiene las muestras de las nueve distribuciones.
        self.samples_cache = self.sampler.generate_all_samples()
        print(f"  [OK] Generadas muestras para {len(self.samples_cache)} distribuciones")

        # Calcula las estadísticas experimentales y sus comparaciones teóricas.
        self.results_cache = self.calculator.compare_all(self.samples_cache)
        print("  [OK] Calculadas estadisticas experimentales y teoricas")

        # Muestra la tabla comparativa en consola.
        table = format_comparison_table(self.results_cache)
        print("\n" + table)

        print("\n[OK] Simulacion completa finalizada.")
        print("   Use opciones 3 o 4 para generar graficos.")

    def show_comparison_table(self):
        """Imprime la tabla correspondiente a los resultados guardados.

        Si la simulación todavía no se ha ejecutado, muestra un aviso
        para que el usuario seleccione primero la opción de generación.
        """
        if not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        table = format_comparison_table(self.results_cache)
        print("\n" + table)

    def generate_individual_plots(self):
        """Guarda las nueve gráficas individuales desde las cachés de la sesión.

        Utiliza la carpeta de trabajo actual y no abre ventanas. Muestra
        un aviso si aún faltan las muestras o sus estadísticas.
        """
        if not self.samples_cache or not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        print("\n[GRAFICOS] Generando 9 graficos individuales...")
        self.plotter.plot_all_distributions(
            self.samples_cache,
            self.results_cache,
            output_dir='.',
            show=False
        )
        print("[OK] Graficos individuales generados en el directorio actual.")

    def generate_summary_plot(self):
        """Guarda la comparación visual de las nueve distribuciones en una figura.

        Usa las cachés y escribe summary_all_distributions.png en la carpeta
        actual. Solicita ejecutar primero la simulación si faltan datos.
        """
        if not self.samples_cache or not self.results_cache:
            print("\n[AVISO] Primero debe ejecutar la simulacion (opcion 1).")
            return

        print("\n[GRAFICOS] Generando grafico resumen 3x3...")
        create_summary_figure(
            self.samples_cache,
            self.results_cache,
            output_path='summary_all_distributions.png'
        )
        print("[OK] Grafico resumen generado: summary_all_distributions.png")

    def show_distribution_info(self):
        """Solicita al usuario qué distribución desea consultar.

        Valida que la selección sea un entero entre 1 y 9 y delega la
        presentación de sus detalles; informa entradas no válidas.
        """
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
        """Imprime la ficha de la distribución identificada por dist_name.

        Consulta la configuración y muestra descripción, parámetros, momentos
        teóricos, aplicación y clasificación como discreta o continua.
        """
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
    """Crea la interfaz de consola con la semilla recibida y abre el menú.

    Centraliza el inicio de la sesión interactiva mediante CLIView.run.
    """
    cli = CLIView(seed=seed)
    cli.run()


if __name__ == '__main__':
    run_cli()
