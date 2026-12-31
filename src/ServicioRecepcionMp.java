public class ServicioRecepcionMp {
    private final ValidadorRecepcionMp validador;
    private final NotificadorRecepcion notificador;

    public ServicioRecepcionMp(ValidadorRecepcionMp validador, NotificadorRecepcion notificador) {
        this.validador = validador;
        this.notificador = notificador;
    }

    /**
     * TODO 2: Registrar el lote controlando excepciones especificas.
     * - Invocar validador.validar(detalle) dentro de un bloque try.
     * - Si es valido: agregar detalle a recepcion, notificar con notificador.notificar(...)
     *   y retornar true.
     * - Capturar por separado PesoFueraDeRangoException y DatosRecepcionInvalidosException
     *   (sin catch vacio ni catch generico Exception), informar en una linea y retornar false.
     */
    public boolean registrarLote(Recepcion recepcion, RecepcionDetalle detalle) {
        try {
            if (recepcion == null) {
                throw new DatosRecepcionInvalidosException("La recepcion no puede ser nula.");
            }
            validador.validar(detalle);
            recepcion.agregarDetalle(detalle);
            notificador.notificar(
                "Lote registrado: " + detalle.getProducto().getNombre()
                + " (" + detalle.getPeso() + " kg)."
            );
            return true;
        } catch (PesoFueraDeRangoException errorRango) {
            System.out.println("Lote rechazado (peso fuera de rango): " + errorRango.getMessage());
            return false;
        } catch (DatosRecepcionInvalidosException errorDatos) {
            System.out.println("Lote rechazado (datos invalidos): " + errorDatos.getMessage());
            return false;
        } catch (RecepcionMpException errorRecepcion) {
            System.out.println("Lote rechazado (error de recepcion): " + errorRecepcion.getMessage());
            return false;
        }
    }
}
