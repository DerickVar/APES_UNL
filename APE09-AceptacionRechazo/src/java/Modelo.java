import java.util.Random;

/** Fórmulas de aceptación-rechazo, propuesta uniforme. */
public class Modelo {
    public record Resultado(double[] x, double[] u, double[] r, boolean[] aceptado, int cantidad) {}
    public static Resultado simular(int n, int potencia, long semilla) {
        if (n <= 0 || (potencia != 1 && potencia != 2)) throw new IllegalArgumentException("N positivo; potencia 1 o 2");
        Random rng = new Random(semilla);
        double[] x = new double[n], u = new double[n], r = new double[n];
        boolean[] aceptado = new boolean[n];
        int cantidad = 0;
        double m = potencia + 1;
        for (int i = 0; i < n; i++) {
            x[i] = rng.nextDouble(); u[i] = rng.nextDouble();
            double f = m * Math.pow(x[i], potencia), g = 1;
            r[i] = f / (m*g);
            aceptado[i] = u[i] <= r[i];
            if (aceptado[i]) cantidad++;
        }
        return new Resultado(x, u, r, aceptado, cantidad);
    }
}
