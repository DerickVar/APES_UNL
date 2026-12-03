import java.nio.file.*;
import java.io.*;
import java.util.Locale;

/** Ejecutar desde la raíz de la práctica. */
public class Main {
    public static void main(String[] args) throws IOException {
        Locale.setDefault(Locale.US);
        long semilla = 2026;
        Path destino = Path.of("results");
        Files.createDirectories(destino);
        StringBuilder texto = new StringBuilder("AP9 Java | semilla="+semilla+"\n");
        texto.append("distribucion | candidatos | aceptados | rechazados | eficiencia % | teorica % | diferencia pp\n");
        try (PrintWriter tabla = new PrintWriter(Files.newBufferedWriter(destino.resolve("java_eficiencia.csv")))) {
            tabla.println("distribucion,n,aceptados,rechazados,eficiencia_pct,teorica_pct,diferencia_pp");
            for (int potencia : new int[]{1, 2}) {
                String nombre = potencia==1 ? "2x" : "3x2";
                for (int n : new int[]{1000, 5000, 10000}) {
                    Modelo.Resultado datos = Modelo.simular(n, potencia, semilla);
                    int a = datos.cantidad();
                    double eficiencia = 100.0*a/n, teorica = 100.0/(potencia+1);
                    tabla.println(nombre+","+n+","+a+","+(n-a)+","+eficiencia+","+teorica+","+(eficiencia-teorica));
                    texto.append(String.format("%s | %d | %d | %d | %.6f | %.6f | %.6f%n", nombre, n, a, n-a, eficiencia, teorica, eficiencia-teorica));
                    try (PrintWriter w = new PrintWriter(Files.newBufferedWriter(destino.resolve("java_"+nombre+"_"+n+".csv")))) {
                        w.println("x,u,r,aceptado");
                        for (int i = 0; i < n; i++) w.println(datos.x()[i]+","+datos.u()[i]+","+datos.r()[i]+","+(datos.aceptado()[i] ? 1 : 0));
                    }
                }
            }
        }
        Files.writeString(destino.resolve("java_ejecucion.txt"), texto);
        System.out.print(texto);
    }
}
