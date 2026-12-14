# Canales de alerta (observadores) y el adaptador del correo simulado
from datetime import datetime
from pathlib import Path

from sra.negocio.interfaces import INotificador


# Observador concreto: muestra la alerta en la consola
class NotificadorConsola(INotificador):
    def notificar(self, destino: str, asunto: str, mensaje: str) -> None:
        print(f"  [ALERTA] {asunto}: {mensaje}")


# "Librería externa" de correo (simulada). Tiene su propia forma de enviar
# y no conoce INotificador. No envía correos reales: escribe en un archivo.
class ServicioCorreoExterno:
    def __init__(self, ruta_bandeja: Path):
        self._ruta = Path(ruta_bandeja)

    def enviar_mensaje(self, destinatario: str, asunto: str, cuerpo: str, prioridad: str) -> None:
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        with open(self._ruta, "a", encoding="utf-8") as archivo:
            archivo.write(f"{datetime.now():%Y-%m-%d %H:%M} | Para: {destinatario} | "
                          f"Prioridad: {prioridad} | {asunto} | {cuerpo}\n")
        print(f"  [CORREO SIMULADO] Para: {destinatario} | {asunto}")


# Adapter: convierte INotificador.notificar() en ServicioCorreoExterno.enviar_mensaje()
class AdaptadorCorreo(INotificador):
    def __init__(self, servicio_correo: ServicioCorreoExterno):
        self._correo = servicio_correo

    def notificar(self, destino: str, asunto: str, mensaje: str) -> None:
        self._correo.enviar_mensaje(destino, f"SRA - {asunto}", mensaje, prioridad="alta")
