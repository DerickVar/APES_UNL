"""Histogramas de las muestras reales de cada lenguaje, con densidades teóricas."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parents[2]


def main():
    destino = RAIZ / 'graficas'
    destino.mkdir(exist_ok=True)
    for lenguaje in ('python', 'java'):
        datos = np.loadtxt(RAIZ / 'results' / f'{lenguaje}_muestras.csv', delimiter=',', skiprows=1)
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.hist(datos[:, 0], bins=30, range=(0, 1), density=True, alpha=0.65, label='10 000 uniformes')
        ax.plot([0, 1], [1, 1], color='black', label='Densidad U(0,1)')
        ax.set(title=f'AP8 - {lenguaje.capitalize()}: muestra uniforme', xlabel='u', ylabel='Densidad')
        ax.legend(); fig.tight_layout()
        fig.savefig(destino / f'{lenguaje}_uniformes.png', dpi=150); plt.close(fig)
        fig, ax = plt.subplots(figsize=(8, 4.5))
        x = datos[:, 1]; puntos = np.linspace(0, x.max(), 500)
        ax.hist(x, bins=50, density=True, alpha=0.65, label='10 000 exponenciales')
        ax.plot(puntos, 0.5*np.exp(-0.5*puntos), label='f(x) = 0.5 exp(-0.5 x)', color='black')
        ax.set(title=f'AP8 - {lenguaje.capitalize()}: transformada inversa, λ = 0.5', xlabel='x', ylabel='Densidad')
        ax.legend(); fig.tight_layout()
        fig.savefig(destino / f'{lenguaje}_exponencial.png', dpi=150); plt.close(fig)
        fig, ejes = plt.subplots(1, 3, figsize=(13, 4), sharex=True, sharey=True)
        for ax, tasa, x in zip(ejes, (0.5, 1.0, 2.0), datos[:, 1:].T):
            ax.hist(x, bins=50, density=True, alpha=0.65, label='Muestra')
            ax.plot(puntos, tasa*np.exp(-tasa*puntos), color='black', label='Densidad teórica')
            ax.set(title=f'λ = {tasa}', xlabel='x')
            ax.legend()
        ejes[0].set_ylabel('Densidad')
        fig.suptitle(f'AP8 - {lenguaje.capitalize()}: efecto de λ (misma muestra U)')
        fig.tight_layout(); fig.savefig(destino / f'{lenguaje}_tasas.png', dpi=150); plt.close(fig)


if __name__ == '__main__':
    main()
