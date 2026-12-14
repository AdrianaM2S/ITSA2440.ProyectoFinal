# Convierte entidades a diccionarios (JSON) y de vuelta
from datetime import date, time

from sra.negocio.entidades import (EstadoReserva, Espacio, Reserva, TipoEspacio,
                                   TipoUsuario, Usuario)


def espacio_a_dict(e: Espacio) -> dict:
    return {"id": e.id, "nombre": e.nombre, "tipo": e.tipo.value, "capacidad": e.capacidad,
            "apertura": e.apertura.strftime("%H:%M"), "cierre": e.cierre.strftime("%H:%M")}


def dict_a_espacio(d: dict) -> Espacio:
    return Espacio(d["id"], d["nombre"], TipoEspacio(d["tipo"]), d["capacidad"],
                   time.fromisoformat(d["apertura"]), time.fromisoformat(d["cierre"]))


def usuario_a_dict(u: Usuario) -> dict:
    return {"id": u.id, "nombre": u.nombre, "correo": u.correo, "tipo": u.tipo.value}


def dict_a_usuario(d: dict) -> Usuario:
    return Usuario(d["id"], d["nombre"], d["correo"], TipoUsuario(d["tipo"]))


def reserva_a_dict(r: Reserva) -> dict:
    return {"id": r.id, "espacio_id": r.espacio_id, "usuario_id": r.usuario_id,
            "fecha": r.fecha.isoformat(), "inicio": r.inicio.strftime("%H:%M"),
            "fin": r.fin.strftime("%H:%M"), "asistentes": r.asistentes, "estado": r.estado.value}


def dict_a_reserva(d: dict) -> Reserva:
    return Reserva(d["id"], d["espacio_id"], d["usuario_id"], date.fromisoformat(d["fecha"]),
                   time.fromisoformat(d["inicio"]), time.fromisoformat(d["fin"]),
                   d["asistentes"], EstadoReserva(d["estado"]))
