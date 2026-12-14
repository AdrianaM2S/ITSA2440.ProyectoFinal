# Prueba del reporte de uso (RF6, Builder)
from datetime import time

from sra.infraestructura.reportes import ConstructorReporteConsola
from sra.negocio.servicios import ServicioReportes
from tests.conftest import FECHA


def test_reporte_calcula_reservas_y_ocupacion(ctx):
    ctx.servicio.crear(2, 1, FECHA, time(8), time(13), 4)   # 5 h de 10 h disponibles
    texto = ServicioReportes(ctx.reservas, ctx.espacios).generar(ConstructorReporteConsola())
    assert "Sala A" in texto
    assert "50.0%" in texto
