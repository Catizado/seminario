"""Hora local de los últimos movimientos (cierra el hueco de la mutación e)."""
import os
import time

import pytest

from app import almacen

FECHA_UTC = "2026-01-15 15:00:00"
# Colombia es UTC-5 todo el año: 15:00 UTC son las 10:00 locales.
FECHA_LOCAL_ESPERADA = "2026-01-15 10:00:00"
SEGUNDOS_UTC_MENOS_5 = 18000  # time.timezone usa el signo inverso


@pytest.fixture
def huso_colombia():
    """Fija el huso America/Bogota; en Windows solo si el sistema ya está en UTC-5."""
    if hasattr(time, "tzset"):
        anterior = os.environ.get("TZ")
        os.environ["TZ"] = "America/Bogota"
        time.tzset()
        yield
        if anterior is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = anterior
        time.tzset()
    elif time.timezone == SEGUNDOS_UTC_MENOS_5:
        yield
    else:
        pytest.skip("Huso del sistema distinto de UTC-5 y sin time.tzset")


def test_ultimos_movimientos_muestra_la_hora_local(huso_colombia):
    conexion = almacen.conectar(":memory:")
    producto = almacen.crear_producto(conexion, "Arroz", 10, 2)
    producto_id = producto["id"] if isinstance(producto, dict) else producto
    conexion.execute(
        "INSERT INTO movimientos (producto_id, tipo, cantidad, fecha) "
        "VALUES (?, 'salida', 1, ?)",
        (producto_id, FECHA_UTC),
    )
    conexion.commit()

    movimientos = almacen.ultimos_movimientos(conexion)

    assert movimientos[0]["fecha"] == FECHA_LOCAL_ESPERADA
