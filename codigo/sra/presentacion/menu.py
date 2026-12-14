# Capa de Presentación: menú de consola.
# Solo lee datos, llama a los servicios y muestra resultados (sin reglas de negocio).
from datetime import date, time
from typing import Callable

from sra.negocio.entidades import TipoEspacio, TipoUsuario
from sra.negocio.interfaces import IConstructorReporte
from sra.negocio.servicios import (ErrorNegocio, ServicioEspacios, ServicioReportes,
                                   ServicioReservas, ServicioUsuarios)

OPCIONES = """
========= SISTEMA DE RESERVAS ACADÉMICAS =========
 1. Listar espacios          7. Crear reserva
 2. Registrar espacio        8. Listar reservas
 3. Modificar espacio        9. Cancelar reserva
 4. Eliminar espacio        10. Clonar reserva
 5. Registrar usuario       11. Revisar reservas
 6. Listar usuarios         12. Reporte de uso
 0. Salir
=================================================="""


class Menu:
    def __init__(self, espacios: ServicioEspacios, usuarios: ServicioUsuarios,
                 reservas: ServicioReservas, reportes: ServicioReportes,
                 crear_reporte_consola: Callable[[], IConstructorReporte],
                 crear_reporte_archivo: Callable[[], IConstructorReporte]):
        self._espacios = espacios
        self._usuarios = usuarios
        self._reservas = reservas
        self._reportes = reportes
        self._reporte_consola = crear_reporte_consola
        self._reporte_archivo = crear_reporte_archivo
        self._acciones = {
            "1": self.listar_espacios, "2": self.registrar_espacio,
            "3": self.modificar_espacio, "4": self.eliminar_espacio,
            "5": self.registrar_usuario, "6": self.listar_usuarios,
            "7": self.crear_reserva, "8": self.listar_reservas,
            "9": self.cancelar_reserva, "10": self.clonar_reserva,
            "11": self.revisar_reservas, "12": self.reporte_uso,
        }

    # Ciclo principal del menú
    def iniciar(self) -> None:
        print("\nRevisando reservas vencidas...")
        self.revisar_reservas()
        while True:
            print(OPCIONES)
            opcion = input("Elija una opción: ").strip()
            if opcion == "0":
                print("¡Hasta luego!")
                break
            accion = self._acciones.get(opcion)
            if accion is None:
                print("Opción no válida.")
                continue
            try:
                accion()
            except ErrorNegocio as error:
                print(f"Error: {error}")

    # ---------- Espacios ----------
    def listar_espacios(self) -> None:
        print(f"\n{'ID':<4}{'Nombre':<24}{'Tipo':<13}{'Cap.':>5}  Horario")
        for e in self._espacios.listar():
            print(f"{e.id:<4}{e.nombre:<24}{e.tipo.value:<13}{e.capacidad:>5}  "
                  f"{e.apertura:%H:%M}-{e.cierre:%H:%M}")

    def registrar_espacio(self) -> None:
        e = self._espacios.registrar(*self._leer_datos_espacio())
        print(f"Espacio #{e.id} registrado: {e.nombre}.")

    def modificar_espacio(self) -> None:
        espacio_id = leer_entero("ID del espacio a modificar: ")
        e = self._espacios.modificar(espacio_id, *self._leer_datos_espacio())
        print(f"Espacio #{e.id} modificado.")

    def eliminar_espacio(self) -> None:
        espacio_id = leer_entero("ID del espacio a eliminar: ")
        self._espacios.eliminar(espacio_id)
        print(f"Espacio #{espacio_id} eliminado.")

    def _leer_datos_espacio(self) -> tuple:
        nombre = input("Nombre: ")
        tipo = leer_opcion("Tipo", TipoEspacio)
        capacidad = leer_entero("Capacidad: ")
        apertura = leer_hora("Hora de apertura (HH:MM): ")
        cierre = leer_hora("Hora de cierre (HH:MM): ")
        return nombre, tipo, capacidad, apertura, cierre

    # ---------- Usuarios ----------
    def registrar_usuario(self) -> None:
        nombre = input("Nombre: ")
        correo = input("Correo: ")
        tipo = leer_opcion("Tipo", TipoUsuario)
        u = self._usuarios.registrar(nombre, correo, tipo)
        print(f"Usuario #{u.id} registrado: {u.nombre} ({u.tipo.value}).")

    def listar_usuarios(self) -> None:
        print(f"\n{'ID':<4}{'Nombre':<22}{'Tipo':<12}Correo")
        for u in self._usuarios.listar():
            print(f"{u.id:<4}{u.nombre:<22}{u.tipo.value:<12}{u.correo}")

    # ---------- Reservas ----------
    def crear_reserva(self) -> None:
        usuario_id = leer_entero("ID del usuario: ")
        espacio_id = leer_entero("ID del espacio: ")
        fecha = leer_fecha("Fecha (AAAA-MM-DD): ")
        inicio = leer_hora("Hora de inicio (HH:MM): ")
        fin = leer_hora("Hora de fin (HH:MM): ")
        asistentes = leer_entero("Cantidad de asistentes: ")
        r = self._reservas.crear(usuario_id, espacio_id, fecha, inicio, fin, asistentes)
        print(f"Reserva #{r.id} creada.")

    def listar_reservas(self) -> None:
        espacios = {e.id: e.nombre for e in self._espacios.listar()}
        usuarios = {u.id: u.nombre for u in self._usuarios.listar()}
        print(f"\n{'ID':<4}{'Espacio':<22}{'Usuario':<20}{'Fecha':<12}{'Horario':<13}"
              f"{'Asist.':>6}  Estado")
        for r in self._reservas.listar():
            print(f"{r.id:<4}{espacios.get(r.espacio_id, '?'):<22}"
                  f"{usuarios.get(r.usuario_id, '?'):<20}{r.fecha.isoformat():<12}"
                  f"{r.inicio:%H:%M}-{r.fin:%H:%M}  {r.asistentes:>6}  {r.estado.value}")

    def cancelar_reserva(self) -> None:
        r = self._reservas.cancelar(leer_entero("ID de la reserva a cancelar: "))
        print(f"Reserva #{r.id} cancelada.")

    def clonar_reserva(self) -> None:
        reserva_id = leer_entero("ID de la reserva a clonar: ")
        fecha = leer_fecha("Nueva fecha (AAAA-MM-DD): ")
        r = self._reservas.clonar(reserva_id, fecha)
        print(f"Reserva #{reserva_id} clonada como #{r.id} para el {r.fecha}.")

    def revisar_reservas(self) -> None:
        vencidas = self._reservas.revisar_vencidas()
        print(f"{len(vencidas)} reserva(s) vencida(s) encontrada(s).")

    def reporte_uso(self) -> None:
        print(self._reportes.generar(self._reporte_consola()))
        if input("¿Guardar también en archivo? (s/n): ").strip().lower() == "s":
            print(self._reportes.generar(self._reporte_archivo()))


# ---------- Lectura segura de datos (se repite hasta que sea válida) ----------
def leer_entero(mensaje: str) -> int:
    while True:
        texto = input(mensaje).strip()
        if texto.isdigit():
            return int(texto)
        print("Escriba un número entero.")


def leer_fecha(mensaje: str) -> date:
    while True:
        try:
            return date.fromisoformat(input(mensaje).strip())
        except ValueError:
            print("Fecha no válida. Use el formato AAAA-MM-DD.")


def leer_hora(mensaje: str) -> time:
    while True:
        try:
            return time.fromisoformat(input(mensaje).strip())
        except ValueError:
            print("Hora no válida. Use el formato HH:MM.")


def leer_opcion(mensaje: str, enumeracion):
    valores = [x.value for x in enumeracion]
    while True:
        texto = input(f"{mensaje} ({'/'.join(valores)}): ").strip().lower()
        if texto in valores:
            return enumeracion(texto)
        print("Opción no válida.")
