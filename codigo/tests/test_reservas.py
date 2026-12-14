# Pruebas de la lógica de reservas (RN1–RN4, RF3, RF4, RF5)
from datetime import date, time

import pytest

from sra.negocio.entidades import EstadoReserva
from sra.negocio.servicios import ReservaRechazada
from tests.conftest import FECHA


def test_crear_reserva_valida_se_guarda(ctx):
    reserva = ctx.servicio.crear(1, 1, FECHA, time(10), time(11), 4)
    assert ctx.reservas.buscar(reserva.id) is not None


# RN1
def test_rn1_reserva_que_se_solapa_se_rechaza_y_alerta(ctx):
    ctx.servicio.crear(2, 1, FECHA, time(10), time(11, 30), 4)
    with pytest.raises(ReservaRechazada) as error:
        ctx.servicio.crear(1, 1, FECHA, time(11), time(12), 4)
    assert error.value.codigo == "RN1"
    assert ctx.notificador.mensajes[0][1] == "Conflicto de reserva"


# RN1: una reserva cancelada no bloquea el horario
def test_rn1_reserva_cancelada_no_cuenta(ctx):
    existente = ctx.servicio.crear(2, 1, FECHA, time(10), time(11, 30), 4)
    ctx.servicio.cancelar(existente.id)
    nueva = ctx.servicio.crear(1, 1, FECHA, time(11), time(12), 4)
    assert nueva.esta_activa()


# RN1: reservas seguidas (una termina cuando empieza la otra) sí se permiten
def test_rn1_reservas_contiguas_se_permiten(ctx):
    ctx.servicio.crear(2, 1, FECHA, time(10), time(11, 30), 4)
    nueva = ctx.servicio.crear(1, 1, FECHA, time(11, 30), time(12), 4)
    assert nueva.esta_activa()


# RN2
def test_rn2_asistentes_igual_a_capacidad_se_acepta(ctx):
    assert ctx.servicio.crear(2, 1, FECHA, time(10), time(11), 8)


def test_rn2_asistentes_sobre_capacidad_se_rechaza(ctx):
    with pytest.raises(ReservaRechazada) as error:
        ctx.servicio.crear(2, 1, FECHA, time(10), time(11), 9)
    assert error.value.codigo == "RN2"


# RN3
def test_rn3_reserva_antes_de_abrir_se_rechaza(ctx):
    with pytest.raises(ReservaRechazada) as error:
        ctx.servicio.crear(2, 1, FECHA, time(7, 30), time(9), 4)
    assert error.value.codigo == "RN3"


# RN4
def test_rn4_estudiante_mas_de_dos_horas_se_rechaza(ctx):
    with pytest.raises(ReservaRechazada) as error:
        ctx.servicio.crear(1, 1, FECHA, time(10), time(12, 30), 4)
    assert error.value.codigo == "RN4"


def test_rn4_personal_puede_mas_de_dos_horas(ctx):
    assert ctx.servicio.crear(2, 1, FECHA, time(10), time(13), 4)


# RF4 (Prototype)
def test_clonar_crea_reserva_nueva_sin_cambiar_original(ctx):
    original = ctx.servicio.crear(1, 1, FECHA, time(10), time(11), 4)
    copia = ctx.servicio.clonar(original.id, date(2026, 12, 17))
    assert copia.id != original.id
    assert copia.fecha == date(2026, 12, 17)
    assert ctx.reservas.buscar(original.id).fecha == FECHA


# RF5: vencimientos se avisan una sola vez
def test_revisar_vencidas_marca_y_avisa_una_vez(ctx):
    reserva = ctx.servicio.crear(1, 1, FECHA, time(10), time(11), 4)
    ctx.reloj.momento = ctx.reloj.momento.replace(hour=12)
    assert len(ctx.servicio.revisar_vencidas()) == 1
    assert ctx.reservas.buscar(reserva.id).estado == EstadoReserva.VENCIDA
    assert ctx.servicio.revisar_vencidas() == []
