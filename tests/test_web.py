import pytest

from app.web import create_app


@pytest.fixture
def cliente(tmp_path):
    app = create_app(str(tmp_path / "prueba.db"))
    return app.test_client()


def _crear(cliente, nombre, existencias, minimo):
    return cliente.post(
        "/producto",
        data={"nombre": nombre, "cantidad_actual": existencias, "stock_minimo": minimo},
        follow_redirects=True,
    )


def test_producto_nuevo_aparece_en_la_pantalla(cliente):
    respuesta = _crear(cliente, "Fríjol cargamanto", 30, 5)
    texto = respuesta.get_data(as_text=True)
    assert "Producto creado." in texto  # mensaje de éxito
    assert "Fríjol cargamanto" in texto  # tilde y ñ se muestran bien


def test_salida_descuenta_y_deja_el_movimiento(cliente):
    _crear(cliente, "Arroz", 30, 5)
    respuesta = cliente.post("/salida", data={"producto_id": 1, "cantidad": 5}, follow_redirects=True)
    texto = respuesta.get_data(as_text=True)
    assert "Quedan 25 unidades." in texto  # 30 - 5 = 25
    assert "salida de 5" in texto  # aparece en últimos movimientos


@pytest.mark.parametrize(
    "existencias, cantidad, mensaje",
    [
        (10, 11, "No hay suficientes existencias"),  # 11 > 10: supera por una unidad
        (10, 0, "mayor que cero"),                    # límite: cero no es válido
        (10, "abc", "mayor que cero"),                # texto no es un entero
    ],
)
def test_salida_invalida_muestra_error_y_no_cambia_el_stock(cliente, existencias, cantidad, mensaje):
    _crear(cliente, "Arroz", existencias, 2)
    respuesta = cliente.post("/salida", data={"producto_id": 1, "cantidad": cantidad}, follow_redirects=True)
    texto = respuesta.get_data(as_text=True)
    assert mensaje in texto
    assert "Todavía no hay movimientos." in texto  # nada se guardó


def test_producto_con_existencias_en_el_minimo_se_marca_como_bajo(cliente):
    _crear(cliente, "Panela", 5, 5)  # límite: 5 <= 5 -> alerta
    _crear(cliente, "Aceite", 6, 5)  # 6 > 5 -> sin alerta
    texto = cliente.get("/").get_data(as_text=True)
    assert texto.count("Bajo mínimo") == 1
    assert "1 por debajo del mínimo" in texto


def test_producto_invalido_no_se_crea(cliente):
    respuesta = _crear(cliente, "   ", 5, 2)  # nombre vacío
    texto = respuesta.get_data(as_text=True)
    assert "Revisa el producto" in texto
    assert "0 productos" in texto
