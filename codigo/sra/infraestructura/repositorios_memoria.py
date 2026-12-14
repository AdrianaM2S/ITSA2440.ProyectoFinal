# Persistencia en memoria (se usa en las pruebas)
from sra.negocio.interfaces import (IRepositorioEspacios, IRepositorioReservas,
                                    IRepositorioUsuarios)


class _RepositorioMemoria:
    def __init__(self):
        self._datos = {}

    def listar(self) -> list:
        return list(self._datos.values())

    def buscar(self, id_: int):
        return self._datos.get(id_)

    def guardar(self, objeto) -> None:
        self._datos[objeto.id] = objeto

    def eliminar(self, id_: int) -> None:
        self._datos.pop(id_, None)

    def siguiente_id(self) -> int:
        return max(self._datos, default=0) + 1


class RepositorioEspaciosMemoria(_RepositorioMemoria, IRepositorioEspacios):
    pass


class RepositorioUsuariosMemoria(_RepositorioMemoria, IRepositorioUsuarios):
    pass


class RepositorioReservasMemoria(_RepositorioMemoria, IRepositorioReservas):
    pass
