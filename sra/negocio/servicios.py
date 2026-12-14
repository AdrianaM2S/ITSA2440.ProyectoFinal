# Servicios de la capa de Negocio.
# DIP: todos reciben interfaces por el constructor; ninguno crea sus dependencias.
from datetime import date, time

from sra.negocio.entidades import (EstadoReserva, Espacio, Reserva, TipoEspacio,
                                   TipoUsuario, Usuario)
from sra.negocio.interfaces import (IConstructorReporte, INotificador, IReloj,
                                    IRepositorioEspacios, IRepositorioReservas,
                                    IRepositorioUsuarios)
from sra.negocio.reglas import IReglaReserva


# Error que ve el usuario cuando una operación no se puede hacer
class ErrorNegocio(Exception):
    pass


# Reserva rechazada por una regla (guarda el código de la regla)
class ReservaRechazada(ErrorNegocio):
    def __init__(self, codigo: str, mensaje: str):
        super().__init__(f"[{codigo}] {mensaje}")
        self.codigo = codigo


# Observer (sujeto): avisa a todos los notificadores suscritos (RF5)
class ServicioAlertas:
    def __init__(self):
        self._suscriptores: list[INotificador] = []

    def suscribir(self, notificador: INotificador) -> None:
        self._suscriptores.append(notificador)

    def notificar(self, destino: str, asunto: str, mensaje: str) -> None:
        for suscriptor in self._suscriptores:
            suscriptor.notificar(destino, asunto, mensaje)


# RF1: registrar, modificar, eliminar y listar espacios
class ServicioEspacios:
    def __init__(self, espacios: IRepositorioEspacios, reservas: IRepositorioReservas):
        self._espacios = espacios
        self._reservas = reservas

    def listar(self) -> list[Espacio]:
        return self._espacios.listar()

    def registrar(self, nombre: str, tipo: TipoEspacio, capacidad: int,
                  apertura: time, cierre: time) -> Espacio:
        _validar_espacio(nombre, capacidad, apertura, cierre)
        espacio = Espacio(self._espacios.siguiente_id(), nombre.strip(), tipo,
                          capacidad, apertura, cierre)
        self._espacios.guardar(espacio)
        return espacio

    def modificar(self, espacio_id: int, nombre: str, tipo: TipoEspacio,
                  capacidad: int, apertura: time, cierre: time) -> Espacio:
        self._obtener(espacio_id)
        _validar_espacio(nombre, capacidad, apertura, cierre)
        espacio = Espacio(espacio_id, nombre.strip(), tipo, capacidad, apertura, cierre)
        self._espacios.guardar(espacio)
        return espacio

    # Decisión: no se elimina un espacio que tiene reservas activas
    def eliminar(self, espacio_id: int) -> None:
        self._obtener(espacio_id)
        if any(r.espacio_id == espacio_id and r.esta_activa() for r in self._reservas.listar()):
            raise ErrorNegocio("No se puede eliminar: el espacio tiene reservas activas.")
        self._espacios.eliminar(espacio_id)

    def _obtener(self, espacio_id: int) -> Espacio:
        espacio = self._espacios.buscar(espacio_id)
        if espacio is None:
            raise ErrorNegocio(f"No existe el espacio {espacio_id}.")
        return espacio


# RF2: registrar y listar usuarios
class ServicioUsuarios:
    def __init__(self, usuarios: IRepositorioUsuarios):
        self._usuarios = usuarios

    def listar(self) -> list[Usuario]:
        return self._usuarios.listar()

    def registrar(self, nombre: str, correo: str, tipo: TipoUsuario) -> Usuario:
        if not nombre.strip():
            raise ErrorNegocio("El nombre no puede estar vacío.")
        if "@" not in correo:
            raise ErrorNegocio("El correo no es válido.")
        usuario = Usuario(self._usuarios.siguiente_id(), nombre.strip(), correo.strip(), tipo)
        self._usuarios.guardar(usuario)
        return usuario


# RF3, RF4 y RF5: crear, listar, cancelar, clonar y revisar reservas
class ServicioReservas:
    def __init__(self, reservas: IRepositorioReservas, espacios: IRepositorioEspacios,
                 usuarios: IRepositorioUsuarios, reglas: list[IReglaReserva],
                 alertas: ServicioAlertas, reloj: IReloj):
        self._reservas = reservas
        self._espacios = espacios
        self._usuarios = usuarios
        self._reglas = reglas
        self._alertas = alertas
        self._reloj = reloj

    def listar(self) -> list[Reserva]:
        return self._reservas.listar()

    def crear(self, usuario_id: int, espacio_id: int, fecha: date, inicio: time,
              fin: time, asistentes: int) -> Reserva:
        reserva = Reserva(self._reservas.siguiente_id(), espacio_id, usuario_id,
                          fecha, inicio, fin, asistentes)
        return self._validar_y_guardar(reserva)

    # Decisión: cancelar cambia el estado (no borra) para conservar el historial
    def cancelar(self, reserva_id: int) -> Reserva:
        reserva = self._obtener(reserva_id)
        if not reserva.esta_activa():
            raise ErrorNegocio(f"La reserva {reserva_id} no está activa.")
        reserva.estado = EstadoReserva.CANCELADA
        self._reservas.guardar(reserva)
        return reserva

    # RF4 (Prototype): copia la reserva a otra fecha y la vuelve a validar
    def clonar(self, reserva_id: int, nueva_fecha: date) -> Reserva:
        original = self._obtener(reserva_id)
        copia = original.clonar(self._reservas.siguiente_id(), nueva_fecha)
        return self._validar_y_guardar(copia)

    # RF5: marca como vencidas las reservas activas cuya hora de fin ya pasó
    # y avisa una sola vez (al cambiar a "vencida" ya no se vuelve a avisar)
    def revisar_vencidas(self) -> list[Reserva]:
        ahora = self._reloj.ahora()
        vencidas = [r for r in self._reservas.listar() if r.esta_activa() and r.ya_termino(ahora)]
        for reserva in vencidas:
            reserva.estado = EstadoReserva.VENCIDA
            self._reservas.guardar(reserva)
            usuario = self._usuarios.buscar(reserva.usuario_id)
            espacio = self._espacios.buscar(reserva.espacio_id)
            self._alertas.notificar(
                usuario.correo, "Reserva vencida",
                f"La reserva #{reserva.id} de {espacio.nombre} ({reserva.fecha} "
                f"{reserva.inicio:%H:%M}–{reserva.fin:%H:%M}) venció.")
        return vencidas

    # DRY: crear y clonar usan la misma validación
    def _validar_y_guardar(self, reserva: Reserva) -> Reserva:
        espacio = self._espacios.buscar(reserva.espacio_id)
        usuario = self._usuarios.buscar(reserva.usuario_id)
        if espacio is None or usuario is None:
            raise ErrorNegocio("El espacio o el usuario no existe.")
        if reserva.fin <= reserva.inicio:
            raise ErrorNegocio("La hora de fin debe ser después de la hora de inicio.")
        if reserva.asistentes < 1:
            raise ErrorNegocio("Debe haber al menos un asistente.")
        self._aplicar_reglas(reserva, espacio, usuario)
        self._reservas.guardar(reserva)
        return reserva

    def _aplicar_reglas(self, reserva: Reserva, espacio: Espacio, usuario: Usuario) -> None:
        existentes = self._reservas.listar()
        for regla in self._reglas:
            error = regla.validar(reserva, espacio, usuario, existentes)
            if error:
                if regla.codigo == "RN1":
                    self._alertas.notificar(usuario.correo, "Conflicto de reserva", error)
                raise ReservaRechazada(regla.codigo, error)

    def _obtener(self, reserva_id: int) -> Reserva:
        reserva = self._reservas.buscar(reserva_id)
        if reserva is None:
            raise ErrorNegocio(f"No existe la reserva {reserva_id}.")
        return reserva


# RF6 (Builder - Director): decide el orden de los pasos del reporte.
# Ocupación = horas reservadas / (horas disponibles por día x días del período) x 100.
# Período = días que tienen al menos una reserva no cancelada.
class ServicioReportes:
    def __init__(self, reservas: IRepositorioReservas, espacios: IRepositorioEspacios):
        self._reservas = reservas
        self._espacios = espacios

    def generar(self, constructor: IConstructorReporte) -> str:
        validas = [r for r in self._reservas.listar() if r.estado != EstadoReserva.CANCELADA]
        dias = sorted({r.fecha for r in validas})
        periodo = f"{dias[0]} a {dias[-1]} ({len(dias)} día(s))" if dias else "sin reservas"
        constructor.agregar_encabezado("Reporte de uso de espacios", periodo)
        for espacio in self._espacios.listar():
            del_espacio = [r for r in validas if r.espacio_id == espacio.id]
            horas = sum(r.duracion_horas() for r in del_espacio)
            disponibles = espacio.horas_por_dia() * len(dias)
            ocupacion = horas / disponibles * 100 if disponibles else 0.0
            constructor.agregar_fila(espacio.nombre, len(del_espacio), ocupacion)
        constructor.agregar_total(len(validas))
        return constructor.obtener_resultado()


def _validar_espacio(nombre: str, capacidad: int, apertura: time, cierre: time) -> None:
    if not nombre.strip():
        raise ErrorNegocio("El nombre no puede estar vacío.")
    if capacidad < 1:
        raise ErrorNegocio("La capacidad debe ser mayor que 0.")
    if cierre <= apertura:
        raise ErrorNegocio("La hora de cierre debe ser después de la apertura.")
