"""Ejecuta las cinco actividades; conserva muestras y estadísticas reales."""
import csv
from pathlib import Path
import numpy as np
from modelo import generar_uniformes, transformar, estadisticas

RAIZ = Path(__file__).resolve().parents[2]
N, SEMILLA = 10000, 2026
TASAS = (0.5, 1.0, 2.0)


def main():
    salida = RAIZ / 'results'
    salida.mkdir(exist_ok=True)
    u = generar_uniformes(N, SEMILLA)
    muestras = [transformar(u, tasa) for tasa in TASAS]
    np.savetxt(salida / 'python_muestras.csv', np.column_stack([u, *muestras]),
               delimiter=',', header='u,x_0.5,x_1.0,x_2.0', comments='', fmt='%.17g')
    lineas = [f'AP8 Python | N={N} | semilla={SEMILLA}',
              f'Uniformes: media={np.mean(u):.10f}; varianza={np.var(u):.10f}',
              'Varianza experimental: divisor N (ddof=0).',
              'Primeros 10 valores exponenciales (lambda=0.5):',
              ', '.join(f'{x:.10f}' for x in muestras[0][:10]),
              f'Cantidad de exponenciales por lambda: {N}',
              'lambda | media teorica | media experimental | varianza teorica | varianza experimental | error media % | error varianza %']
    with (salida / 'python_estadisticas.csv').open('w', newline='', encoding='utf-8') as f:
        escritor = csv.writer(f)
        escritor.writerow(['lambda', 'media_teorica', 'media_experimental', 'varianza_teorica',
                           'varianza_experimental', 'error_media_pct', 'error_varianza_pct'])
        for tasa, x in zip(TASAS, muestras):
            fila = estadisticas(x, tasa)
            escritor.writerow(fila)
            lineas.append(' | '.join(f'{v:.10f}' for v in fila))
    texto = '\n'.join(lineas) + '\n'
    (salida / 'python_ejecucion.txt').write_text(texto, encoding='utf-8')
    print(texto)


if __name__ == '__main__':
    main()
