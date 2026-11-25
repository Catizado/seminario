import pytest

from app.errores import (
    CantidadInvalidaError,
    ExistenciasInsuficientesError,
    ProductoInvalidoError,
)
from app.registrar_salida import (
    _validar_cantidad,
    _validar_existencias,
    _validar_producto,
    registrar_salida,
)


@pytest.mark.parametrize(
    ("producto", "error"),
    [
        # Diccionario completo con existencias positivas.
        ({"id": 1, "cantidad_actual": 30}, None),
        # Las existencias iguales a cero son válidas.
        ({"id": 1, "cantidad_actual": 0}, None),
        # Falta la clave obligatoria cantidad_actual.
        ({"id": 1}, ProductoInvalidoError),
        # Una lista no es un diccionario de producto.
        ([], ProductoInvalidoError),
    ],
    ids=[
        "producto-completo",
        "existencias-cero",
        "sin-cantidad-actual",
        "lista-no-dict",
    ],
)
def test_validar_producto(producto, error):
    if error is not None:
        with pytest.raises(error):
            _validar_producto(producto)
    else:
        assert _validar_producto(producto) is None


@pytest.mark.parametrize(
    ("cantidad", "error"),
    [
        # Uno es la cantidad positiva mínima permitida.
        (1, None),
        # Un entero positivo grande también es válido.
        (1000, None),
        # Cero es el límite no positivo.
        (0, CantidadInvalidaError),
        # Menos uno es un entero negativo.
        (-1, CantidadInvalidaError),
        # Menos tres es otro entero negativo.
        (-3, CantidadInvalidaError),
        # Un decimal no entero es inválido.
        (2.5, CantidadInvalidaError),
        # Un float integral sigue sin ser un entero.
        (2.0, CantidadInvalidaError),
        # El texto numérico no es un entero.
        ("3", CantidadInvalidaError),
        # None no es una cantidad entera.
        (None, CantidadInvalidaError),
        # True no debe aceptarse como entero.
        (True, CantidadInvalidaError),
        # False no debe aceptarse como entero.
        (False, CantidadInvalidaError),
    ],
    ids=[
        "uno-limite",
        "mil",
        "cero-limite",
        "menos-uno",
        "menos-tres",
        "decimal-2-5",
        "float-2-0",
        "texto-3",
        "none",
        "bool-true",
        "bool-false",
    ],
)
def test_validar_cantidad(cantidad, error):
    if error is not None:
        with pytest.raises(error):
            _validar_cantidad(cantidad)
    else:
        assert _validar_cantidad(cantidad) is None


@pytest.mark.parametrize(
    ("existencias", "cantidad", "error"),
    [
        # Una salida menor que las existencias es válida.
        (25, 24, None),
        # Una salida igual a las existencias es válida en el límite.
        (25, 25, None),
        # Una unidad por encima de las existencias no está permitida.
        (25, 26, ExistenciasInsuficientesError),
        # No se puede retirar una unidad de existencias en cero.
        (0, 1, ExistenciasInsuficientesError),
        # La única unidad disponible se puede retirar.
        (1, 1, None),
    ],
    ids=[
        "menor-que-existencias",
        "igual-a-existencias-limite",
        "mayor-que-existencias-limite",
        "cero-existencias",
        "una-existencia",
    ],
)
def test_validar_existencias(existencias, cantidad, error):
    producto = {"id": 1, "cantidad_actual": existencias}
    if error is not None:
        with pytest.raises(error):
            _validar_existencias(producto, cantidad)
    else:
        assert _validar_existencias(producto, cantidad) is None


@pytest.mark.parametrize(
    ("producto", "cantidad", "error", "esperado"),
    [
        # R1: un producto inválido se rechaza antes de considerar lo demás.
        ([], 1, ProductoInvalidoError, None),
        # R2: con producto válido, una cantidad cero es inválida.
        ({"id": 7, "cantidad_actual": 25}, 0, CantidadInvalidaError, None),
        # R3: una cantidad válida que supera las existencias da error.
        (
            {"id": 7, "cantidad_actual": 25},
            26,
            ExistenciasInsuficientesError,
            None,
        ),
        # R4: producto y cantidad válidos producen el resultado completo esperado.
        (
            {
                "id": 7,
                "nombre": "Arroz",
                "cantidad_actual": 40,
                "stock_minimo": 5,
            },
            3,
            None,
            {
                "producto": {
                    "id": 7,
                    "nombre": "Arroz",
                    "cantidad_actual": 37,
                    "stock_minimo": 5,
                },
                "movimiento": {
                    "producto_id": 7,
                    "tipo": "salida",
                    "cantidad": 3,
                },
            },
        ),
        # Producto y cantidad inválidos a la vez: prevalece el error de producto.
        ([], 0, ProductoInvalidoError, None),
        # Un decimal mayor que las existencias sigue siendo una cantidad inválida.
        (
            {"id": 7, "cantidad_actual": 25},
            30.5,
            CantidadInvalidaError,
            None,
        ),
        # True no se acepta como cantidad, aunque Python lo trate como entero.
        (
            {"id": 7, "cantidad_actual": 25},
            True,
            CantidadInvalidaError,
            None,
        ),
        # Retirar todo el inventario disponible deja existencias iguales a cero.
        (
            {"id": 7, "cantidad_actual": 25},
            25,
            None,
            {
                "producto": {"id": 7, "cantidad_actual": 0},
                "movimiento": {
                    "producto_id": 7,
                    "tipo": "salida",
                    "cantidad": 25,
                },
            },
        ),
    ],
    ids=[
        "R1-producto-invalido",
        "R2-cantidad-invalida",
        "R3-existencias-insuficientes",
        "R4-salida-valida-completa",
        "prioridad-producto-sobre-cantidad",
        "decimal-mayor-que-existencias",
        "bool-true",
        "salida-total",
    ],
)
def test_registrar_salida_reglas_y_prioridades(producto, cantidad, error, esperado):
    if error is not None:
        with pytest.raises(error):
            registrar_salida(producto, cantidad)
    else:
        assert registrar_salida(producto, cantidad) == esperado


def test_productos_sinteticos_conservan_resultados(productos_sinteticos):
    for producto, esperado in productos_sinteticos:
        if esperado is ExistenciasInsuficientesError:
            with pytest.raises(ExistenciasInsuficientesError):
                registrar_salida(producto, 1)
        else:
            assert registrar_salida(producto, 1) == esperado
