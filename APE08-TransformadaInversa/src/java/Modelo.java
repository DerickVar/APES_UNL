import java.util.Random;

/** Fórmulas de la guía 008; sin entrada/salida. */
public class Modelo {
    public static double[] uniformes(int n, long semilla) {
        if (n <= 0) throw new IllegalArgumentException("N debe ser positivo");
        Random rng = new Random(semilla);
        double[] u = new double[n];
        for (int i = 0; i < n; i++) {
            do { u[i] = rng.nextDouble(); } while (u[i] == 0);
        }
        return u;
    }
    public static double[] transformar(double[] u, double tasa) {
        if (!Double.isFinite(tasa) || tasa <= 0) throw new IllegalArgumentException("Lambda debe ser positivo y finito");
        double[] x = new double[u.length];
        for (int i = 0; i < u.length; i++) {
            if (!(u[i] > 0 && u[i] < 1)) throw new IllegalArgumentException("U fuera de (0,1)");
            x[i] = -Math.log1p(-u[i]) / tasa;
        }
        return x;
    }
    public static double media(double[] x) {
        double suma = 0;
        for (double v : x) suma += v;
        return suma / x.length;
    }
    public static double varianza(double[] x) {
        double media = media(x), suma = 0;
        for (double v : x) suma += (v-media)*(v-media);
        return suma / x.length;
    }
    public static double[] estadisticas(double[] x, double tasa) {
        double mt = 1/tasa, vt = 1/(tasa*tasa), me = media(x), ve = varianza(x);
        return new double[]{tasa, mt, me, vt, ve, Math.abs(me-mt)/mt*100, Math.abs(ve-vt)/vt*100};
    }
}
