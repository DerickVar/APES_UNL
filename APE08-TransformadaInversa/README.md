# APE 08: Transformada Inversa

Desarrollo de las cinco actividades de la guía 008 de Simulación, páginas 3 a 5. Python y Java implementan la generación uniforme, la transformación y las estadísticas. Python dibuja las muestras reales de cada lenguaje mediante Matplotlib.

## Ejecución

Requisitos: Python 3.10 o superior y JDK 17 o superior, con `python3`, `java` y `javac` disponibles en PATH. Desde esta carpeta, en una terminal Linux:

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

La ejecución reemplaza las muestras, tablas e imágenes de esta carpeta. Las gráficas se guardan en `graficas/`; no requieren escritorio ni ventanas. Ejecuta Java desde la raíz de esta práctica para que sus resultados se guarden en `results/`.

## Actividades y evidencias

| Actividad de la guía | Implementación y evidencia |
|---|---|
| 1. Generar 10 000 uniformes, calcular media y varianza, mostrar histograma | `modelo.py`, `Modelo.java`; `results/*_ejecucion.txt`; `graficas/*_uniformes.png` |
| 2. Transformar con λ = 0.5, verificar λ > 0, mostrar diez valores y cantidad | `transformar` en ambos modelos; `results/*_ejecucion.txt` |
| 3. Histograma exponencial y densidad teórica, título, ejes y leyenda | `graficas/*_exponencial.png` |
| 4. Medidas experimentales, teóricas y errores porcentuales | `results/*_estadisticas.csv` y salida de consola |
| 5. Repetir con λ = 0.5, 1.0, 2.0 y comparar | Tabla siguiente; `graficas/*_tasas.png` |

Los CSV `results/python_muestras.csv` y `results/java_muestras.csv` conservan las 10 000 filas, con U y sus tres transformaciones. `src/python/main.py` y `src/java/Main.java` coordinan; los archivos de modelo contienen las fórmulas y `src/python/graficas.py` dibuja. No se utiliza el generador exponencial directo.

## Método y decisiones de implementación

Se usa X = -ln(1-U)/λ, evaluada con `log1p(-U)` para estabilidad numérica. Se comprueba U en (0,1) y λ positivo y finito. La media teórica es 1/λ y la varianza teórica es 1/λ². El error porcentual es `100 * abs(experimental - teorico) / teorico`.

La guía fija N y las tres tasas; no fija semilla, generador, número de barras ni convención de varianza. Se eligieron semilla 2026, 30 barras para uniformes, 50 para exponenciales y varianza descriptiva con divisor N. Python usa `numpy.random.default_rng` y Java `java.util.Random`: la misma semilla no produce la misma secuencia entre estos generadores. No se exige igualdad de muestras entre lenguajes. Dentro de cada lenguaje se reutiliza el mismo vector U para las tres tasas, como indica el procedimiento.

## Resultados de la ejecución

| Lenguaje | Media U | Varianza U |
|---|---:|---:|
| Python | 0.5053711173 | 0.0830511703 |
| Java | 0.5002558155 | 0.0825446398 |

| Lenguaje | λ | Media teórica | Media experimental | Varianza teórica | Varianza experimental | Error media % | Error varianza % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Python | 0.5 | 2.00 | 2.0404858807 | 4.00 | 4.1657913302 | 2.024294 | 4.144783 |
| Python | 1.0 | 1.00 | 1.0202429404 | 1.00 | 1.0414478325 | 2.024294 | 4.144783 |
| Python | 2.0 | 0.50 | 0.5101214702 | 0.25 | 0.2603619581 | 2.024294 | 4.144783 |
| Java | 0.5 | 2.00 | 1.9959126213 | 4.00 | 4.0061496465 | 0.204369 | 0.153741 |
| Java | 1.0 | 1.00 | 0.9979563107 | 1.00 | 1.0015374116 | 0.204369 | 0.153741 |
| Java | 2.0 | 0.50 | 0.4989781553 | 0.25 | 0.2503843529 | 0.204369 | 0.153741 |

Los valores completos y los primeros diez exponenciales están en `results/`. Al aumentar λ disminuyen la media y la varianza. Los errores relativos coinciden entre tasas dentro de cada lenguaje porque se transforma el mismo U y solo cambia la escala; no son tres muestras independientes. Las diferencias con la teoría corresponden a estas muestras finitas y no prueban por sí solas la calidad del generador.

![Uniformes Python](graficas/python_uniformes.png)
![Exponencial Python](graficas/python_exponencial.png)
![Cambio de tasas Python](graficas/python_tasas.png)
![Uniformes Java](graficas/java_uniformes.png)
![Exponencial Java](graficas/java_exponencial.png)
![Cambio de tasas Java](graficas/java_tasas.png)

## Preguntas de control

1. **¿Por qué generar primero uniformes?** La transformada inversa toma probabilidades uniformemente distribuidas en (0,1) y las convierte en cuantiles de la distribución objetivo. Si U no es uniforme, esa construcción no garantiza la distribución deseada.
2. **¿Qué relación existe entre la acumulada y su inversa?** F(x) asigna a x una probabilidad acumulada; F⁻¹(u) devuelve el cuantil asociado a u. Para la exponencial continua y estrictamente creciente, F(F⁻¹(u)) = u.
3. **¿Por qué la exponencial concentra valores cerca de cero?** Su densidad λ exp(-λx) es máxima en cero y decrece al aumentar x; los intervalos de igual longitud cercanos a cero tienen mayor probabilidad.
4. **¿Qué ocurre al aumentar λ?** La media 1/λ y la varianza 1/λ² disminuyen; los tiempos se concentran en valores menores.
5. **¿Por qué difieren las medidas experimentales y teóricas?** Una muestra finita fluctúa aleatoriamente. Las medidas teóricas describen la distribución completa, mientras las experimentales resumen los datos generados.
6. **¿Qué ventajas tiene frente a la generación directa?** Permite construir explícitamente variables desde uniformes cuando la inversa es conocida y examinar su relación matemática. Las funciones de una biblioteca pueden ser más rápidas o usar otros algoritmos; la transformada inversa no siempre es la opción más eficiente.
7. **¿En qué situaciones reales se usa la exponencial?** En tiempos entre llegadas o fallas bajo el supuesto de eventos independientes con tasa constante, por ejemplo solicitudes a un servicio modeladas como un proceso de Poisson. Su uso debe justificarse con los supuestos del sistema.

## Verificación

Se ejecutaron Python y Java en Windows y se generaron las imágenes con sus CSV. Las comprobaciones de fórmulas, estadísticas y reproducción se documentan en `results/verificacion.txt`. Los comandos anteriores están preparados para Linux; no se afirma haber ejecutado la práctica en ese sistema. No se incluyen pruebas estadísticas adicionales a las actividades de la guía. El desarrollo contó con asistencia de IA y las evidencias corresponden a ejecuciones de los programas.

Fuente: `ape_guia simulacion semana 8 (Repaired) (1).pdf`, guía 008, seis páginas, suministrada por el usuario.
