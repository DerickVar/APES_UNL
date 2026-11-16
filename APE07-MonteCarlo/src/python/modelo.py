"""Formulas del generador, estimadores y estadisticas. No ejecuta simulaciones."""
import math

# Constantes de la recurrencia: ambos lenguajes deben utilizar los mismos valores.
MODULO = 2147483647
MULTIPLICADOR = 48271
MODELOS = ('abstracto_1_6', 'pi')
# Prueba de seis categorias equiprobables: 6-1 = 5 grados de libertad.
ALFA_CHI2 = 0.05
CRITICO_CHI2_5 = 11.070497693516351


def siguiente_estado(estado):
    # % obtiene el resto de la division y mantiene el estado dentro del modulo.
    return MULTIPLICADOR * estado % MODULO


def p_valor_chi2_5(estadistico):
    """Cola superior chi-cuadrado con 5 grados de libertad: Q(5/2, x/2)."""
    # El estadistico es una suma de cantidades no negativas: no admite negativos ni infinitos.
    # La funcion calcula el p-valor para comparar luego con alfa; no es la probabilidad de H0.
    if not math.isfinite(estadistico) or estadistico < 0:
        raise ValueError('Chi-cuadrado debe ser finito y no negativo.')
    t = estadistico/2
    if t == 0:
        # Sin discrepancia observada, la cola superior tiene probabilidad 1.
        return 1.0
    # Forma logaritmica para evitar desbordamientos con valores grandes.
    raiz = math.sqrt(t)
    termino1 = math.exp(-t + math.log(2/math.sqrt(math.pi)) + 0.5*math.log(t))
    termino2 = math.exp(-t + math.log(4/(3*math.sqrt(math.pi))) + 1.5*math.log(t))
    # erfc y los dos terminos evalúan la cola con gl=5 sin necesitar SciPy.
    # min limita pequenos errores de redondeo que pudieran superar 1.
    return min(1.0, math.erfc(raiz) + termino1 + termino2)


def calcular_estadisticas(modelo, n, conteos, dentro):
    # Entradas: identificador del modelo, N ensayos, seis conteos y puntos dentro del circulo.
    if modelo == 'abstracto_1_6':
        teorico = 1/6
        proporcion = conteos[0]/n  # El indice cero representa la categoria 1: evento A.
        escala = 1
        esperado = n/6  # Frecuencia teorica esperada de CADA una de las seis categorias.
        # Bondad de ajuste: suma de las discrepancias cuadradas divididas entre lo esperado.
        chi2 = sum((observado-esperado)**2/esperado for observado in conteos)
    elif modelo == 'pi':
        teorico = math.pi
        proporcion = dentro/n
        escala = 4  # El cuarto de circulo ocupa pi/4 del cuadrado: despejamos pi multiplicando por 4.
        chi2 = ''  # Esta prueba de seis categorias no corresponde al ejercicio de pi.
    else:
        raise ValueError(f'Modelo desconocido: {modelo}')
    # La misma expresion sirve para la probabilidad (escala 1) y para pi (escala 4).
    estimacion = escala*proporcion
    # Error estandar e intervalo NORMAL aproximado del 95%, bajo el modelo de independencia.
    error_estandar = escala*math.sqrt(proporcion*(1-proporcion)/n)
    margen = 1.959963984540054*error_estandar
    # El diccionario permite acceder a cada resultado por nombre y escribirlo en el CSV.
    return {
        'estimate': estimacion,
        'theory': teorico,
        'abs_error': abs(estimacion-teorico),  # Distancia al valor exacto, siempre no negativa.
        'se': error_estandar,
        'ci_low': estimacion-margen,
        'ci_high': estimacion+margen,
        'chi2': chi2,
    }
