package model; // Agrupa las clases que representan las formulas del experimento.

/** Formulas del generador, estimadores y estadisticas. Sin bucles de simulacion. */
public final class ModeloMonteCarlo {
    // public: accesible desde otras clases; static: se usa sin crear un objeto;
    // final: su valor no cambia. El sufijo L indica un entero long de 64 bits.
    public static final long MODULO = 2147483647L;
    public static final long MULTIPLICADOR = 48271L;

    // enum limita el modelo a dos opciones validas, evitando nombres escritos incorrectamente.
    public enum Tipo {
        ABSTRACTO_1_6("abstracto_1_6"), PI("pi");
        private final String nombre; // Etiqueta que se escribira en el CSV.
        Tipo(String nombre) { this.nombre = nombre; }
        public String nombre() { return nombre; }
    }

    // record agrupa los resultados matematicos y genera accesores como estimacion().
    // Double, a diferencia de double, admite null: chi-cuadrado no se aplica al ejercicio de pi.
    public record Estadisticas(double estimacion, double teorico, double errorAbsoluto,
        double errorEstandar, double limiteInferior, double limiteSuperior, Double chi2) {}

    // Constructor privado: esta clase se utiliza mediante sus metodos static.
    private ModeloMonteCarlo() {}

    // Recurrencia compartida con Python: siguiente = (48271 * estado) modulo 2147483647.
    // % devuelve el resto. Una misma semilla y recurrencia reproducen la misma secuencia.
    public static long siguienteEstado(long estado) {
        return MULTIPLICADOR*estado % MODULO; // long evita desbordamiento.
    }

    // Recibe el modelo, N ensayos, los seis conteos y los puntos dentro del cuarto de circulo.
    // Devuelve las estadisticas; no genera numeros ni mide tiempos.
    public static Estadisticas calcular(Tipo modelo, int n, long[] conteos, long dentro) {
        boolean abstracto = modelo == Tipo.ABSTRACTO_1_6;
        // Valores exactos conocidos contra los que se comparara la simulacion.
        double teorico = abstracto ? 1.0/6 : Math.PI;
        // Los arreglos empiezan en cero: conteos[0] corresponde a la categoria 1, el evento A.
        // La conversion a double evita una division entera que perderia la parte decimal.
        double proporcion = (double)(abstracto ? conteos[0] : dentro)/n;
        // Probabilidad: conteo/N. Pi: 4*(puntos dentro/N), por el area del cuarto de circulo.
        double escala = abstracto ? 1 : 4;
        double estimacion = escala*proporcion;
        // Incertidumbre aproximada del estimador bajo el modelo de ensayos independientes.
        double errorEstandar = escala*Math.sqrt(proporcion*(1-proporcion)/n);
        // 1,95996... es el cuantil normal utilizado para el intervalo aproximado del 95%.
        double margen = 1.959963984540054*errorEstandar;
        Double chi2 = null;
        if (abstracto) {
            double suma = 0;
            // Si las seis categorias son equiprobables, cada conteo esperado es N/6.
            double esperado = n/6.0;
            // Suma las seis contribuciones: (observado - esperado)^2 / esperado.
            for (long observado : conteos)
                suma += (observado-esperado)*(observado-esperado)/esperado;
            chi2 = suma;
        }
        // Math.abs obtiene el error absoluto. El intervalo es estimacion +/- margen.
        return new Estadisticas(estimacion, teorico, Math.abs(estimacion-teorico),
            errorEstandar, estimacion-margen, estimacion+margen, chi2);
    }
}
