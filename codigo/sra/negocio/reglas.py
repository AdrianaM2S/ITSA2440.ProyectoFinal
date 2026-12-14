# Reglas de negocio RN1–RN4.
# OCP: para agregar una regla nueva se crea otra clase, sin tocar ServicioReservas.
from abc import ABC, abstractmethod

from sra.negocio.entidades import Espacio, Reserva, Usuario

LIMITE_HORAS_ESTUDIANTE = 2


# Contrato común de todas las reglas
class IReglaReserva(ABC):
    codigo = ""

    # Devuelve un mensaje de error o None si la reserva cumple
    @abstractmethod
    def validar(self, reserva: Reserva, espacio: Espacio, usuario: Usuario,
                existentes: list[Reserva]) -> str | None: ...


# RN1: no puede solaparse con otra reserva activa del mismo espacio
class ReglaSinSolape(IReglaReserva):
    codigo = "RN1"

    def validar(self, reserva, espacio, usuario, existentes):
        for otra in existentes:
            if otra.id != reserva.id and otra.esta_activa() and reserva.se_solapa_con(otra):
                return (f"{espacio.nombre} ya está reservado el {otra.fecha} "
                        f"de {otra.inicio:%H:%M} a {otra.fin:%H:%M}.")
        return None


# RN2: los asistentes no pueden pasar la capacidad
class ReglaCapacidad(IReglaReserva):
    codigo = "RN2"

    def validar(self, reserva, espacio, usuario, existentes):
        if reserva.asistentes > espacio.capacidad:
            return f"{reserva.asistentes} asistentes superan la capacidad de {espacio.capacidad}."
        return None


# RN3: debe estar dentro del horario disponible del espacio
class ReglaHorario(IReglaReserva):
    codigo = "RN3"

    def validar(self, reserva, espacio, usuario, existentes):
        if reserva.inicio < espacio.apertura or reserva.fin > espacio.cierre:
            return (f"Fuera del horario disponible "
                    f"({espacio.apertura:%H:%M}–{espacio.cierre:%H:%M}).")
        return None


# RN4: un estudiante puede reservar máximo 2 horas
class ReglaLimiteHoras(IReglaReserva):
    codigo = "RN4"

    def validar(self, reserva, espacio, usuario, existentes):
        if usuario.es_estudiante() and reserva.duracion_horas() > LIMITE_HORAS_ESTUDIANTE:
            return f"Un estudiante puede reservar máximo {LIMITE_HORAS_ESTUDIANTE} horas."
        return None


# Lista de reglas que usa el sistema
def reglas_por_defecto() -> list[IReglaReserva]:
    return [ReglaSinSolape(), ReglaCapacidad(), ReglaHorario(), ReglaLimiteHoras()]
