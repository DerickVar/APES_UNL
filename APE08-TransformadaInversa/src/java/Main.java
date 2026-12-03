import java.nio.file.*;
import java.io.*;
import java.util.Locale;

/** Ejecutar desde la raíz de la práctica. */
public class Main {
    public static void main(String[] args) throws IOException {
        Locale.setDefault(Locale.US);
        int n = 10000;
        long semilla = 2026;
        double[] tasas = {0.5, 1.0, 2.0};
        double[] u = Modelo.uniformes(n, semilla);
        double[][] muestras = new double[3][];
        for (int i = 0; i < 3; i++) muestras[i] = Modelo.transformar(u, tasas[i]);
        Path salida = Path.of("results");
        Files.createDirectories(salida);
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(salida.resolve("java_muestras.csv")))) {
            w.println("u,x_0.5,x_1.0,x_2.0");
            for (int i = 0; i < n; i++) w.println(u[i]+","+muestras[0][i]+","+muestras[1][i]+","+muestras[2][i]);
        }
        StringBuilder texto = new StringBuilder("AP8 Java | N="+n+" | semilla="+semilla+"\n");
        texto.append(String.format("Uniformes: media=%.10f; varianza=%.10f%n", Modelo.media(u), Modelo.varianza(u)));
        texto.append("Varianza experimental: divisor N.\nPrimeros 10 valores exponenciales (lambda=0.5):\n");
        for (int i = 0; i < 10; i++) texto.append(String.format("%.10f%s", muestras[0][i], i==9 ? "\n" : ", "));
        texto.append("Cantidad de exponenciales por lambda: "+n+"\n");
        texto.append("lambda | media teorica | media experimental | varianza teorica | varianza experimental | error media % | error varianza %\n");
        try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(salida.resolve("java_estadisticas.csv")))) {
            w.println("lambda,media_teorica,media_experimental,varianza_teorica,varianza_experimental,error_media_pct,error_varianza_pct");
            for (int i = 0; i < 3; i++) {
                double[] fila = Modelo.estadisticas(muestras[i], tasas[i]);
                for (int j = 0; j < fila.length; j++) {
                    w.print((j==0 ? "" : ",")+Double.toString(fila[j]));
                    texto.append(String.format("%s%.10f", j==0 ? "" : " | ", fila[j]));
                }
                w.println(); texto.append('\n');
            }
        }
        Files.writeString(salida.resolve("java_ejecucion.txt"), texto);
        System.out.print(texto);
    }
}
