"""Tres tamaños de candidatos por distribución; conteos, eficiencia y evidencias."""
import csv
from pathlib import Path
import numpy as np
from modelo import simular

RAIZ = Path(__file__).resolve().parents[2]
TAMANOS, SEMILLA = (1000, 5000, 10000), 2026


def main():
    destino = RAIZ / 'results'
    destino.mkdir(exist_ok=True)
    lineas = [f'AP9 Python | semilla={SEMILLA}',
              'distribucion | candidatos | aceptados | rechazados | eficiencia % | teorica % | diferencia pp']
    with (destino / 'python_eficiencia.csv').open('w', newline='', encoding='utf-8') as f:
        escritor = csv.writer(f)
        escritor.writerow(['distribucion', 'n', 'aceptados', 'rechazados', 'eficiencia_pct', 'teorica_pct', 'diferencia_pp'])
        for potencia in (1, 2):
            nombre = '2x' if potencia == 1 else '3x2'
            for n in TAMANOS:
                x, u, r, mascara = simular(n, potencia, SEMILLA)
                aceptados = int(np.count_nonzero(mascara))
                eficiencia, teorica = aceptados/n*100, 100/(potencia+1)
                fila = [nombre, n, aceptados, n-aceptados, eficiencia, teorica, eficiencia-teorica]
                escritor.writerow(fila)
                lineas.append(f'{nombre} | {n} | {aceptados} | {n-aceptados} | {eficiencia:.6f} | {teorica:.6f} | {eficiencia-teorica:.6f}')
                np.savetxt(destino / f'python_{nombre}_{n}.csv',
                           np.column_stack([x, u, r, mascara.astype(int)]), delimiter=',',
                           header='x,u,r,aceptado', comments='', fmt=['%.17g', '%.17g', '%.17g', '%d'])
    texto = '\n'.join(lineas) + '\n'
    (destino / 'python_ejecucion.txt').write_text(texto, encoding='utf-8')
    print(texto)


if __name__ == '__main__':
    main()
