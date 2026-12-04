#!/usr/bin/env python3
"""
Punto de entrada del simulador de distribuciones de probabilidad.

Práctica 10 - Análisis y Generación Computacional de Distribuciones de Probabilidad
UNL - Ingeniería en Computación - Ciclo 5 - Simulación
Docente: Ing. José Guamán

Uso:
    python main.py              # Modo interactivo (CLI)
    python main.py --headless   # Modo automático (genera todo y sale)
    python main.py --help       # Muestra ayuda
"""

import argparse
import sys
from pathlib import Path

# Añade la carpeta del proyecto a la ruta de búsqueda de módulos.
sys.path.insert(0, str(Path(__file__).parent))

from controller.simulation_controller import SimulationController, run_simulation
from controller.comparison import analyze_results
from view.cli import run_cli


def run_headless_mode(generate_plots: bool = True, output_dir: str = '.', seed: int = 42) -> int:
    """Ejecuta la simulación completa sin mostrar un menú interactivo.

    Recibe la semilla, la carpeta de salida y si se deben generar gráficas.
    Muestra la tabla y el análisis, exporta el CSV y devuelve 0 si termina
    correctamente o 1 si ocurre un error.
    """
    print("=" * 60)
    print("  MODO AUTOMATICO - SIMULACION COMPLETA")
    print("=" * 60)

    try:
        # Ejecuta la simulación con la semilla recibida.
        controller = SimulationController(seed=seed)
        results = controller.run_headless(generate_plots=generate_plots, output_dir=output_dir)

        # Analiza los resultados y muestra su interpretación.
        analyzer = analyze_results(results)
        print(analyzer.generate_interpretation_report())

        # Exporta la tabla de resultados a CSV.
        csv_path = Path(output_dir) / 'results_comparison.csv'
        print(analyzer.export_results_csv(str(csv_path)))

        print("\n[OK] Ejecucion automatica completada exitosamente.")
        return 0

    except Exception as e:
        print(f"\n[ERROR] Error durante la simulacion: {e}")
        import traceback
        traceback.print_exc()
        return 1


def run_interactive_mode(seed: int = 42) -> int:
    """Abre el menú de consola usando la semilla recibida.

    Devuelve 0 al salir normalmente, 130 si el usuario interrumpe la ejecución
    o 1 si se produce un error.
    """
    try:
        run_cli(seed=seed)
        return 0
    except KeyboardInterrupt:
        print("\n\n[AVISO] Interrumpido por el usuario.")
        return 130
    except Exception as e:
        print(f"\n[ERROR] Error en modo interactivo: {e}")
        import traceback
        traceback.print_exc()
        return 1


def main():
    """Lee las opciones de la terminal y selecciona el modo de ejecución.

    Crea la carpeta solicitada y pasa la semilla al modo automático o
    interactivo. Devuelve el código de salida del modo elegido.
    """
    parser = argparse.ArgumentParser(
        description='Simulador de Distribuciones de Probabilidad - Práctica 10',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py                    # Modo interactivo con menú
  python main.py --headless         # Ejecución automática completa
  python main.py --headless --no-plots  # Solo cálculos, sin gráficos
  python main.py --output ./resultados  # Directorio de salida personalizado
        """
    )

    parser.add_argument(
        '--headless', '-H',
        action='store_true',
        help='Ejecutar en modo automático (sin menú interactivo)'
    )

    parser.add_argument(
        '--no-plots',
        action='store_true',
        help='No generar gráficos PNG (solo cálculos y tabla)'
    )

    parser.add_argument(
        '--output', '-o',
        type=str,
        default='.',
        help='Directorio de salida para gráficos y CSV (default: directorio actual)'
    )

    parser.add_argument(
        '--seed', '-s',
        type=int,
        default=42,
        help='Semilla aleatoria para reproducibilidad (default: 42)'
    )

    parser.add_argument(
        '--version', '-v',
        action='version',
        version='Simulador Distribuciones v1.0 - Práctica 10 UNL'
    )

    args = parser.parse_args()

    # Crea la carpeta de salida si todavía no existe.
    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)

    if args.headless:
        return run_headless_mode(
            generate_plots=not args.no_plots,
            output_dir=str(output_path),
            seed=args.seed
        )
    else:
        return run_interactive_mode(seed=args.seed)


if __name__ == '__main__':
    sys.exit(main())
