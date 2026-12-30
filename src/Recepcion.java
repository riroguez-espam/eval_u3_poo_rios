import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class Recepcion {
    private final String fecha;
    private final Barco barco;
    private final Digitador digitador;
    private final List<RecepcionDetalle> detalles;

    public Recepcion(String fecha, Barco barco, Digitador digitador) {
        this.fecha = fecha;
        this.barco = barco;
        this.digitador = digitador;
        this.detalles = new ArrayList<>();
    }

    public String getFecha() {
        return fecha;
    }

    public Barco getBarco() {
        return barco;
    }

    public Digitador getDigitador() {
        return digitador;
    }

    public void agregarDetalle(RecepcionDetalle detalle) {
        if (detalle != null) {
            detalles.add(detalle);
        }
    }

    public List<RecepcionDetalle> getDetalles() {
        return Collections.unmodifiableList(detalles);
    }
}
