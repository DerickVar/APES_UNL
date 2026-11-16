// Herramientas para escribir el CSV, manejar rutas y fijar el formato decimal.
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
// El main utiliza el modelo para las constantes y el motor para ejecutar ensayos.
import model.ModeloMonteCarlo;
import model.ModeloMonteCarlo.Estadisticas;
import model.ModeloMonteCarlo.Tipo;
import simulation.MotorMonteCarlo;
import simulation.MotorMonteCarlo.Resultado;

/** Coordina parametros, motor y salida. Las formulas estan en el modelo. */
public final class Main {
    // Cada numero indica cuantos ensayos tendra una configuracion del experimento.
    private static final int[] TAMANOS = {1000, 10000, 100000, 1000000};

    // Java empieza aqui. args contiene los parametros opcionales de la terminal.
    // throws Exception permite que un fallo al escribir archivos se propague al ejecutor.
    public static void main(String[] args) throws Exception {
        // Usa punto decimal para que el CSV tenga el mismo formato que el de Python.
        Locale.setDefault(Locale.ROOT);
        // El operador condicion ? valorSi : valorNo selecciona un argumento o su valor por defecto.
        // La semilla inicia la secuencia; las repeticiones sirven para medir el tiempo.
        long semilla = args.length > 0 ? Long.parseLong(args[0]) : 2026;
        int repeticiones = args.length > 1 ? Integer.parseInt(args[1]) : 5;
        Path destino = Path.of(args.length > 2 ? args[2] : "results/java.csv");
        // Impide semillas degeneradas, repeticiones nulas y argumentos de mas.
        if (args.length > 3 || semilla < 1 || semilla >= ModeloMonteCarlo.MODULO || repeticiones < 1)
            throw new IllegalArgumentException("Uso: Main [semilla 1..2147483646] [repeticiones >=1] [csv]");
        // Crea la carpeta de resultados si todavia no existe.
        Files.createDirectories(destino.toAbsolutePath().getParent());
        MotorMonteCarlo motor = new MotorMonteCarlo();
        // try con recursos cierra el archivo automaticamente, incluso si ocurre un error.
        // UTF-8 permite guardar texto con acentos sin depender de la codificacion del equipo.
        try (PrintWriter archivo = new PrintWriter(Files.newBufferedWriter(destino, StandardCharsets.UTF_8))) {
            // Primera fila: nombres de las columnas que leeran comparacion.py y graficas.py.
            archivo.println("model,n,seed,estimate,theory,abs_error,se,ci_low,ci_high,chi2,median_ms,min_ms,max_ms,repetitions,final_state,count_1,count_2,count_3,count_4,count_5,count_6");
            // Recorre los dos modelos: evento con probabilidad 1/6 y estimacion de pi.
            for (Tipo modelo : Tipo.values()) {
                // Combina cada modelo con los cuatro tamanos: en total produce ocho filas.
                for (int n : TAMANOS) {
                    // Delega el trabajo al motor; aqui no se calculan las formulas.
                    Resultado resultado = motor.ejecutarExperimento(modelo, n, semilla, repeticiones);
                    guardarFila(archivo, resultado);
                    mostrarFila(resultado);
                }
            }
        }
    }

    private static void guardarFila(PrintWriter archivo, Resultado r) {
        // r agrupa una configuracion completa; e contiene sus estimaciones y errores.
        Estadisticas e = r.estadisticas();
        // %s escribe texto, %d enteros y %.17g conserva precision para comparar los CSV.
        archivo.printf("%s,%d,%d,%.17g,%.17g,%.17g,%.17g,%.17g,%.17g,%s,%.17g,%.17g,%.17g,%d,%d",
            r.modelo().nombre(), r.n(), r.semilla(), e.estimacion(), e.teorico(), e.errorAbsoluto(),
            e.errorEstandar(), e.limiteInferior(), e.limiteSuperior(),
            e.chi2() == null ? "" : Double.toString(e.chi2()), r.medianaMs(), r.minimoMs(),
            r.maximoMs(), r.repeticiones(), r.corrida().estadoFinal());
        // Anade los seis conteos. En el ejercicio de pi estos contadores quedan en cero.
        for (long conteo : r.corrida().conteos()) archivo.print(","+conteo);
        // Termina la fila para que la siguiente configuracion se escriba debajo.
        archivo.println();
    }

    private static void mostrarFila(Resultado r) {
        // Solo redondea lo que vemos en consola; no altera los calculos ni los datos del CSV.
        System.out.printf("%-15s N=%7d estimacion=%.9f error=%.9f mediana=%.3f ms%n",
            r.modelo().nombre(), r.n(), r.estadisticas().estimacion(),
            r.estadisticas().errorAbsoluto(), r.medianaMs());
    }
}
