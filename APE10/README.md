# Simulador de Distribuciones de Probabilidad

**Práctica 10 - Análisis y Generación Computacional de Distribuciones de Probabilidad**\
UNL - Ingeniería en Computación - Ciclo 5 - Simulación\
Docente: Ing. José Guamán

---

## 📋 Descripción del Problema y Propósito

Este proyecto implementa un simulador completo para el análisis y generación computacional de **9 distribuciones de probabilidad** fundamentales en simulación de sistemas. El objetivo es:

1. **Generar muestras aleatorias** (n=10,000) para cada distribución usando semilla fija para reproducibilidad
2. **Calcular medidas estadísticas** experimentales (media, varianza, desviación estándar) y compararlas con valores teóricos
3. **Visualizar gráficamente** el comportamiento mediante histogramas normalizados superpuestos a las curvas teóricas (PDF/PMF)
4. **Identificar aplicaciones reales** en computación para cada distribución

### Distribuciones Implementadas

| # | Distribución | Tipo | Aplicación Principal en Computación |
|---|-------------|------|--------------------------------------|
| 1 | **Uniforme** | Continua | Balanceo de carga, funciones hash |
| 2 | **Beta** | Continua | Uso de CPU/memoria (porcentajes), priors bayesianos |
| 3 | **Erlang** | Continua | Tiempos de servicio en colas (etapas en serie) |
| 4 | **Triangular** | Continua | Estimación de tareas (3 puntos: optimista, probable, pesimista) |
| 5 | **Exponencial** | Continua | Llegadas a servidores, fallos de hardware, intervalos de red |
| 6 | **Gamma** | Continua | Consumo agregado de recursos, tráfico de red |
| 7 | **Poisson** | Discreta | Solicitudes/minuto a API, errores en transmisión, bugs/día |
| 8 | **Johnson SU** | Continua | Latencias con colas pesadas, datos no normales en monitoreo |
| 9 | **Normal** | Continua | Tiempos de respuesta, errores de medición, benchmarks |

---

## 🛠️ Tecnologías, Librerías y Versiones

| Librería | Versión Mínima | Propósito |
|----------|---------------|-----------|
| **Python** | 3.10+ | Lenguaje principal |
| **NumPy** | 1.24.0 | Generación de muestras, operaciones matemáticas |
| **SciPy** | 1.10.0 | Distribuciones estadísticas, parámetros teóricos |
| **Matplotlib** | 3.7.0 | Histogramas, curvas teóricas, visualización |
| **Pandas** | 2.0.0 | Organización y exportación de resultados (CSV) |

---

## 🚀 Instrucciones de Instalación y Ejecución

### 1. Clonar y preparar entorno

Desde Linux o macOS:

```bash
git clone https://github.com/DerickVar/APES_UNL.git
cd APES_UNL/APE10
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Si recibiste el ZIP, descomprímelo y entra a la carpeta `APE10`; comienza desde la creación del entorno virtual. Cada equipo debe crear su propio entorno.

En Windows, desde la carpeta `APE10`, la preparación equivalente es:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Para ejecutar en Windows sin activar el entorno, sustituye `python` en los comandos siguientes por `.\.venv\Scripts\python.exe`.

### 2. Ejecutar el simulador

#### Modo Interactivo (CLI con menús) - **Recomendado para exposición**
```bash
python main.py
```
Presenta un menú para:
- Ejecutar simulación completa
- Ver tabla comparativa teórico vs experimental
- Generar 9 gráficos individuales (PNG)
- Generar gráfico resumen 3x3 (PNG)
- Consultar detalles de cada distribución

#### Modo Automático (Headless)
```bash
# Genera todo: simulación + tabla + 9 gráficos + resumen 3x3 + CSV
python main.py --headless --output ./resultados

# Solo cálculos y tabla (sin gráficos)
python main.py --headless --no-plots

# Directorio de salida personalizado
python main.py --headless --output ./resultados

# Cambiar la semilla (funciona también en el modo interactivo)
python main.py --headless --seed 43 --output ./resultados
```

Las evidencias incluidas en `resultados/` usan la semilla 42. Repetir una semilla reproduce los valores estadísticos; cambiarla genera otra muestra. Las gráficas del modo automático se guardan en PNG, sin abrir ventanas. La opción `--output` se utiliza en el modo automático; las opciones de gráficas del menú guardan sus archivos en `APE10/resultados`, crean la carpeta si falta y reemplazan las imágenes anteriores con el mismo nombre.

### 3. Resultados generados

| Archivo | Descripción |
|---------|-------------|
| `dist_uniform.png` ... `dist_normal.png` | 9 gráficos individuales por distribución |
| `summary_all_distributions.png` | Gráfico resumen 3x3 con todas las distribuciones |
| `results_comparison.csv` | Tabla comparativa en formato CSV para análisis externo |

---

## 📁 Estructura del Proyecto (Arquitectura MVC)

```
APE10/
├── main.py                     # Punto de entrada (CLI + headless)
├── requirements.txt            # Dependencias mínimas
├── README.md                   # Este archivo
│
├── model/                      # MODELO: Datos y lógica de negocio
│   ├── __init__.py
│   ├── parameters.py           # Configuración de 9 distribuciones (parámetros documentados)
│   ├── distributions.py        # Generación de muestras (DistributionSampler)
│   └── statistics.py           # Cálculos estadísticos + tabla comparativa
│
├── view/                       # VISTA: Interfaz y visualización
│   ├── __init__.py
│   ├── plots.py                # Gráficos con Matplotlib (DistributionPlotter)
│   └── cli.py                  # Interfaz de línea de comandos interactiva
│
└── controller/                 # CONTROLADOR: Coordinación
    ├── __init__.py
    ├── simulation_controller.py # Orquesta simulación completa
    └── comparison.py           # Análisis de precisión, reporte, export CSV
```

### Patrones de Diseño Aplicados

1. **MVC (Model-View-Controller)**: Separación clara de responsabilidades
2. **Factory Pattern**: `DistributionSampler` crea muestras según configuración
3. **Strategy Pattern**: Cada distribución define su propia generación y PDF/PMF
4. **Dataclasses**: `DistributionConfig` para configuración tipada
5. **Single Responsibility**: Cada módulo tiene una única responsabilidad

---

## 🤖 Declaración de Uso de Inteligencia Artificial

> **Herramienta utilizada:** Nemotron 3 Ultra (NVIDIA) via OpenRouter\
> **Alcance:** Generación completa de la arquitectura de código, implementación de todos los módulos (model, view, controller), patrones de diseño MVC, documentación técnica, y este README.\
> **Prompts principales utilizados:**
>
> 1. *"Genera una arquitectura MVC en Python para simular 9 distribuciones de probabilidad (Uniforme, Beta, Erlang, Triangular, Exponencial, Gamma, Poisson, Johnson, Normal) con 10,000 muestras cada una, cálculo de estadísticas teóricas vs experimentales, gráficos con histogramas y curvas teóricas, y una CLI interactiva. Seguir patrones de diseño, código modular, simple para estudiantes."*
>
> 2. *"Implementa el modelo con parámetros documentados y justificados para cada distribución, incluyendo aplicaciones en computación. Usa semilla fija 42 para reproducibilidad."*
>
> 3. *"Crea la vista con gráficos Matplotlib: histogramas normalizados + PDF/PMF teórica + líneas de media experimental y teórica. Incluye gráfico resumen 3x3."*
>
> 4. *"Desarrolla controlador que coordine modelo y vista, modo headless para automatización, y analizador de resultados con reporte de interpretación y exportación CSV."*
>
> 5. *"Genera requirements.txt y README.md completo con estructura de carpetas, instrucciones de instalación, declaración de IA, y cumplimiento de normas de la asignatura (sin espacios en nombres, sin .venv, etc.)."*
>
> **Nota:** El código fue revisado, adaptado y validado por el equipo estudiantil para asegurar comprensión completa y cumplimiento de requisitos académicos.

---

## 📊 Resultados Esperados (Resumen)

Al ejecutar `python main.py --headless` se obtiene:

1. **Tabla comparativa** en consola con 9 filas × 9 columnas (Media/Var/Std: Teórico, Experimental, Error%)
2. **9 gráficos PNG** individuales con histograma + curva teórica + medias
3. **1 gráfico PNG** resumen 3x3 para presentación
4. **1 archivo CSV** con todos los datos para análisis en Excel/Pandas
5. **Reporte de interpretación** con precisión global, mejores/peores distribuciones, y efecto del tamaño de muestra

### Resultados incluidos (semilla 42):

```
==============================================================================================
TABLA COMPARATIVA: VALORES TEÓRICOS vs EXPERIMENTALES (n=10,000)
==============================================================================================
Distribución     Media Teo.   Media Exp.   Error %    Var Teo.    Var Exp.    Error %    Std Teo.   Std Exp.   Error %
----------------------------------------------------------------------------------------------
Uniforme             5.0000     4.9712     0.58%      8.3333     8.3063     0.32%      2.8868     2.8821     0.16%
Beta                 0.2857     0.2846     0.39%      0.0255     0.0258     1.14%      0.1597     0.1606     0.57%
Erlang               2.0000     1.9980     0.10%      1.3333     1.3367     0.25%      1.1547     1.1562     0.13%
Triangular           6.3333     6.3574     0.38%      4.3889     4.3667     0.51%      2.0950     2.0897     0.25%
Exponencial          1.2500     1.2460     0.32%      1.5625     1.6038     2.65%      1.2500     1.2664     1.31%
Gamma                5.0000     4.9762     0.48%     10.0000    10.0797     0.80%      3.1623     3.1749     0.40%
Poisson              4.0000     4.0075     0.19%      4.0000     3.9054     2.36%      2.0000     1.9762     1.19%
Johnson SU          -0.8591    -0.8281     3.61%      4.4628     4.1139     7.82%      2.1125     2.0283     3.99%
Normal              10.0000    10.0711     0.71%      6.2500     6.2387     0.18%      2.5000     2.4977     0.09%
==============================================================================================
```

---

## ✅ Organización del proyecto

- ✅ **Separación de responsabilidades**: MVC con carpetas `model/`, `view/`, `controller/`
- ✅ **Arquitectura modular**: No es un script monolítico (9+ archivos Python)
- ✅ **Entorno virtual**: Cada equipo crea su `.venv`; no se distribuye en el ZIP ni se sube a Git
- ✅ **requirements.txt**: Lista de dependencias mínimas para instalar con pip
- ✅ **Nombres sin espacios**: Carpeta `APE10` y módulos Python con nombres separados por guion bajo
- ✅ **README.md completo**: Descripción, tecnologías, instrucciones, estructura, declaración IA
- ✅ **Datos sintéticos**: Muestras generadas estocásticamente (semilla fija 42)
- ✅ **Frontend simple**: CLI interactiva para exposición en clase
- ✅ **Código documentado**: Docstrings en todas las clases y métodos públicos

---

## 👥 Autores

Estudiantes de Ingeniería en Computación - Paralelo A - Ciclo 5\
Universidad Nacional de Loja (UNL)\
Asignatura: Simulación - Docente: Ing. José Guamán

---

## 📄 Licencia

Uso académico exclusivamente para la asignatura de Simulación (Ciclo 5 - UNL).
