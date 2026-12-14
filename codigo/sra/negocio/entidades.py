# Entidades del dominio: espacios, usuarios y reservas
import copy
from dataclasses import dataclass, field
from datetime import date, datetime, time
from enum import Enum


class TipoEspacio(Enum):
    SALA = "sala"
    LABORATORIO = "laboratorio"
    TUTORIA = "tutoria"


class TipoUsuario(Enum):
    ESTUDIANTE = "estudiante"
    PERSONAL = "personal"


class EstadoReserva(Enum):
    ACTIVA = "activa"
    CANCELADA = "cancelada"
    VENCIDA = "vencida"


# Espacio o servicio que se puede reservar (RF1)
@dataclass
class Espacio:
    id: int
    nombre: str
    tipo: TipoEspacio
    capacidad: int
    apertura: time
    cierre: time

    # Horas disponibles por día (se usa en el reporte de ocupación)
    def horas_por_dia(self) -> float:
        return _horas_entre(self.apertura, self.cierre)


# Persona que hace reservas (RF2)
@dataclass
class Usuario:
    id: int
    nombre: str
    correo: str
    tipo: TipoUsuario

    def es_estudiante(self) -> bool:
        return self.tipo == TipoUsuario.ESTUDIANTE


# Reserva de un espacio (RF3). Patrón Prototype: sabe clonarse (RF4)
@dataclass
class Reserva:
    id: int
    espacio_id: int
    usuario_id: int
    fecha: date
    inicio: time
    fin: time
    asistentes: int
    estado: EstadoReserva = field(default=EstadoReserva.ACTIVA)

    def duracion_horas(self) -> float:
        return _horas_entre(self.inicio, self.fin)

    def esta_activa(self) -> bool:
        return self.estado == EstadoReserva.ACTIVA

    # Indica si se cruza en horario con otra reserva (RN1)
    def se_solapa_con(self, otra: "Reserva") -> bool:
        return (self.espacio_id == otra.espacio_id and self.fecha == otra.fecha
                and self.inicio < otra.fin and otra.inicio < self.fin)

    # Indica si la hora de fin ya pasó
    def ya_termino(self, ahora: datetime) -> bool:
        return datetime.combine(self.fecha, self.fin) <= ahora

    # Prototype: crea una copia con id y fecha nuevos, en estado activa
    def clonar(self, nuevo_id: int, nueva_fecha: date) -> "Reserva":
        copia = copy.copy(self)
        copia.id = nuevo_id
        copia.fecha = nueva_fecha
        copia.estado = EstadoReserva.ACTIVA
        return copia


def _horas_entre(inicio: time, fin: time) -> float:
    minutos = (fin.hour * 60 + fin.minute) - (inicio.hour * 60 + inicio.minute)
    return minutos / 60
