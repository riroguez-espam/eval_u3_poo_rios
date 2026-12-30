public class Producto {
    private final String especie;
    private final String nombre;
    private final double pesoMinimo;
    private final double pesoMaximo;

    public Producto(String especie, String nombre, double pesoMinimo, double pesoMaximo) {
        this.especie = especie;
        this.nombre = nombre;
        this.pesoMinimo = pesoMinimo;
        this.pesoMaximo = pesoMaximo;
    }

    public String getEspecie() {
        return especie;
    }

    public String getNombre() {
        return nombre;
    }

    public double getPesoMinimo() {
        return pesoMinimo;
    }

    public double getPesoMaximo() {
        return pesoMaximo;
    }
}
