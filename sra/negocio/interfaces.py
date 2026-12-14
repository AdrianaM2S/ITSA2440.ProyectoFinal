# Interfaces que define la capa de Negocio (DIP).
# La capa de Infraestructura las implementa.
from abc import ABC, abstractmethod
from datetime import datetime

from sra.negocio.entidades import Espacio, Reserva, Usuario


# Guardar y buscar espacios
class IRepositorioEspacios(ABC):
    @abstractmethod
    def listar(self) -> list[Espacio]: ...

    @abstractmethod
    def buscar(self, espacio_id: int) -> Espacio | None: ...

    @abstractmethod
    def guardar(self, espacio: Espacio) -> None: ...

    @abstractmethod
    def eliminar(self, espacio_id: int) -> None: ...

    @abstractmethod
    def siguiente_id(self) -> int: ...


# Guardar y buscar usuarios
class IRepositorioUsuarios(ABC):
    @abstractmethod
    def listar(self) -> list[Usuario]: ...

    @abstractmethod
    def buscar(self, usuario_id: int) -> Usuario | None: ...

    @abstractmethod
    def guardar(self, usuario: Usuario) -> None: ...

    @abstractmethod
    def siguiente_id(self) -> int: ...


# Guardar y buscar reservas
class IRepositorioReservas(ABC):
    @abstractmethod
    def listar(self) -> list[Reserva]: ...

    @abstractmethod
    def buscar(self, reserva_id: int) -> Reserva | None: ...

    @abstractmethod
    def guardar(self, reserva: Reserva) -> None: ...

    @abstractmethod
    def siguiente_id(self) -> int: ...


# Observer: cualquier canal que quiera recibir alertas (consola, correo...)
class INotificador(ABC):
    @abstractmethod
    def notificar(self, destino: str, asunto: str, mensaje: str) -> None: ...


# Da la fecha y hora actual (permite probar vencimientos sin esperar)
class IReloj(ABC):
    @abstractmethod
    def ahora(self) -> datetime: ...


# Builder: pasos para armar el reporte de uso (RF6)
class IConstructorReporte(ABC):
    @abstractmethod
    def agregar_encabezado(self, titulo: str, periodo: str) -> None: ...

    @abstractmethod
    def agregar_fila(self, espacio: str, reservas: int, ocupacion: float) -> None: ...

    @abstractmethod
    def agregar_total(self, total_reservas: int) -> None: ...

    @abstractmethod
    def obtener_resultado(self) -> str: ...
