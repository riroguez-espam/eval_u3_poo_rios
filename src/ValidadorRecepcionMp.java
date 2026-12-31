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
        if (detalle == null) {
            throw new DatosRecepcionInvalidosException("El detalle de recepcion no puede ser nulo.");
        }
        validarDatosObligatorios(detalle.getProducto(), detalle.getBalanza());
        validarPeso(detalle.getPeso(), detalle.getProducto());
    }

    private void validarDatosObligatorios(Producto producto, Balanza balanza)
            throws DatosRecepcionInvalidosException {
        if (producto == null) {
            throw new DatosRecepcionInvalidosException("El producto no puede ser nulo.");
        }
        if (balanza == null) {
            throw new DatosRecepcionInvalidosException("La balanza no puede ser nula.");
        }
        if (esTextoVacio(producto.getEspecie())) {
            throw new DatosRecepcionInvalidosException("La especie del producto no puede estar vacia.");
        }
        if (esTextoVacio(producto.getNombre())) {
            throw new DatosRecepcionInvalidosException("El nombre del producto no puede estar vacio.");
        }
        if (esTextoVacio(balanza.getNombre())) {
            throw new DatosRecepcionInvalidosException("El nombre de la balanza no puede estar vacio.");
        }
    }

    private void validarPeso(double peso, Producto producto) throws RecepcionMpException {
        if (Double.isNaN(peso) || peso <= PESO_MINIMO_PERMITIDO) {
            throw new DatosRecepcionInvalidosException(
                "El peso debe ser mayor a " + PESO_MINIMO_PERMITIDO + "."
            );
        }
        if (peso < producto.getPesoMinimo() || peso > producto.getPesoMaximo()) {
            throw new PesoFueraDeRangoException(
                "El peso " + peso + " esta fuera del rango permitido ["
                + producto.getPesoMinimo() + ", " + producto.getPesoMaximo() + "]."
            );
        }
    }

    private boolean esTextoVacio(String texto) {
        return texto == null || texto.trim().isEmpty();
    }
}
