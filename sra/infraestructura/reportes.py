# Builders concretos del reporte de uso (RF6)
from datetime import datetime
from pathlib import Path

from sra.negocio.interfaces import IConstructorReporte


# Arma el reporte como una tabla de texto para la consola
class ConstructorReporteConsola(IConstructorReporte):
    def __init__(self):
        self._lineas: list[str] = []

    def agregar_encabezado(self, titulo: str, periodo: str) -> None:
        self._lineas += [f"=== {titulo} ===", f"Período: {periodo}", "",
                         f"{'Espacio':<26}{'Reservas':>9}{'Ocupación':>12}", "-" * 47]

    def agregar_fila(self, espacio: str, reservas: int, ocupacion: float) -> None:
        self._lineas.append(f"{espacio:<26}{reservas:>9}{ocupacion:>11.1f}%")

    def agregar_total(self, total_reservas: int) -> None:
        self._lineas += ["-" * 47, f"{'Total':<26}{total_reservas:>9}"]

    def obtener_resultado(self) -> str:
        return "\n".join(self._lineas)


# Arma el mismo reporte y lo guarda en un archivo ("PDF simulado")
class ConstructorReporteArchivo(ConstructorReporteConsola):
    def __init__(self, ruta: Path):
        super().__init__()
        self._ruta = Path(ruta)

    def agregar_encabezado(self, titulo: str, periodo: str) -> None:
        self._lineas += ["SISTEMA DE RESERVAS ACADÉMICAS (SRA)",
                         f"Generado: {datetime.now():%Y-%m-%d %H:%M}", ""]
        super().agregar_encabezado(titulo, periodo)

    def obtener_resultado(self) -> str:
        self._ruta.parent.mkdir(parents=True, exist_ok=True)
        self._ruta.write_text(super().obtener_resultado(), encoding="utf-8")
        return f"Reporte guardado en {self._ruta}"
