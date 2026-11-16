package simulation;

import java.util.Arrays; // Compara arreglos de conteos y ordena los tiempos medidos.
import model.ModeloMonteCarlo;
import model.ModeloMonteCarlo.Estadisticas;
import model.ModeloMonteCarlo.Tipo;

/** Ejecuta los ensayos y mide tiempos; no escribe archivos ni imprime tablas. */
public final class MotorMonteCarlo {
    // Conserva un uso observable del resultado para reducir optimizaciones que eliminen trabajo.
    // volatile obliga a efectuar la escritura; no garantiza por si solo un benchmark estable.
    private static volatile long consumo;

    // Datos de una ejecucion: conteos, puntos dentro, estado final del generador y tiempo.
    public record Corrida(long[] conteos, long dentro, long estadoFinal, double ms) {}
    // Datos de todo el experimento: parametros, corrida reproducible, estadisticas y tiempos.
    public record Resultado(Tipo modelo, int n, long semilla, int repeticiones,
        Corrida corrida, Estadisticas estadisticas, double medianaMs, double minimoMs, double maximoMs) {}

    // Ejecuta N ensayos desde la semilla indicada. No guarda archivos ni dibuja graficas.
    public Corrida simular(Tipo modelo, int n, long semilla) {
        // Rechaza entradas que no permiten realizar el experimento definido.
        if (modelo == null || n < 1 || semilla < 1 || semilla >= ModeloMonteCarlo.MODULO)
            throw new IllegalArgumentException("Modelo, cantidad de ensayos o semilla invalidos.");
        long estado = semilla, dentro = 0; // Estado pseudoaleatorio y contador para pi.
        // Seis posiciones inicialmente en cero, una por cada categoria del modelo abstracto.
        long[] conteos = new long[6];
        // El reloj comienza despues de inicializar los contadores: se mide el bucle.
        long inicio = System.nanoTime();
        if (modelo == Tipo.ABSTRACTO_1_6) {
            for (int i = 0; i < n; i++) {
                // Un estado generado representa un ensayo del modelo de seis categorias.
                estado = ModeloMonteCarlo.siguienteEstado(estado);
                // % 6 produce un indice entre 0 y 5; ++ aumenta su contador en uno.
                // MODULO-1 es divisible entre 6: el mapeo no agrega sesgo modular.
                conteos[(int)((estado-1) % 6)]++;
            }
        } else {
            for (int i = 0; i < n; i++) {
                // Cada punto consume DOS estados consecutivos: uno para x y otro para y.
                estado = ModeloMonteCarlo.siguienteEstado(estado);
                // Normalizar por el modulo convierte el estado en una coordenada entre 0 y 1.
                double x = (double)estado/ModeloMonteCarlo.MODULO;
                estado = ModeloMonteCarlo.siguienteEstado(estado);
                double y = (double)estado/ModeloMonteCarlo.MODULO;
                // Ecuacion del circulo de radio 1. Con x,y positivos se usa su cuarto superior.
                if (x*x + y*y <= 1.0) dentro++;
            }
        }
        // Restar los relojes da nanosegundos; dividir entre 1e6 los convierte a milisegundos.
        return new Corrida(conteos, dentro, estado, (System.nanoTime()-inicio)/1e6);
    }

    // Calienta, repite la simulacion para medir tiempos y solicita las formulas al modelo.
    public Resultado ejecutarExperimento(Tipo modelo, int n, long semilla, int repeticiones) {
        if (repeticiones < 1)
            throw new IllegalArgumentException("Se necesita al menos una repeticion.");
        // Primera corrida sin medir en la mediana: permite iniciar el trabajo de la JVM/JIT.
        // Un calentamiento no garantiza que todas las optimizaciones hayan terminado.
        consumir(simular(modelo, n, semilla)); // Calentamiento fuera de la mediana.
        Corrida primera = null;
        double[] tiempos = new double[repeticiones];
        for (int i = 0; i < repeticiones; i++) {
            // Cada llamada reinicia la MISMA semilla: repetimos la muestra para medir tiempos.
            // No son muestras estadisticas independientes.
            Corrida corrida = simular(modelo, n, semilla);
            consumir(corrida);
            if (primera == null) primera = corrida;
            // Comprueba que repetir los mismos parametros produce conteos y estado identicos.
            if (corrida.estadoFinal() != primera.estadoFinal() || corrida.dentro() != primera.dentro()
                || !Arrays.equals(corrida.conteos(), primera.conteos()))
                throw new IllegalStateException("Los resultados no son reproducibles.");
            tiempos[i] = corrida.ms(); // Solo guardamos el tiempo del bucle de esa corrida.
        }
        // Ordena de menor a mayor. La mediana es el centro; si hay cantidad par, promedia los dos centros.
        Arrays.sort(tiempos);
        double mediana = repeticiones % 2 == 1 ? tiempos[repeticiones/2]
            : (tiempos[repeticiones/2-1]+tiempos[repeticiones/2])/2;
        // Las formulas se calculan fuera del intervalo medido, respetando la separacion de responsabilidades.
        Estadisticas estadisticas = ModeloMonteCarlo.calcular(modelo, n, primera.conteos(), primera.dentro());
        // Como las corridas coinciden, basta conservar la primera y resumir sus tiempos.
        return new Resultado(modelo, n, semilla, repeticiones, primera, estadisticas,
            mediana, tiempos[0], tiempos[repeticiones-1]);
    }

    private void consumir(Corrida corrida) {
        // Esta operacion queda fuera de la medicion del bucle y mantiene el uso de sus resultados.
        consumo = corrida.estadoFinal()+corrida.dentro()+corrida.conteos()[0];
    }
}
