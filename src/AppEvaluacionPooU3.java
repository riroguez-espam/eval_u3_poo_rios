public class AppEvaluacionPooU3 {
    public static void main(String[] args) {
        Barco barco = new Barco("Mar Azul", "MTR-104");
        Digitador digitador = new Digitador("DIG-01", "Operador Turno A");
        Balanza balanza = new Balanza("Balanza-01", "Muelle Norte");
        Producto atun = new Producto("Atun", "Atun Aleta Amarilla", 10.0, 80.0);
        Recepcion recepcion = new Recepcion("2026-12-30", barco, digitador);

        ValidadorRecepcionMp validador = new ValidadorRecepcionMp();
        NotificadorRecepcion notificador = new NotificadorConsola();
        ServicioRecepcionMp servicio = new ServicioRecepcionMp(validador, notificador);

        RecepcionDetalle loteValido = new RecepcionDetalle(balanza, atun, 45.5);
        RecepcionDetalle lotePesoExcedido = new RecepcionDetalle(balanza, atun, 120.0);
        RecepcionDetalle loteSinBalanza = new RecepcionDetalle(null, atun, 30.0);

        boolean primero = servicio.registrarLote(recepcion, loteValido);
        boolean segundo = servicio.registrarLote(recepcion, lotePesoExcedido);
        boolean tercero = servicio.registrarLote(recepcion, loteSinBalanza);

        System.out.println("Resultado lotes -> valido=" + primero + ", excedido=" + segundo + ", sinBalanza=" + tercero);
        System.out.println("Total detalles aceptados: " + recepcion.getDetalles().size());
    }
}
