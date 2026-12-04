"""
Módulo de visualización de las distribuciones.
Genera histogramas, densidades o masas teóricas y líneas de ambas medias.
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from typing import Dict, Tuple, Optional

# Añade la carpeta del proyecto para resolver las importaciones absolutas.
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from model.parameters import DISTRIBUTION_CONFIGS


class DistributionPlotter:
    """
    Construye las gráficas individuales de las nueve distribuciones.
    Cada gráfica muestra el histograma, la teoría y las medias experimental y teórica.
    """

    def __init__(self, style: str = 'seaborn-v0_8-whitegrid'):
        """Configura el estilo y tamaño de las gráficas de esta instancia.

        Recibe un nombre de estilo de Matplotlib; si no está disponible usa
        el predeterminado. Establece dimensiones y resolución iniciales.
        """
        try:
            plt.style.use(style)
        except OSError:
            plt.style.use('default')
        self.fig_size = (10, 6)
        self.dpi = 100

    def plot_distribution(self,
                         dist_name: str,
                         samples: np.ndarray,
                         experimental_mean: float,
                         theoretical_mean: float,
                         save_path: Optional[str] = None,
                         show: bool = False) -> plt.Figure:
        """Construye la gráfica individual de la distribución indicada.

        Recibe muestras y ambas medias, añade histograma, curva, ejes, título,
        leyenda y cuadrícula. Puede guardar o mostrar la figura y la devuelve;
        cuando show es False la cierra tras prepararla.
        """
        config = DISTRIBUTION_CONFIGS[dist_name]

        fig, ax = plt.subplots(figsize=self.fig_size, dpi=self.dpi)

        if config.is_discrete:
            self._plot_discrete(ax, config, samples, experimental_mean, theoretical_mean)
        else:
            self._plot_continuous(ax, config, samples, experimental_mean, theoretical_mean)

        # Añade título, nombres de ejes, leyenda y cuadrícula.
        ax.set_title(f"Distribución {config.display_name} (n={len(samples):,})",
                     fontsize=14, fontweight='bold')
        ax.set_xlabel("Valor", fontsize=12)
        ax.set_ylabel("Densidad / Frecuencia" if not config.is_discrete else "Probabilidad", fontsize=12)
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(True, alpha=0.3)

        # Aplica los límites de visualización configurados para el eje horizontal.
        if config.x_range:
            ax.set_xlim(config.x_range)

        plt.tight_layout()

        if save_path:
            fig.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"  Gráfico guardado: {save_path}")

        if show:
            plt.show()
        else:
            plt.close(fig)

        return fig

    def _plot_continuous(self, ax, config, samples, exp_mean, theo_mean):
        """Dibuja una distribución continua sobre el eje recibido.

        Usa las muestras y configuración para normalizar el histograma como
        densidad, superponer la PDF teórica y señalar las dos medias.
        Modifica ax; no crea ni guarda una figura independiente.
        """
        # Dibuja el histograma normalizado como densidad.
        n, bins, patches = ax.hist(samples, bins=config.bins, density=True,
                                    alpha=0.6, color='steelblue', edgecolor='white',
                                    label='Muestras (histograma normalizado)')

        # Evalúa y dibuja la densidad teórica.
        x_range = config.x_range if config.x_range else (samples.min(), samples.max())
        x = np.linspace(x_range[0], x_range[1], 500)

        pdf_values = self._get_theoretical_pdf(config, x)
        ax.plot(x, pdf_values, 'r-', linewidth=2.5, label='PDF Teórica')

        # Señala las medias experimental y teórica con líneas verticales.
        ax.axvline(exp_mean, color='blue', linestyle='--', linewidth=2,
                   label=f'Media experimental: {exp_mean:.4f}')
        ax.axvline(theo_mean, color='red', linestyle='--', linewidth=2,
                   label=f'Media teórica: {theo_mean:.4f}')

        # Sombrea el área bajo la curva teórica para facilitar su lectura.
        ax.fill_between(x, pdf_values, alpha=0.1, color='red')

    def _plot_discrete(self, ax, config, samples, exp_mean, theo_mean):
        """Dibuja Poisson sobre el eje recibido usando intervalos de ancho uno.

        Superpone el histograma normalizado, la masa teórica y las líneas
        de ambas medias; coloca marcas enteras para los valores observables.
        """
        # Agrupa los conteos discretos en intervalos de ancho uno.
        max_val = int(max(samples.max(), config.x_range[1] if config.x_range else samples.max()))
        bins = np.arange(-0.5, max_val + 1.5, 1)

        ax.hist(samples, bins=bins, density=True, alpha=0.6,
                color='steelblue', edgecolor='white', align='mid',
                label='Muestras (histograma normalizado)')

        # Evalúa y dibuja la masa de probabilidad teórica.
        x = np.arange(0, max_val + 1)
        pmf_values = self._get_theoretical_pmf(config, x)
        ax.plot(x, pmf_values, 'ro-', linewidth=2, markersize=6, label='PMF Teórica')
        ax.vlines(x, 0, pmf_values, colors='red', alpha=0.3)

        # Señala las medias experimental y teórica con líneas verticales.
        ax.axvline(exp_mean, color='blue', linestyle='--', linewidth=2,
                   label=f'Media experimental: {exp_mean:.4f}')
        ax.axvline(theo_mean, color='red', linestyle='--', linewidth=2,
                   label=f'Media teórica: {theo_mean:.4f}')

        # Coloca las marcas del eje horizontal en valores enteros.
        ax.set_xticks(x)

    def _get_theoretical_pdf(self, config, x: np.ndarray) -> np.ndarray:
        """Evalúa la densidad continua configurada en los puntos del arreglo x.

        Recibe la configuración y devuelve valores de PDF mediante SciPy o
        la transformación normal de Johnson SU. Devuelve ceros para nombres
        que no estén contemplados en esta función.
        """
        if config.name == 'uniform':
            return stats.uniform.pdf(x, loc=config.params['low'], scale=config.params['high'] - config.params['low'])
        elif config.name == 'beta':
            return stats.beta.pdf(x, a=config.params['a'], b=config.params['b'])
        elif config.name == 'erlang':
            return stats.gamma.pdf(x, a=config.params['shape'], scale=config.params['scale'])
        elif config.name == 'triangular':
            return stats.triang.pdf(x, c=(config.params['mode'] - config.params['left']) /
                                   (config.params['right'] - config.params['left']),
                                   loc=config.params['left'], scale=config.params['right'] - config.params['left'])
        elif config.name == 'exponential':
            return stats.expon.pdf(x, scale=config.params['scale'])
        elif config.name == 'gamma':
            return stats.gamma.pdf(x, a=config.params['shape'], scale=config.params['scale'])
        elif config.name == 'johnson':
            # Densidad Johnson SU obtenida de la transformación normal.
            gamma = config.params['gamma']
            delta = config.params['delta']
            xi = config.params['xi']
            lambda_ = config.params['lambda']
            z = gamma + delta * np.arcsinh((x - xi) / lambda_)
            pdf = (delta / (lambda_ * np.sqrt(1 + ((x - xi) / lambda_)**2))) * stats.norm.pdf(z)
            return pdf
        elif config.name == 'normal':
            return stats.norm.pdf(x, loc=config.params['loc'], scale=config.params['scale'])
        else:
            return np.zeros_like(x)

    def _get_theoretical_pmf(self, config, x: np.ndarray) -> np.ndarray:
        """Evalúa la masa de probabilidad de Poisson en los valores recibidos.

        Usa el parámetro lam de config y devuelve el arreglo de probabilidades;
        para otro nombre devuelve un arreglo de ceros.
        """
        if config.name == 'poisson':
            return stats.poisson.pmf(x, mu=config.params['lam'])
        return np.zeros_like(x)

    def plot_all_distributions(self,
                              samples_dict: Dict[str, np.ndarray],
                              results_dict: Dict[str, Dict],
                              output_dir: str = '.',
                              show: bool = False) -> Dict[str, plt.Figure]:
        """Genera un archivo PNG individual por cada distribución configurada.

        Recibe muestras, resultados, carpeta de salida y si se muestran figuras.
        Extrae las dos medias y delega cada dibujo en plot_distribution.
        Devuelve las figuras por nombre; la carpeta debe existir.
        """
        figures = {}

        print("\nGenerando graficos para las 9 distribuciones...")
        for dist_name in DISTRIBUTION_CONFIGS.keys():
            samples = samples_dict[dist_name]
            exp_mean = results_dict[dist_name]['experimental']['mean']
            theo_mean = results_dict[dist_name]['theoretical']['mean']

            save_path = f"{output_dir}/dist_{dist_name}.png"
            fig = self.plot_distribution(dist_name, samples, exp_mean, theo_mean,
                                         save_path=save_path, show=show)
            figures[dist_name] = fig
            print(f"  [OK] {DISTRIBUTION_CONFIGS[dist_name].display_name}")

        print(f"\nTodos los graficos guardados en: {output_dir}/")
        return figures


def create_summary_figure(samples_dict: Dict[str, np.ndarray],
                         results_dict: Dict[str, Dict],
                         output_path: str = 'summary_all_distributions.png') -> plt.Figure:
    """Reúne las nueve distribuciones en una figura de tres filas y tres columnas.

    Recibe las muestras, sus comparaciones y la ruta de salida. Reutiliza
    el dibujo continuo o discreto de DistributionPlotter, guarda y cierra
    la figura y devuelve su objeto para su posible consulta.
    """
    fig, axes = plt.subplots(3, 3, figsize=(18, 14), dpi=100)
    axes = axes.flatten()

    plotter = DistributionPlotter()

    for idx, (dist_name, samples) in enumerate(samples_dict.items()):
        config = DISTRIBUTION_CONFIGS[dist_name]
        ax = axes[idx]

        exp_mean = results_dict[dist_name]['experimental']['mean']
        theo_mean = results_dict[dist_name]['theoretical']['mean']

        if config.is_discrete:
            plotter._plot_discrete(ax, config, samples, exp_mean, theo_mean)
        else:
            plotter._plot_continuous(ax, config, samples, exp_mean, theo_mean)

        ax.set_title(f"{config.display_name}", fontsize=11, fontweight='bold')
        ax.set_xlabel("")
        ax.set_ylabel("")
        ax.legend(fontsize=7, loc='upper right')
        ax.grid(True, alpha=0.3)

        if config.x_range:
            ax.set_xlim(config.x_range)

    fig.suptitle('Análisis de 9 Distribuciones de Probabilidad (n=10,000)',
                 fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close(fig)

    print(f"  Gráfico resumen guardado: {output_path}")
    return fig
