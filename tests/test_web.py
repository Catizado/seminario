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


def test_entrada_suma_y_deja_el_movimiento(cliente):
    _crear(cliente, "Arroz", 30, 5)
    respuesta = cliente.post(
        "/entrada",
        data={"producto_id": 1, "cantidad": 5},
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "Entrada registrada. Ahora hay 35 unidades." in texto
    assert "entrada de 5" in texto
    assert "Recibir" in texto
    assert "Sacar" in texto


def test_entrada_invalida_muestra_error_y_no_cambia_el_stock(cliente):
    _crear(cliente, "Arroz", 5, 2)
    respuesta = cliente.post(
        "/entrada",
        data={"producto_id": 1, "cantidad": 0},
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "La cantidad debe ser un entero mayor que cero." in texto
    assert "Arroz</td>\n            <td>$ 0</td>\n            <td>5</td>" in texto
    assert "Todavía no hay movimientos." in texto


def test_entrada_producto_inexistente_muestra_error_y_no_registra_movimiento(cliente):
    _crear(cliente, "Arroz", 5, 2)
    respuesta = cliente.post(
        "/entrada",
        data={"producto_id": 999, "cantidad": 1},
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "El producto no existe o no es válido." in texto
    assert "Arroz</td>\n            <td>$ 0</td>\n            <td>5</td>" in texto
    assert "Todavía no hay movimientos." in texto


def test_producto_en_minimo_deja_de_marcarse_al_recibir_una_unidad(cliente):
    _crear(cliente, "Panela", 5, 5)
    respuesta = cliente.post(
        "/entrada",
        data={"producto_id": 1, "cantidad": 1},
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "Entrada registrada. Ahora hay 6 unidades." in texto
    assert "1 producto · 0 por debajo del mínimo" in texto
    assert "Bajo mínimo" not in texto


@pytest.mark.parametrize(
    "nombres, esperado",
    [
        ([], "0 productos · 0 por debajo del mínimo"),                  # 0 usa plural
        (["Arroz"], "1 producto · 0 por debajo del mínimo"),            # 1 usa singular
        (["Arroz", "Panela"], "2 productos · 0 por debajo del mínimo"),  # 2 usa plural
    ],
)
def test_subtitulo_usa_singular_solo_para_un_producto(cliente, nombres, esperado):
    for nombre in nombres:
        _crear(cliente, nombre, 10, 2)
    texto = cliente.get("/").get_data(as_text=True)
    assert esperado in texto


def test_cada_fila_tiene_una_sola_casilla_de_cantidad(cliente):
    _crear(cliente, "Arroz", 10, 2)
    _crear(cliente, "Panela", 8, 2)
    texto = cliente.get("/").get_data(as_text=True)
    cuerpo_tabla = texto.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    filas = cuerpo_tabla.split("<tr ")[1:]
    assert len(filas) == 2
    for fila in filas:
        assert fila.count('name="cantidad"') == 1
        assert 'formaction="/salida"' in fila
        assert 'formaction="/entrada"' in fila


def test_editar_desde_pantalla_cambia_nombre_y_precio_formateado(cliente):
    _crear(cliente, "Café", 10, 2)
    respuesta = cliente.post(
        "/producto/1/editar",
        data={"nombre": "Café especial", "stock_minimo": 3, "precio": 12500},
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "Producto actualizado." in texto
    assert "Café especial" in texto
    assert "$ 12.500" in texto


def test_eliminar_oculta_producto_y_ver_desactivados_lo_muestra(cliente):
    _crear(cliente, "Panela", 8, 2)
    respuesta = cliente.post(
        "/producto/1/estado",
        data={"accion": "desactivar"},
        follow_redirects=True,
    )
    texto_activos = respuesta.get_data(as_text=True)
    assert "Panela" not in texto_activos

    texto_todos = cliente.get("/?ver_desactivados=1").get_data(as_text=True)
    assert "Panela" in texto_todos
    assert "Reactivar" in texto_todos


def test_producto_nuevo_con_precio_muestra_formato_colombiano(cliente):
    respuesta = cliente.post(
        "/producto",
        data={
            "nombre": "Arroz",
            "cantidad_actual": 10,
            "stock_minimo": 2,
            "precio": 3500,
        },
        follow_redirects=True,
    )
    texto = respuesta.get_data(as_text=True)
    assert "Producto creado." in texto
    assert "$ 3.500" in texto
