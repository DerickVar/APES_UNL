"""Histogramas y puntos aceptados/rechazados usando los CSV ejecutados."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[2]


def main():
    destino = RAIZ / 'graficas'
    destino.mkdir(exist_ok=True)
    curva = np.linspace(0, 1, 400)
    for lenguaje in ('python', 'java'):
        for potencia, nombre in ((1, '2x'), (2, '3x2')):
            fig, ejes = plt.subplots(2, 3, figsize=(14, 8), sharex=True)
            for columna, n in enumerate((1000, 5000, 10000)):
                datos = np.loadtxt(RAIZ / 'results' / f'{lenguaje}_{nombre}_{n}.csv', delimiter=',', skiprows=1)
                x, u, _, aceptado = datos.T
                aceptado = aceptado.astype(bool)
                ax = ejes[0, columna]
                ax.scatter(x[~aceptado], u[~aceptado], s=3, alpha=0.35, c='#c65042', label='Rechazados', rasterized=True)
                ax.scatter(x[aceptado], u[aceptado], s=3, alpha=0.35, c='#2278a5', label='Aceptados', rasterized=True)
                ax.plot(curva, curva**potencia, color='black', label='R = f / (M g)')
                ax.set(title=f'N = {n}; aceptados = {aceptado.sum()}', ylabel='U', ylim=(0, 1))
                ax.legend(fontsize=8, loc='upper left')
                ax = ejes[1, columna]
                ax.hist(x[aceptado], bins=30, range=(0, 1), density=True, alpha=0.65, label='Aceptados')
                ax.plot(curva, (potencia+1)*curva**potencia, color='black', label=f'f(x) = {"2x" if potencia==1 else "3x²"}')
                ax.set(xlabel='x', ylabel='Densidad', ylim=(0, 3.5)); ax.legend(fontsize=8)
            fig.suptitle(f'AP9 - {lenguaje.capitalize()}: {"f(x) = 2x" if potencia==1 else "complementaria f(x) = 3x²"}; g(x) = 1; M = {potencia+1}')
            fig.tight_layout(); fig.savefig(destino / f'{lenguaje}_{nombre}.png', dpi=150); plt.close(fig)


if __name__ == '__main__':
    main()
