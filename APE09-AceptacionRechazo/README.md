# APE 09: Aceptación-rechazo de Von Neumann

Implementación de la guía 009 en Python y Java. Se usa f(x) = 2x en [0,1], propuesta g(x) = 1 y M = 2. Se incluye la actividad complementaria de la página 2: f(x) = 3x² y M = 3 con la misma propuesta uniforme.

## Ejecución

Requisitos: Python 3.10 o superior y JDK 17 o superior, con `python3`, `java` y `javac` en PATH. Desde esta carpeta, en una terminal Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B src/python/main.py
mkdir -p build
javac -encoding UTF-8 -d build src/java/Modelo.java src/java/Main.java
java -cp build Main
python -B src/python/graficas.py
```

La ejecución reemplaza las evidencias. Las gráficas se guardan en `graficas/`; no requieren escritorio ni ventanas. Ejecuta Java desde la raíz de esta práctica para que sus resultados se guarden en `results/`.

Python también se presenta en `practica.ipynb`, con las salidas e imágenes de la ejecución; se puede abrir en Jupyter o VS Code desde esta carpeta, seleccionando el entorno con NumPy y Matplotlib. El notebook necesita los archivos del proyecto para ejecutarse de nuevo. Jupyter o la extensión de notebooks de VS Code se instalan por separado si se desea usar ese formato; no hacen falta para ejecutar los archivos `.py`.

## Procedimiento y evidencias

Para cada N = 1000, 5000 y 10000 se generan exactamente N pares (X,U) uniformes. Se calcula R = f(X)/(M g(X)); se acepta X si U ≤ R. Se cuentan aceptados y rechazados y se calcula E = 100 * aceptados/N. Se generan N candidatos, no N aceptados.

| Requisito | Evidencia |
|---|---|
| Algoritmo principal f(x) = 2x, R = X | `src/python/modelo.py`, `src/java/Modelo.java` |
| Tres tamaños; aceptados, rechazados y eficiencia frente al 50 % | `results/*_eficiencia.csv`, `results/*_ejecucion.txt`; tabla siguiente |
| Mostrar valores aceptados y rechazados | Primera fila de `graficas/*_2x.png` |
| Curva de densidad e histograma de aceptados | Segunda fila de `graficas/*_2x.png` |
| Actividad complementaria f(x) = 3x², R = X² | Mismos modelos; filas `3x2` y `graficas/*_3x2.png` |
| Preguntas de control | Ocho respuestas al final de este documento |

Cada CSV `results/{lenguaje}_{distribucion}_{N}.csv` conserva todos los candidatos X, U, R y la decisión (1 aceptado, 0 rechazado). Los aceptados se recuperan filtrando esa última columna. Las gráficas utilizan todos los candidatos de cada corrida y los histogramas se normalizan como densidad para compararlos con f(x). En los diagramas de puntos se grafica U frente a X y la curva R; en los histogramas se grafica la densidad f(x).

Los modelos contienen los cálculos; `main.py` y `Main.java` coordinan y guardan; `graficas.py` dibuja los datos de cada lenguaje. NumPy y Matplotlib bastan para las operaciones requeridas: la lista de herramientas menciona SciPy, pero el procedimiento no exige una función de esa biblioteca ni pruebas adicionales.

## Decisiones de implementación

La guía fija los tres N, las dos densidades, g y M. No fija semilla ni generador: se eligió semilla 2026; Python usa `numpy.random.default_rng` y Java `java.util.Random`. Por ello, sus secuencias difieren aunque tengan la misma semilla. Se reinicia la semilla en cada configuración: las muestras de mayor N contienen las anteriores y no son réplicas independientes. Se eligieron 30 barras por histograma.

Se mantiene la propuesta uniforme de la guía; no se añaden otras distribuciones propuestas. Su efecto en el rendimiento se analiza matemáticamente en las respuestas: una envolvente menos ajustada exige mayor M y reduce 1/M.

## Resultados de la ejecución

La diferencia está expresada en puntos porcentuales (experimental menos teórica).

| Lenguaje | f(x) | N | Aceptados | Rechazados | Eficiencia % | Teórica % | Diferencia pp |
|---|---|---:|---:|---:|---:|---:|---:|
| Python | 2x | 1000 | 515 | 485 | 51.50 | 50.00 | 1.50 |
| Python | 2x | 5000 | 2522 | 2478 | 50.44 | 50.00 | 0.44 |
| Python | 2x | 10000 | 5076 | 4924 | 50.76 | 50.00 | 0.76 |
| Java | 2x | 1000 | 480 | 520 | 48.00 | 50.00 | -2.00 |
| Java | 2x | 5000 | 2446 | 2554 | 48.92 | 50.00 | -1.08 |
| Java | 2x | 10000 | 4879 | 5121 | 48.79 | 50.00 | -1.21 |
| Python | 3x² | 1000 | 347 | 653 | 34.70 | 33.333333 | 1.366667 |
| Python | 3x² | 5000 | 1705 | 3295 | 34.10 | 33.333333 | 0.766667 |
| Python | 3x² | 10000 | 3402 | 6598 | 34.02 | 33.333333 | 0.686667 |
| Java | 3x² | 1000 | 325 | 675 | 32.50 | 33.333333 | -0.833333 |
| Java | 3x² | 5000 | 1608 | 3392 | 32.16 | 33.333333 | -1.173333 |
| Java | 3x² | 10000 | 3258 | 6742 | 32.58 | 33.333333 | -0.753333 |

Las eficiencias fluctúan alrededor del 50 % y del 33.333333 %, respectivamente. El error observado no disminuye necesariamente en cada aumento de N: por ejemplo, en Python para 2x pasa de 0.44 a 0.76 puntos porcentuales entre 5000 y 10000. La complementaria acepta una proporción menor al requerir M = 3. Los histogramas se concentran hacia x = 1, donde ambas densidades son mayores.

![Python, actividad principal](graficas/python_2x.png)
![Java, actividad principal](graficas/java_2x.png)
![Python, complementaria](graficas/python_3x2.png)
![Java, complementaria](graficas/java_3x2.png)

## Preguntas de control

1. **¿Cuál es el fundamento matemático?** Si f y g son densidades normalizadas y f(x) ≤ M g(x) en todo el soporte de f, al proponer X con densidad g y aceptar con probabilidad f(X)/(M g(X)), la densidad de los valores aceptados es f. La probabilidad total de aceptación es la integral de f/M, es decir, 1/M.
2. **¿Por qué es necesaria M?** Garantiza que el cociente de aceptación esté entre 0 y 1. Debe cubrir el máximo de f/g: aquí 2 para 2x y 3 para 3x². Un M inferior puede invalidar el método.
3. **¿Qué representa U?** Es una uniforme independiente del candidato X que permite realizar una decisión aleatoria con probabilidad R. Se acepta si U ≤ R.
4. **¿Por qué se rechazan candidatos?** La propuesta g no coincide con la distribución objetivo. Los rechazos ajustan la frecuencia de los candidatos para que los conservados sigan f; no representan errores de cálculo.
5. **¿Qué relación existe entre M y eficiencia?** Con densidades normalizadas, la eficiencia teórica es 100/M %. Al aumentar M disminuye la proporción aceptada y se necesitan más candidatos por valor conservado.
6. **¿Qué pasa si la propuesta es muy diferente?** Puede requerir una envolvente M grande y producir muchos rechazos. Además, g debe ser positiva donde f sea positiva; de lo contrario no se puede generar toda la distribución objetivo con esta propuesta.
7. **¿Qué sucede con la precisión al aumentar las muestras?** Las fluctuaciones típicas de la proporción aceptada disminuyen a escala 1/√N y se dispone de más aceptados para aproximar f. Una corrida concreta no garantiza una disminución monótona del error.
8. **¿Cuándo conviene frente a transformada inversa?** Cuando la inversa de la acumulada es difícil de obtener o evaluar, pero f puede evaluarse y existe una propuesta fácil de generar con una envolvente válida y ajustada.

## Verificación

Se ejecutaron ambos lenguajes en Windows y se generaron las imágenes desde los CSV. Se comprobaron las decisiones individuales, conteos, eficiencia y reproducción, según `results/verificacion.txt`. Los comandos anteriores están preparados para Linux; no se afirma haber ejecutado la práctica en ese sistema. No se agregan pruebas de bondad de ajuste ni experimentos con propuestas distintos de los indicados. El desarrollo contó con asistencia de IA y las evidencias se obtuvieron ejecutando los programas.

Fuente: `ape_guia simulacion semana 9 (1).pdf`, guía 009, cinco páginas, suministrada por el usuario.
