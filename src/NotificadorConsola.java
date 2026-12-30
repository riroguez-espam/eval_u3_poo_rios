public class NotificadorConsola implements NotificadorRecepcion {
    @Override
    public void notificar(String mensaje) {
        System.out.println("Notificacion: " + mensaje);
    }
}
