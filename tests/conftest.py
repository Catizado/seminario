import pytest

from app.errores import ExistenciasInsuficientesError


@pytest.fixture
def productos_sinteticos():
    return [
        (
            {
                "id": 101,
                "nombre": "Fríjol cargamanto 500 g",
                "cantidad_actual": 8,
                "stock_minimo": 2,
            },
            {
                "producto": {
                    "id": 101,
                    "nombre": "Fríjol cargamanto 500 g",
                    "cantidad_actual": 7,
                    "stock_minimo": 2,
                },
                "movimiento": {
                    "producto_id": 101,
                    "tipo": "salida",
                    "cantidad": 1,
                },
            },
        ),
        (
            {
                "id": 102,
                "nombre": "Piña en almíbar",
                "cantidad_actual": 6,
                "stock_minimo": 1,
            },
            {
                "producto": {
                    "id": 102,
                    "nombre": "Piña en almíbar",
                    "cantidad_actual": 5,
                    "stock_minimo": 1,
                },
                "movimiento": {
                    "producto_id": 102,
                    "tipo": "salida",
                    "cantidad": 1,
                },
            },
        ),
        (
            {
                "id": 103,
                "nombre": "Dulce 'Doña Rosa'",
                "cantidad_actual": 4,
                "stock_minimo": 1,
            },
            {
                "producto": {
                    "id": 103,
                    "nombre": "Dulce 'Doña Rosa'",
                    "cantidad_actual": 3,
                    "stock_minimo": 1,
                },
                "movimiento": {
                    "producto_id": 103,
                    "tipo": "salida",
                    "cantidad": 1,
                },
            },
        ),
        (
            {
                "id": 104,
                "nombre": "",
                "cantidad_actual": 2,
                "stock_minimo": 1,
            },
            {
                "producto": {
                    "id": 104,
                    "nombre": "",
                    "cantidad_actual": 1,
                    "stock_minimo": 1,
                },
                "movimiento": {
                    "producto_id": 104,
                    "tipo": "salida",
                    "cantidad": 1,
                },
            },
        ),
        (
            {
                "id": 105,
                "nombre": "Producto sin existencias",
                "cantidad_actual": 0,
                "stock_minimo": 0,
            },
            ExistenciasInsuficientesError,
        ),
    ]
