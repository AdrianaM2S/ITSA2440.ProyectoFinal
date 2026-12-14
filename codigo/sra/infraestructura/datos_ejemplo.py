# Carga datos de ejemplo la primera vez que se ejecuta el sistema
from datetime import date, time, timedelta

from sra.negocio.entidades import (Espacio, Reserva, TipoEspacio, TipoUsuario, Usuario)
from sra.negocio.interfaces import (IRepositorioEspacios, IRepositorioReservas,
                                    IRepositorioUsuarios)


def cargar_si_vacio(espacios: IRepositorioEspacios, usuarios: IRepositorioUsuarios,
                    reservas: IRepositorioReservas, hoy: date) -> None:
    if espacios.listar():
        return
    espacios.guardar(Espacio(1, "Sala A", TipoEspacio.SALA, 8, time(8), time(18)))
    espacios.guardar(Espacio(2, "Laboratorio 2", TipoEspacio.LABORATORIO, 24, time(7), time(21)))
    espacios.guardar(Espacio(3, "Tutoría Matemáticas", TipoEspacio.TUTORIA, 3, time(9), time(17)))
    usuarios.guardar(Usuario(1, "Ana Rivera", "ana@correo.com", TipoUsuario.ESTUDIANTE))
    usuarios.guardar(Usuario(2, "Prof. Luis Torres", "ltorres@correo.com", TipoUsuario.PERSONAL))
    # Una reserva de ayer (vencerá al iniciar) y una de mañana
    reservas.guardar(Reserva(1, 1, 1, hoy - timedelta(days=1), time(10), time(11), 4))
    reservas.guardar(Reserva(2, 2, 2, hoy + timedelta(days=1), time(13), time(15), 20))
