# Practica de Monte Carlo

Implementaciones por consola, sin interfaz grafica:

- src/python/modelo.py y src/java/model/ModeloMonteCarlo.java: formulas matematicas y estadisticas.
- src/python/motor.py y src/java/simulation/MotorMonteCarlo.java: ensayos, conteos y tiempos.
- src/python/main.py y src/java/Main.java: parametros, coordinacion y salida de resultados.
- results/python.csv y results/java.csv: resultados para comparar.
- results/comparacion.csv: tabla conjunta con estimaciones, errores, tiempos, IC 95%, chi-cuadrado y p-valores de ambos lenguajes.
- src/python/comparacion.py: une los resultados y muestra las tablas en consola.
- src/python/graficas.py: dibuja las imagenes, separado de las formulas y del motor.
- graficas/montecarlo.png: puntos reales para pi y frecuencias del modelo de seis categorias.
- graficas/comparacion.png: estimaciones con IC 95%, errores y tiempos segun N.
- graficas/tablas_comparativas.png: tablas de ambos modelos y prueba chi-cuadrado.
- run.ps1: ejecucion de ambos programas.

Para ejecutar desde PowerShell dentro de esta carpeta:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

Requisitos: Python 3.10 o superior y JDK 17 o superior. Java y javac deben estar disponibles en PATH. Las carpetas .venv, tools/java y build son locales y no se incluyen en Git.

Despues de descargar o clonar el repositorio, entra a APE07-MonteCarlo y prepara Python:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install matplotlib
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

Para ejecutar cada lenguaje por separado, desde esta carpeta y con Python y el JDK disponibles:

```powershell
.\.venv\Scripts\python.exe -B src/python/main.py
New-Item -ItemType Directory -Force -Path build
javac -encoding UTF-8 -d build src/java/Main.java src/java/model/ModeloMonteCarlo.java src/java/simulation/MotorMonteCarlo.java
java -cp build Main
.\.venv\Scripts\python.exe -B src/python/comparacion.py
```

Las graficas requieren Matplotlib (`python -m pip install matplotlib`). run.ps1 actualiza primero las corridas de ambos lenguajes y despues la tabla y las imagenes. Para regenerar solo tablas e imagenes con los CSV existentes: `python -B src/python/comparacion.py`.

El modelo elegido estima un evento de probabilidad 1/6: estimacion = conteo de categoria 1 / N. El error absoluto es la diferencia absoluta con 1/6. Para chi-cuadrado se comparan las seis frecuencias observadas con N/6: chi2 = suma((observado-esperado)^2/esperado). Con 5 grados de libertad y alfa 0,05, se rechaza la distribucion uniforme si chi2 > 11,070498. No rechazarla no demuestra independencia.

Se conserva tambien el ejercicio de pi de la guia: pi estimado = 4 * puntos dentro del cuarto de circulo / N.

Los CSV identifican el ejercicio con model, el tamano con n, la estimacion con estimate, el error con abs_error y el tiempo con median_ms. chi2 y count_1 a count_6 corresponden al modelo de seis categorias; no se utilizan en las filas de pi. Los tiempos son medianas de cinco corridas del bucle, tras un calentamiento.

La imagen de puntos muestra los primeros 1.000 puntos de la secuencia, no un millon de puntos. Las estimaciones de ambos lenguajes se superponen al coincidir. La linea 1/raiz(N) representa la escala teorica de incertidumbre, no una garantia de que el error observado disminuya en cada corrida. Los tiempos excluyen el dibujo de las graficas.

Chi-cuadrado usa 5 grados de libertad, alfa 0,05 y probabilidades teoricas 1/6 sin parametros estimados. Sus cuatro pruebas son exploratorias con muestras anidadas; no constituyen una prueba conjunta de nivel 5%. Metodo de referencia: [NIST, Chi-Square Goodness-of-Fit Test](https://itl.nist.gov/div898/handbook/eda/section3/eda35f.htm).
