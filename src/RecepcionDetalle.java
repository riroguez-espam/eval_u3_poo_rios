public class RecepcionDetalle {
    private final Balanza balanza;
    private final Producto producto;
    private final double peso;

    public RecepcionDetalle(Balanza balanza, Producto producto, double peso) {
        this.balanza = balanza;
        this.producto = producto;
        this.peso = peso;
    }

    public Balanza getBalanza() {
        return balanza;
    }

    public Producto getProducto() {
        return producto;
    }

    public double getPeso() {
        return peso;
    }
}
