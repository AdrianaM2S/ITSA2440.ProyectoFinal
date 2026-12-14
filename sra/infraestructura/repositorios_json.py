# Persistencia en archivos JSON
import json
from pathlib import Path

from sra.infraestructura import conversion as cv
from sra.negocio.interfaces import (IRepositorioEspacios, IRepositorioReservas,
                                    IRepositorioUsuarios)


# DRY: la lógica de leer y escribir JSON está en una sola clase base
class _RepositorioJson:
    def __init__(self, ruta: Path, a_dict, de_dict):
        self._ruta = Path(ruta)
        self._a_dict = a_dict
        self._de_dict = de_dict

    def listar(self) -> list:
        if not self._ruta.exists():
            return []
        with open(self._ruta, encoding="utf-8") as archivo:
            return [self._de_dict(d) for d in json.load(archivo)]

    def buscar(self, id_: int):
        return next((x for x in self.listar() if x.id == id_), None)

    # Agrega el objeto o lo reemplaza si ya existe
    def guardar(self, objeto) -> None:
        objetos = [x for x in self.listar() if x.id != objeto.id] + [objeto]
        self._escribir(sorted(objetos, key=lambda x: x.id))

    def eliminar(self, id_: int) -> None:
        self._escribir([x for x in self.listar() if x.id != id_])

    def siguiente_id(self) -> int:
        return max((x.id for x in self.listar()), default=0) + 1

    def _escribir(self, objetos: list) -> None:
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        with open(self._ruta, "w", encoding="utf-8") as archivo:
            json.dump([self._a_dict(x) for x in objetos], archivo, indent=2, ensure_ascii=False)


class RepositorioEspaciosJson(_RepositorioJson, IRepositorioEspacios):
    def __init__(self, ruta: Path):
        super().__init__(ruta, cv.espacio_a_dict, cv.dict_a_espacio)


class RepositorioUsuariosJson(_RepositorioJson, IRepositorioUsuarios):
    def __init__(self, ruta: Path):
        super().__init__(ruta, cv.usuario_a_dict, cv.dict_a_usuario)


class RepositorioReservasJson(_RepositorioJson, IRepositorioReservas):
    def __init__(self, ruta: Path):
        super().__init__(ruta, cv.reserva_a_dict, cv.dict_a_reserva)
