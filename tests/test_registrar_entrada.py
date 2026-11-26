import pytest

from app.errores import CantidadInvalidaError, ProductoInvalidoError
from app.registrar_entrada import registrar_entrada


@pytest.mark.parametrize(
    "cantidad, esperado",
    [
        # Una unidad es la cantidad positiva mínima; 10 + 1 = 11.
        (
            1,
            {
                "producto": {"id": 7, "cantidad_actual": 11},
                "movimiento": {
                    "producto_id": 7,
                    "tipo": "entrada",
                    "cantidad": 1,
                },
            },
        ),
        # Diez unidades son una entrada normal; 10 + 10 = 20.
        (
            10,
            {
                "producto": {"id": 7, "cantidad_actual": 20},
                "movimiento": {
                    "producto_id": 7,
                    "tipo": "entrada",
                    "cantidad": 10,
                },
            },
        ),
        # Mil unidades son una entrada grande válida; 10 + 1000 = 1010.
        (
            1000,
            {
                "producto": {"id": 7, "cantidad_actual": 1010},
                "movimiento": {
                    "producto_id": 7,
                    "tipo": "entrada",
                    "cantidad": 1000,
                },
            },
        ),
    ],
    ids=["uno-limite", "diez-normal", "mil-grande"],
)
def test_registrar_entrada_cantidades_validas(cantidad, esperado):
    producto = {"id": 7, "cantidad_actual": 10}
    assert registrar_entrada(producto, cantidad) == esperado


@pytest.mark.parametrize(
    "cantidad",
    [
        # Cero es el límite no positivo y no se permite.
        0,
        # Un entero negativo no es una cantidad positiva.
        -1,
        # Un decimal no es un entero.
        2.5,
        # El texto numérico no es un entero.
        "3",
        # None no es una cantidad entera.
        None,
        # True no debe aceptarse como entero.
        True,
        # False no debe aceptarse como entero.
        False,
    ],
    ids=[
        "cero-limite",
        "negativa",
        "decimal-2-5",
        "texto-3",
        "none",
        "bool-true",
        "bool-false",
    ],
)
def test_registrar_entrada_rechaza_cantidades_invalidas(cantidad):
    with pytest.raises(CantidadInvalidaError):
        registrar_entrada({"id": 7, "cantidad_actual": 10}, cantidad)


@pytest.mark.parametrize(
    "producto",
    [
        # None no es un diccionario de producto.
        None,
        # Un diccionario vacío no contiene las claves obligatorias.
        {},
        # Falta la clave cantidad_actual.
        {"id": 1},
        # Las existencias negativas no son válidas.
        {"id": 1, "cantidad_actual": -1},
    ],
    ids=[
        "producto-none",
        "producto-vacio",
        "producto-sin-cantidad-actual",
        "producto-existencias-negativas",
    ],
)
def test_registrar_entrada_rechaza_productos_invalidos(producto):
    with pytest.raises(ProductoInvalidoError):
        registrar_entrada(producto, 1)


def test_producto_invalido_prevalece_sobre_cantidad_invalida():
    with pytest.raises(ProductoInvalidoError):
        registrar_entrada({}, 0)


def test_producto_sin_existencias_recibe_ocho_unidades():
    assert registrar_entrada(
        {"id": 3, "cantidad_actual": 0},
        8,
    ) == {
        "producto": {"id": 3, "cantidad_actual": 8},
        "movimiento": {"producto_id": 3, "tipo": "entrada", "cantidad": 8},
    }


def test_registrar_entrada_devuelve_producto_y_movimiento_completos_sin_mutar_original():
    original = {
        "id": 7,
        "nombre": "Arroz",
        "cantidad_actual": 40,
        "stock_minimo": 5,
    }
    esperado = {
        "producto": {
            "id": 7,
            "nombre": "Arroz",
            "cantidad_actual": 43,
            "stock_minimo": 5,
        },
        "movimiento": {"producto_id": 7, "tipo": "entrada", "cantidad": 3},
    }

    assert registrar_entrada(original, 3) == esperado
    assert original == {
        "id": 7,
        "nombre": "Arroz",
        "cantidad_actual": 40,
        "stock_minimo": 5,
    }
