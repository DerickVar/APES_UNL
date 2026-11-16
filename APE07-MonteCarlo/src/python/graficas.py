"""Presentacion en PNG: puntos Monte Carlo, comparaciones y tablas estadisticas."""
import math
import os
from pathlib import Path

# Guarda la cache de fuentes dentro del entorno, separada de las imagenes de la practica.
os.environ.setdefault('MPLCONFIGDIR', str(Path(__file__).resolve().parents[2]/'.venv/matplotlib-cache'))
import matplotlib
matplotlib.use('Agg')  # Dibuja archivos PNG sin abrir ventanas ni crear una interfaz grafica.
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, ScalarFormatter

from modelo import CRITICO_CHI2_5
from motor import muestra_puntos_pi

# Colores consistentes: Python azul, Java naranja y referencias teoricas verdes.
AZUL = '#246b9b'
NARANJA = '#d76b32'
VERDE = '#25816f'
TINTA = '#20394d'


def formato_n(n):
    # Presenta 1000000 como 1.000.000 para facilitar la lectura de ejes y tablas.
    return f'{n:,}'.replace(',', '.')


def guardar(figura, destino):
    # 160 puntos por pulgada dan resolucion suficiente para ampliar las imagenes en el video.
    figura.savefig(destino, dpi=160, facecolor='white')
    plt.close(figura)  # Libera la memoria de la figura despues de guardarla.


def imagen_simulacion(filas, python, java, destino):
    # Filtra el modelo de categorias y ordena por N para seleccionar la mayor corrida.
    datos = sorted((r for r in filas if r['modelo'] == 'abstracto_1_6'), key=lambda r:r['N'])
    ultima = datos[-1]
    # Solo se dibujan los primeros mil puntos reales de pi; no se representa el millon completo.
    puntos = muestra_puntos_pi(ultima['semilla'], 1000)
    # Una figura con dos paneles: puntos a la izquierda y barras a la derecha.
    figura, ejes = plt.subplots(1, 2, figsize=(13, 6.6))
    figura.subplots_adjust(top=.79, bottom=.18, left=.07, right=.97, wspace=.25)
    figura.suptitle('El experimento de Monte Carlo', x=.07, ha='left', fontsize=21, color=TINTA, weight='bold')
    figura.text(.07,.86, f'Semilla {ultima["semilla"]} | Mismos parametros y secuencia en Python y Java', fontsize=11)
    ax = ejes[0]
    # Separa los puntos por pertenencia al cuarto de circulo para asignarles colores diferentes.
    for dentro, color, etiqueta in ((True, AZUL, 'Dentro del cuarto de circulo'),
                                    (False, NARANJA, 'Fuera del cuarto de circulo')):
        seleccion = [(x,y) for x,y,pertenece in puntos if pertenece == dentro]
        # scatter dibuja cada par (x,y) como un punto.
        ax.scatter([p[0] for p in seleccion], [p[1] for p in seleccion], s=8,
                   color=color, alpha=.65, label=etiqueta, edgecolors='none')
    # cos y sin trazan el borde teorico del cuarto de circulo entre 0 y pi/2.
    angulos = [i*math.pi/400 for i in range(201)]
    ax.plot([math.cos(a) for a in angulos], [math.sin(a) for a in angulos], color=TINTA, lw=1.6)
    ax.set(xlim=(0,1), ylim=(0,1), xlabel='x', ylabel='y', aspect='equal')
    conteo = sum(p[2] for p in puntos)  # Cada True suma 1: cantidad de puntos dentro.
    ax.set_title(f'Pi: primeros 1.000 puntos reales\n{conteo} dentro; estimacion = {4*conteo/1000:.6f}', fontsize=12)
    ax.legend(loc='lower left', fontsize=8, framealpha=.95)
    # Cambia al panel derecho y toma los conteos de ambos CSV para ese mismo N.
    ax = ejes[1]
    n = ultima['N']
    p, j = python[('abstracto_1_6',n)], java[('abstracto_1_6',n)]
    categorias = list(range(1,7))
    # Desplaza ligeramente las barras para colocar Python y Java uno al lado del otro.
    # Dividir cada conteo entre N produce su frecuencia relativa, mostrada como porcentaje.
    ax.bar([c-.18 for c in categorias], [int(p[f'count_{c}'])/n for c in categorias],
           width=.34, color=AZUL, label='Python')
    ax.bar([c+.18 for c in categorias], [int(j[f'count_{c}'])/n for c in categorias],
           width=.34, color=NARANJA, label='Java')
    # Linea horizontal discontinua: frecuencia relativa esperada de cada categoria.
    ax.axhline(1/6,color=VERDE,ls='--',lw=1.5,label='Teoria: 1/6')
    ax.set(xticks=categorias, xlabel='Categoria (el evento A es la 1)', ylabel='Frecuencia relativa', ylim=(0,.21))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_title(f'Seis categorias: N = {formato_n(n)}\nConteos de ambos lenguajes coincidentes', fontsize=12)
    ax.legend(loc='upper right',fontsize=8)
    figura.text(.07,.065,'Izquierda: muestra de 1.000 puntos, no del millon completo. Derecha: frecuencias de la mayor corrida.\n'
                 'El ejemplo de seis categorias representa ensayos independientes con P(A)=1/6.',fontsize=10,color=TINTA)
    guardar(figura,destino)


def imagen_comparacion(filas, destino):
    # Dos filas de modelos por tres columnas: estimacion, error absoluto y tiempo.
    figura, ejes = plt.subplots(2,3,figsize=(15,9))
    figura.subplots_adjust(top=.83,bottom=.13,left=.07,right=.98,hspace=.55,wspace=.32)
    figura.suptitle('Python y Java: resultados, error y tiempo',x=.07,ha='left',fontsize=21,color=TINTA,weight='bold')
    figura.text(.07,.9,'Cada fila corresponde a un modelo. Se comparan las mismas semillas y cantidades de ensayos.',fontsize=11)
    # enumerate indica la fila: indice 0 para probabilidad e indice 1 para pi.
    for indice,modelo in enumerate(('abstracto_1_6','pi')):
        datos = sorted((r for r in filas if r['modelo']==modelo),key=lambda r:r['N'])
        ns = [r['N'] for r in datos]
        nombre = 'Probabilidad del evento A' if indice==0 else 'Estimacion de pi'
        # Primera columna: estimaciones e intervalos de confianza aproximados al 95%.
        ax = ejes[indice,0]
        for lenguaje,color,marca in (('python',AZUL,'o'),('java',NARANJA,'x')):
            ys = [r[f'estimacion_{lenguaje}'] for r in datos]
            # errorbar necesita las distancias desde la estimacion a los limites, no los limites mismos.
            margenes = [[r[f'estimacion_{lenguaje}']-r[f'ic95_inferior_{lenguaje}'] for r in datos],
                        [r[f'ic95_superior_{lenguaje}']-r[f'estimacion_{lenguaje}'] for r in datos]]
            ax.errorbar(ns,ys,yerr=margenes,fmt=marca+'-',color=color,ms=6,capsize=4,
                        markerfacecolor='white',label=lenguaje.capitalize(),alpha=.85)
        ax.axhline(datos[0]['valor_teorico'],ls='--',color=VERDE,label='Valor teorico')
        ax.set_title(nombre+' e IC 95%',fontsize=11)
        ax.set_ylabel('Estimacion')
        ax.legend(fontsize=8)
        # Segunda columna: distancia absoluta entre cada estimacion y el valor exacto.
        ax = ejes[indice,1]
        for lenguaje,color,marca in (('python',AZUL,'o'),('java',NARANJA,'x')):
            errores = [r[f'error_absoluto_{lenguaje}'] for r in datos]
            # Si un estimador acierta exactamente, se conserva cero y se usa escala lineal.
            ax.plot(ns,errores,marca+'-',color=color,label=lenguaje.capitalize(),markerfacecolor='white')
        if all(r[f'error_absoluto_{l}']>0 for r in datos for l in ('python','java')):
            ax.set_yscale('log')
        # Referencia verde: error estandar TEORICO. No es el error absoluto que debe observarse.
        p = 1/6 if indice==0 else math.pi/4
        escala = 1 if indice==0 else 4
        ax.plot(ns,[escala*math.sqrt(p*(1-p)/n) for n in ns],':',color=VERDE,label='EE teorico: escala 1/raiz(N)')
        ax.set_title('Error absoluto observado',fontsize=11)
        ax.set_ylabel('Error / referencia de incertidumbre')
        ax.legend(fontsize=7.5)
        # Tercera columna: tiempos reales tomados de los CSV, sin incluir este dibujo.
        ax = ejes[indice,2]
        for lenguaje,color,marca in (('python',AZUL,'o'),('java',NARANJA,'s')):
            ax.plot(ns,[r[f'tiempo_ms_{lenguaje}'] for r in datos],marca+'-',color=color,label=lenguaje.capitalize())
        if all(r[f'tiempo_ms_{l}']>0 for r in datos for l in ('python','java')):
            ax.set_yscale('log')
        ax.set_title('Tiempo: mediana de '+str(datos[0]['repeticiones'])+' corridas',fontsize=11)
        ax.set_ylabel('Milisegundos')
        ax.legend(fontsize=8)
        # La escala logaritmica permite mostrar N desde mil hasta un millon sin amontonar puntos.
        # Las etiquetas siguen mostrando el numero real de ensayos, no su logaritmo.
        for ax in ejes[indice]:
            ax.set_xscale('log')
            ax.set_xticks(ns, [formato_n(n) for n in ns], fontsize=8)
            ax.set_xlabel('N (escala logaritmica)',fontsize=9)
            ax.grid(alpha=.18)
    figura.text(.07,.045,'Estimaciones y errores de Python y Java se superponen porque coinciden. IC normales aproximados.\n'
                 'Tiempos del bucle: excluyen arranque, compilacion, CSV y graficas. Describen esta implementacion y esta maquina.',fontsize=10,color=TINTA)
    guardar(figura,destino)


def dibujar_tabla(ax,titulo,cabeceras,filas,anchos):
    # Oculta ejes numericos: este panel contiene una tabla, no una curva.
    ax.axis('off')
    ax.set_title(titulo,loc='left',fontsize=13,color=TINTA,weight='bold',pad=10)
    # cellText son los datos; colLabels, los encabezados; colWidths, el espacio de cada columna.
    tabla = ax.table(cellText=filas,colLabels=cabeceras,cellLoc='center',colWidths=anchos,bbox=[0,.04,1,.88])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    # Recorre las celdas: encabezado oscuro y filas alternadas para seguir cada resultado.
    for (fila,columna),celda in tabla.get_celld().items():
        celda.set_edgecolor('white')
        if fila==0:
            celda.set_facecolor(TINTA)
            celda.set_text_props(color='white',weight='bold')
        else:
            celda.set_facecolor('#edf3f6' if fila%2 else '#f8fafb')


def imagen_tablas(filas,destino):
    # Tres tablas en una imagen: evento 1/6, pi y prueba chi-cuadrado.
    figura,ejes = plt.subplots(3,1,figsize=(15,10.6))
    figura.subplots_adjust(top=.84,bottom=.16,left=.04,right=.97,hspace=.35)
    figura.suptitle('Tablas comparativas de Monte Carlo',x=.04,ha='left',fontsize=23,color=TINTA,weight='bold')
    figura.text(.04,.9,'Datos ejecutados | N: ensayos | Error: absoluto | Tiempos: medianas en milisegundos',fontsize=11)
    for indice,modelo in enumerate(('abstracto_1_6','pi')):
        datos = sorted((r for r in filas if r['modelo']==modelo),key=lambda r:r['N'])
        # Se redondea para la imagen; comparacion.csv conserva los valores numericos completos.
        contenido = [[formato_n(r['N']), f'{r["estimacion_python"]:.6f}',f'{r["estimacion_java"]:.6f}',
            f'{r["error_absoluto_python"]:.9f}',f'{r["error_absoluto_java"]:.9f}',
            f'{r["tiempo_ms_python"]:.3f}',f'{r["tiempo_ms_java"]:.3f}',
            'Si' if r['resultados_coinciden'] else 'No'] for r in datos]
        titulo = ('Evento A: valor teorico 1/6 = 0,166666667' if indice==0 else 'Pi: valor teorico 3,141592654')
        dibujar_tabla(ejes[indice],titulo,['N','Estimacion\nPython','Estimacion\nJava','Error\nPython','Error\nJava',
            'Python\n(ms)','Java\n(ms)','Resultados\ncoinciden'],contenido,[.1,.14,.14,.15,.15,.11,.11,.1])
    # La prueba chi-cuadrado se muestra unicamente para las seis categorias.
    datos = sorted((r for r in filas if r['modelo']=='abstracto_1_6'),key=lambda r:r['N'])
    contenido = [[formato_n(r['N']),f'{r["chi2_python"]:.6f}',f'{r["chi2_java"]:.6f}',
        f'{r["p_valor_python"]:.4f}',f'{r["p_valor_java"]:.4f}',r['decision_python']] for r in datos]
    dibujar_tabla(ejes[2],f'Chi-cuadrado: seis categorias, gl=5, alfa=0,05; critico={CRITICO_CHI2_5:.6f}',
        ['N','Chi2 Python','Chi2 Java','p-valor Python','p-valor Java','Decision (ambos)'],contenido,[.1,.16,.16,.15,.15,.28])
    figura.text(.04,.065,'H0: las seis probabilidades son 1/6. No rechazar H0 no demuestra independencia ni aleatoriedad perfecta.\n'
        'Cuatro diagnosticos exploratorios con muestras anidadas. Los IC 95% y errores estandar completos estan en comparacion.csv.\n'
        'Los tiempos pueden cambiar al repetir la ejecucion. Fuente del metodo de ajuste: NIST/SEMATECH, seccion 1.3.5.15.',fontsize=10,color=TINTA)
    guardar(figura,destino)


def generar_graficas(filas,python,java,directorio):
    # Configuracion visual compartida y carpeta de destino; esta funcion coordina las tres imagenes.
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
    directorio.mkdir(parents=True,exist_ok=True)
    imagen_simulacion(filas,python,java,directorio/'montecarlo.png')
    imagen_comparacion(filas,directorio/'comparacion.png')
    imagen_tablas(filas,directorio/'tablas_comparativas.png')
