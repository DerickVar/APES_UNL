"""Une los CSV de ambos lenguajes, muestra tablas y solicita las graficas."""
import csv
import math
from pathlib import Path

from modelo import ALFA_CHI2, p_valor_chi2_5

# Sube desde src/python hasta la raiz: las rutas funcionan aunque cambie la carpeta de la terminal.
RAIZ = Path(__file__).resolve().parents[2]


def leer_resultados(ruta):
    # DictReader lee cada fila como diccionario: nombre de columna -> texto del CSV.
    with ruta.open(encoding='utf-8') as archivo:
        filas = list(csv.DictReader(archivo))
    datos = {}
    for fila in filas:
        # Modelo y N identifican una configuracion. No se emparejan filas solo por su posicion.
        clave = (fila['model'], int(fila['n']))
        if clave in datos:
            raise ValueError(f'Configuracion duplicada en {ruta.name}: {clave}')
        datos[clave] = fila
    if not datos:
        raise ValueError(f'{ruta.name} no contiene resultados.')
    return datos


def comparar(python, java):
    # Las claves deben coincidir para comparar el mismo experimento en los dos lenguajes.
    if python.keys() != java.keys():
        raise ValueError('Los dos lenguajes deben contener las mismas configuraciones.')
    comparaciones = []
    for clave, p in python.items():
        j = java[clave]
        # Cambiar semilla o repeticiones haria que las condiciones ya no fueran equivalentes.
        if any(p[campo] != j[campo] for campo in ('seed', 'repetitions')):
            raise ValueError('No se pueden comparar semillas o repeticiones diferentes.')
        fila = {'modelo': clave[0], 'N': clave[1], 'semilla': int(p['seed']),
                'valor_teorico': float(p['theory']), 'repeticiones': int(p['repetitions'])}
        # Copia las mismas medidas con sufijos _python y _java para verlas lado a lado.
        for lenguaje, datos in (('python', p), ('java', j)):
            for destino, origen in (('estimacion', 'estimate'), ('error_absoluto', 'abs_error'),
                ('error_estandar', 'se'), ('ic95_inferior', 'ci_low'), ('ic95_superior', 'ci_high'),
                ('tiempo_ms', 'median_ms')):
                fila[f'{destino}_{lenguaje}'] = float(datos[origen])
            # Un campo vacio significa "no aplica" en pi; no debe interpretarse como chi2=0.
            chi2 = float(datos['chi2']) if datos['chi2'] else ''
            fila[f'chi2_{lenguaje}'] = chi2
            # Se calcula el p-valor en Python para los estadisticos de AMBOS lenguajes.
            pvalor = p_valor_chi2_5(chi2) if chi2 != '' else ''
            fila[f'p_valor_{lenguaje}'] = pvalor
            # H0: las seis probabilidades son 1/6. Se rechaza si p-valor < 0,05.
            fila[f'decision_{lenguaje}'] = (('No rechazar H0' if pvalor >= ALFA_CHI2
                                           else 'Rechazar H0') if pvalor != '' else 'No aplica')
        # Ejemplo: una razon 10 significa que Python tardo diez veces lo medido en Java.
        # Si el reloj registra cero para Java, la razon queda vacia para evitar dividir por cero.
        fila['razon_tiempos_python_java'] = (fila['tiempo_ms_python']/fila['tiempo_ms_java']
                                           if fila['tiempo_ms_java'] > 0 else '')
        numericos = ('estimate', 'theory', 'abs_error', 'se', 'ci_low', 'ci_high', 'chi2')
        # Tolera pequenas diferencias de redondeo en decimales; no compara tiempos, pues varian.
        iguales = all((p[c] == j[c] if p[c] == '' or j[c] == '' else
            math.isclose(float(p[c]), float(j[c]), rel_tol=1e-13, abs_tol=1e-13)) for c in numericos)
        # Los conteos y el estado son enteros: estos si deben coincidir exactamente.
        enteros = ['final_state'] + [f'count_{i}' for i in range(1, 7)]
        fila['resultados_coinciden'] = iguales and all(p[c] == j[c] for c in enteros)
        comparaciones.append(fila)
    return comparaciones


def mostrar_tablas(filas):
    # Primero muestra una tabla por modelo; luego la prueba de las seis categorias.
    # Los formatos numericos solo redondean la salida de pantalla.
    for modelo in ('abstracto_1_6', 'pi'):
        print(f'\nCOMPARACION: {modelo}')
        print(f'{"N":>9} {"Estim. Python":>14} {"Estim. Java":>14} '
              f'{"Error Python":>14} {"Error Java":>14} {"Python ms":>11} {"Java ms":>10}')
        for r in filas:
            if r['modelo'] == modelo:
                print(f'{r["N"]:9d} {r["estimacion_python"]:14.9f} {r["estimacion_java"]:14.9f} '
                      f'{r["error_absoluto_python"]:14.9f} {r["error_absoluto_java"]:14.9f} '
                      f'{r["tiempo_ms_python"]:11.3f} {r["tiempo_ms_java"]:10.3f}')
    print('\nCHI-CUADRADO: 6 categorias, gl=5, alfa=0.05')
    print(f'{"N":>9} {"chi2 Python":>13} {"chi2 Java":>13} {"p Python":>10} {"p Java":>10}  Decision')
    for r in filas:
        if r['modelo'] == 'abstracto_1_6':
            print(f'{r["N"]:9d} {r["chi2_python"]:13.6f} {r["chi2_java"]:13.6f} '
                  f'{r["p_valor_python"]:10.4f} {r["p_valor_java"]:10.4f}  {r["decision_python"]}')
    print('Los IC del 95% y errores estandar estan en comparacion.csv y en las graficas.')
    print('No rechazar H0 no demuestra independencia. Las pruebas por N son exploratorias.')


def main():
    # Lee resultados ya ejecutados: esta etapa no vuelve a cronometrar las simulaciones.
    python = leer_resultados(RAIZ/'results/python.csv')
    java = leer_resultados(RAIZ/'results/java.csv')
    filas = comparar(python, java)
    # Verificar dependencias antes de escribir las salidas.
    from graficas import generar_graficas
    # Escribe una tabla conjunta, manteniendo los CSV originales de cada lenguaje.
    with (RAIZ/'results/comparacion.csv').open('w', newline='', encoding='utf-8') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    mostrar_tablas(filas)
    # Delega el dibujo a graficas.py; la comparacion numerica permanece en este modulo.
    generar_graficas(filas, python, java, RAIZ/'graficas')
    print('\nTabla: results/comparacion.csv; imagenes: graficas/.')


if __name__ == '__main__':
    main()
