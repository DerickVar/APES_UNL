"""Motor: genera ensayos, cuenta resultados y mide las corridas."""
import statistics  # Calcula la mediana de los tiempos.
import time  # Reloj de alta resolucion para medir el bucle.

from modelo import MODULO, MODELOS, calcular_estadisticas, siguiente_estado


def muestra_puntos_pi(semilla, cantidad=1000):
    """Puntos de la secuencia real para la imagen; fuera de la medicion de tiempos."""
    if not 1 <= semilla < MODULO or cantidad < 1:
        raise ValueError('Semilla o cantidad de puntos invalida.')
    # Regenera solo la muestra que se dibujara, sin guardarla durante las corridas cronometradas.
    estado = semilla
    puntos = []
    for _ in range(cantidad):
        estado = siguiente_estado(estado)
        x = estado/MODULO  # Normalizar convierte el entero en una coordenada entre 0 y 1.
        estado = siguiente_estado(estado)
        y = estado/MODULO
        # Cada tupla conserva coordenadas y pertenencia para colorear los puntos de la imagen.
        puntos.append((x, y, x*x+y*y <= 1.0))
    return puntos


def simular(modelo, n, semilla):
    # Valida las entradas incluso cuando el motor se usa directamente, sin pasar por main.
    if modelo not in MODELOS or n < 1 or not 1 <= semilla < MODULO:
        raise ValueError('Modelo, cantidad de ensayos o semilla invalidos.')
    estado = semilla  # Reinicia la secuencia en cada llamada para poder reproducirla.
    conteos = [0]*6  # Una posicion inicialmente en cero por cada categoria.
    dentro = 0  # Contador utilizado unicamente en la estimacion de pi.
    # Se empieza a medir despues de inicializar los contadores.
    inicio = time.perf_counter_ns()
    if modelo == 'abstracto_1_6':
        for _ in range(n):
            estado = siguiente_estado(estado)
            # MODULO-1 es divisible entre 6: no agrega sesgo de mapeo.
            # El indice va de 0 a 5; += 1 cuenta una aparicion de esa categoria.
            conteos[(estado-1) % 6] += 1
    else:
        for _ in range(n):
            # Cada punto usa dos estados sucesivos: uno para x y otro para y.
            estado = siguiente_estado(estado)
            x = estado/MODULO
            estado = siguiente_estado(estado)
            y = estado/MODULO
            # Pertenencia al cuarto de circulo de radio 1 situado en el cuadrado [0,1] x [0,1].
            if x*x + y*y <= 1.0:
                dentro += 1
    # Diferencia de relojes en nanosegundos / un millon = milisegundos del bucle.
    milisegundos = (time.perf_counter_ns()-inicio)/1e6
    # Devuelve varios datos juntos: conteos, puntos dentro, estado final y tiempo.
    return conteos, dentro, estado, milisegundos


def ejecutar_experimento(modelo, n, semilla, repeticiones):
    if repeticiones < 1:
        raise ValueError('Se necesita al menos una repeticion.')
    simular(modelo, n, semilla)  # Calentamiento no incluido en la mediana.
    # Repite la MISMA semilla para medir tiempos; no son muestras independientes.
    corridas = [simular(modelo, n, semilla) for _ in range(repeticiones)]
    conteos, dentro, estado, _ = corridas[0]
    # [:3] toma conteos, puntos dentro y estado; excluye el tiempo, que si puede variar.
    if any(corrida[:3] != corridas[0][:3] for corrida in corridas):
        raise RuntimeError('Los resultados no son reproducibles.')
    tiempos = [corrida[3] for corrida in corridas]
    resultado = {'model': modelo, 'n': n, 'seed': semilla}
    # Solicita las formulas al modelo fuera del bucle medido y las incorpora al resultado.
    resultado.update(calcular_estadisticas(modelo, n, conteos, dentro))
    resultado.update({
        'median_ms': statistics.median(tiempos),  # Tiempo central; reduce el efecto de valores extremos.
        'min_ms': min(tiempos),
        'max_ms': max(tiempos),
        'repetitions': repeticiones,
        'final_state': estado,
    })
    # enumerate recorre indice y valor; +1 da nombres de categoria de 1 a 6 en el CSV.
    resultado.update({f'count_{i+1}': valor for i, valor in enumerate(conteos)})
    return resultado
