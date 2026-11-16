"""Punto de entrada: lee parametros, llama al motor y muestra/guarda resultados."""
import argparse  # Lee opciones como --seed y --repetitions desde la terminal.
import csv  # Escribe resultados en columnas separadas por comas.
from pathlib import Path

from modelo import MODULO, MODELOS
from motor import ejecutar_experimento

# Cantidades de ensayos para observar como cambian la estimacion, el error y el tiempo.
TAMANOS = (1000, 10000, 100000, 1000000)
# Nombres y orden de las columnas; coinciden con el CSV de Java.
CAMPOS = ['model', 'n', 'seed', 'estimate', 'theory', 'abs_error',
          'se', 'ci_low', 'ci_high', 'chi2', 'median_ms', 'min_ms', 'max_ms',
          'repetitions', 'final_state'] + [f'count_{i}' for i in range(1, 7)]


def main():
    # Si no se pasan argumentos, se usan la semilla 2026 y cinco repeticiones.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=2026)
    parser.add_argument('--repetitions', type=int, default=5)
    parser.add_argument('--output', default='results/python.csv')
    opciones = parser.parse_args()
    # La semilla cero produciria una secuencia de ceros; debe estar en el rango del generador.
    if not 1 <= opciones.seed < MODULO:
        parser.error(f'La semilla debe estar entre 1 y {MODULO-1}.')
    if opciones.repetitions < 1:
        parser.error('Se necesita al menos una repeticion.')
    # Prepara el destino. with cierra el archivo automaticamente al terminar.
    destino = Path(opciones.output)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open('w', newline='', encoding='utf-8') as archivo:
        # DictWriter coloca cada valor del diccionario bajo su columna correspondiente.
        escritor = csv.DictWriter(archivo, fieldnames=CAMPOS)
        escritor.writeheader()
        # Dos modelos por cuatro tamanos: ocho configuraciones, igual que en Java.
        for modelo in MODELOS:
            for n in TAMANOS:
                # El motor ejecuta; el main guarda y muestra. Las formulas estan en modelo.py.
                resultado = ejecutar_experimento(modelo, n, opciones.seed, opciones.repetitions)
                escritor.writerow(resultado)
                # El formato .9f/.3f redondea la presentacion, no los valores calculados.
                print(f'{modelo:15s} N={n:7d} estimacion={resultado["estimate"]:.9f} '
                      f'error={resultado["abs_error"]:.9f} mediana={resultado["median_ms"]:.3f} ms')


# Ejecuta main solo al lanzar este archivo; importarlo no inicia las simulaciones.
if __name__ == '__main__':
    main()
