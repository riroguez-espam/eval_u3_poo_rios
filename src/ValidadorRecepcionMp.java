public class ValidadorRecepcionMp {
    public static final double PESO_MINIMO_PERMITIDO = 0.0;

    /**
     * TODO 1: Implementar validacion defensiva con clausulas de guarda.
     * Reemplace las validaciones silenciosas de la Unidad 1 lanzando:
     * - DatosRecepcionInvalidosException si detalle, producto o balanza son null,
     *   si especie o nombre estan vacios, o si peso <= PESO_MINIMO_PERMITIDO.
     * - PesoFueraDeRangoException si el peso es menor que producto.getPesoMinimo()
     *   o mayor que producto.getPesoMaximo().
     */
    public void validar(RecepcionDetalle detalle) throws RecepcionMpException {
        // TODO 1: Implemente aqui las clausulas de guarda y excepciones especificas.
    }
}
