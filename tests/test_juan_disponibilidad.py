"""Pruebas de SC-02: validación de fecha, consulta de disponibilidad y mensajes de error."""
import pytest
from src.repositorio import RepositorioReservas
from src.gestor_reservas import GestorReservas
from src.validadores import validar_fecha_no_vacia


def _gestor_demo():
    gestor = GestorReservas(RepositorioReservas())
    gestor.registrar_usuario("U01", "Juan", "juan@utmachala.edu.ec", "docente")
    gestor.registrar_recurso("LAB-01", "Laboratorio A", "laboratorio", 25)
    return gestor


def test_validar_fecha_no_vacia():
    assert validar_fecha_no_vacia("2026-12-08") is True
    assert validar_fecha_no_vacia("") is False
    assert validar_fecha_no_vacia("   ") is False
    assert validar_fecha_no_vacia(None) is False


def test_disponibilidad_sin_reservas_devuelve_todo_el_horario():
    gestor = _gestor_demo()
    assert gestor.consultar_disponibilidad("LAB-01", "2026-12-08") == [(7, 21)]


def test_disponibilidad_descuenta_reservas_activas():
    gestor = _gestor_demo()
    gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10)
    gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 12, 14)
    assert gestor.consultar_disponibilidad("LAB-01", "2026-12-08") == [(7, 8), (10, 12), (14, 21)]


def test_disponibilidad_ignora_reservas_canceladas_y_otras_fechas():
    gestor = _gestor_demo()
    res = gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 8, 10)
    gestor.crear_reserva("U01", "LAB-01", "2026-12-09", 9, 11)
    gestor.cancelar_reserva(res.id_reserva)
    assert gestor.consultar_disponibilidad("LAB-01", "2026-12-08") == [(7, 21)]


def test_disponibilidad_rechaza_fecha_vacia_y_recurso_inexistente():
    gestor = _gestor_demo()
    with pytest.raises(ValueError, match="obligatoria"):
        gestor.consultar_disponibilidad("LAB-01", "")
    with pytest.raises(ValueError, match="no existe"):
        gestor.consultar_disponibilidad("LAB-99", "2026-12-08")


def test_mensajes_de_error_indican_el_dato_que_fallo():
    gestor = _gestor_demo()
    with pytest.raises(ValueError, match="U77"):
        gestor.crear_reserva("U77", "LAB-01", "2026-12-08", 8, 10)
    with pytest.raises(ValueError, match="obligatoria"):
        gestor.crear_reserva("U01", "LAB-01", "", 8, 10)
    with pytest.raises(ValueError, match="no permitido"):
        gestor.crear_reserva("U01", "LAB-01", "2026-12-08", 6, 9)
