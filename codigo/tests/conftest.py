# Preparación común de las pruebas: todo en memoria, sin consola ni archivos
from datetime import date, datetime, time

import pytest

from sra.infraestructura.repositorios_memoria import (RepositorioEspaciosMemoria,
                                                      RepositorioReservasMemoria,
                                                      RepositorioUsuariosMemoria)
from sra.negocio.entidades import Espacio, TipoEspacio, TipoUsuario, Usuario
from sra.negocio.interfaces import INotificador, IReloj
from sra.negocio.reglas import reglas_por_defecto
from sra.negocio.servicios import ServicioAlertas, ServicioReservas

FECHA = date(2026, 12, 10)


# Reloj falso: siempre devuelve la misma hora
class RelojFijo(IReloj):
    def __init__(self, momento: datetime):
        self.momento = momento

    def ahora(self) -> datetime:
        return self.momento


# Notificador falso: guarda los mensajes para revisarlos
class NotificadorFalso(INotificador):
    def __init__(self):
        self.mensajes = []

    def notificar(self, destino, asunto, mensaje):
        self.mensajes.append((destino, asunto, mensaje))


class Contexto:
    def __init__(self):
        self.espacios = RepositorioEspaciosMemoria()
        self.usuarios = RepositorioUsuariosMemoria()
        self.reservas = RepositorioReservasMemoria()
        self.notificador = NotificadorFalso()
        self.reloj = RelojFijo(datetime(2026, 12, 10, 9, 0))
        alertas = ServicioAlertas()
        alertas.suscribir(self.notificador)
        self.espacios.guardar(Espacio(1, "Sala A", TipoEspacio.SALA, 8, time(8), time(18)))
        self.usuarios.guardar(Usuario(1, "Ana", "ana@correo.com", TipoUsuario.ESTUDIANTE))
        self.usuarios.guardar(Usuario(2, "Luis", "luis@correo.com", TipoUsuario.PERSONAL))
        self.servicio = ServicioReservas(self.reservas, self.espacios, self.usuarios,
                                         reglas_por_defecto(), alertas, self.reloj)


@pytest.fixture
def ctx():
    return Contexto()
