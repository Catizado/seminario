import sqlite3

import pytest

from app.almacen import (
    conectar,
    crear_producto,
    desactivar_producto,
    editar_producto,
    entrada_de_producto,
    listar_productos,
    reactivar_producto,
    salida_de_producto,
    ultimos_movimientos,
)
from app.errores import ProductoInvalidoError


@pytest.fixture
def db(tmp_path):
    conexion = conectar(str(tmp_path / "t.db"))
    yield conexion
    conexion.close()


def test_editar_producto_valido_y_conserva_existencias(db):
    pid = crear_producto(db, "Pina", 15, 4, precio=5000)
    editar_producto(db, pid, "Piña en almíbar", 8, 7500)
    [producto] = listar_productos(db)
    assert producto["nombre"] == "Piña en almíbar"
    assert producto["stock_minimo"] == 8
    assert producto["precio"] == 7500
    assert producto["cantidad_actual"] == 15


def test_editar_producto_recorta_espacios_del_nombre(db):
    pid = crear_producto(db, "Arroz", 10, 2, precio=3000)
    editar_producto(db, pid, "  Piña en almíbar  ", 3, 4500)
    [producto] = listar_productos(db)
    assert producto["nombre"] == "Piña en almíbar"


@pytest.mark.parametrize(
    "nombre",
    [
        "",     # cadena vacía
        "   ",  # solo espacios
    ],
)
def test_editar_producto_nombre_invalido(db, nombre):
    pid = crear_producto(db, "Arroz", 10, 2, precio=3000)
    with pytest.raises(ProductoInvalidoError):
        editar_producto(db, pid, nombre, 2, 3000)


@pytest.mark.parametrize(
    "stock_minimo, precio",
    [
        (0, 3000),  # stock_minimo en cero es válido
        (2, 0),     # precio en cero es válido
        (0, 0),     # ambos en cero son válidos
    ],
)
def test_editar_producto_admite_minimo_y_precio_cero(db, stock_minimo, precio):
    pid = crear_producto(db, "Panela", 10, 2, precio=2500)
    editar_producto(db, pid, "Panela", stock_minimo, precio)
    [producto] = listar_productos(db)
    assert producto["stock_minimo"] == stock_minimo
    assert producto["precio"] == precio


@pytest.mark.parametrize(
    "stock_minimo",
    [
        -1,    # negativo no permitido
        2.5,   # flotante no permitido
        "3",   # texto no es entero
        True,  # booleano no es válido aunque herede de int
    ],
)
def test_editar_producto_rechaza_stock_minimo_invalido(db, stock_minimo):
    pid = crear_producto(db, "Panela", 10, 2, precio=2500)
    with pytest.raises(ProductoInvalidoError):
        editar_producto(db, pid, "Panela", stock_minimo, 2500)


@pytest.mark.parametrize(
    "precio",
    [
        -1,    # negativo no permitido
        2.5,   # flotante no permitido
        "3",   # texto no es entero
        True,  # booleano no es válido aunque herede de int
    ],
)
def test_editar_producto_rechaza_precio_invalido(db, precio):
    pid = crear_producto(db, "Panela", 10, 2, precio=2500)
    with pytest.raises(ProductoInvalidoError):
        editar_producto(db, pid, "Panela", 2, precio)


def test_editar_desactivar_y_reactivar_producto_inexistente(db):
    with pytest.raises(ProductoInvalidoError):
        editar_producto(db, 999, "Inexistente", 1, 1000)
    with pytest.raises(ProductoInvalidoError):
        desactivar_producto(db, 999)
    with pytest.raises(ProductoInvalidoError):
        reactivar_producto(db, 999)


def test_desactivar_oculta_conserva_historial_y_reactivar_devuelve(db):
    pid = crear_producto(db, "Café", 20, 5, precio=12000)
    entrada_de_producto(db, pid, 5)
    salida_de_producto(db, pid, 3)

    desactivar_producto(db, pid)
    assert listar_productos(db) == []
    todos = listar_productos(db, incluir_inactivos=True)
    assert len(todos) == 1
    assert todos[0]["activo"] == 0
    assert todos[0]["cantidad_actual"] == 22

    movimientos = ultimos_movimientos(db)
    assert len(movimientos) == 2
    assert movimientos[0]["tipo"] == "salida"
    assert movimientos[0]["cantidad"] == 3
    assert movimientos[1]["tipo"] == "entrada"
    assert movimientos[1]["cantidad"] == 5

    reactivar_producto(db, pid)
    activos = listar_productos(db)
    assert len(activos) == 1
    assert activos[0]["activo"] == 1


def test_entrada_y_salida_sobre_producto_inactivo_fallan_sin_cambios(db):
    pid = crear_producto(db, "Leche", 12, 3, precio=4200)
    desactivar_producto(db, pid)

    with pytest.raises(ProductoInvalidoError):
        entrada_de_producto(db, pid, 4)
    with pytest.raises(ProductoInvalidoError):
        salida_de_producto(db, pid, 4)

    [producto] = listar_productos(db, incluir_inactivos=True)
    assert producto["cantidad_actual"] == 12
    assert ultimos_movimientos(db) == []


def test_migracion_de_esquema_viejo_conserva_datos_con_activo_1_y_precio_0(tmp_path):
    ruta = str(tmp_path / "t.db")
    vieja = sqlite3.connect(ruta)
    vieja.executescript(
        """
        CREATE TABLE productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            cantidad_actual INTEGER NOT NULL CHECK (cantidad_actual >= 0),
            stock_minimo INTEGER NOT NULL CHECK (stock_minimo >= 0)
        );
        CREATE TABLE movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL REFERENCES productos(id),
            tipo TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO productos (nombre, cantidad_actual, stock_minimo)
        VALUES ('Arroz', 25, 5);
        """
    )
    vieja.commit()
    vieja.close()

    conexion = conectar(ruta)
    conexion.close()
    conexion = conectar(ruta)
    try:
        [producto] = listar_productos(conexion)
        assert producto["nombre"] == "Arroz"
        assert producto["cantidad_actual"] == 25
        assert producto["stock_minimo"] == 5
        assert producto["activo"] == 1
        assert producto["precio"] == 0
    finally:
        conexion.close()
