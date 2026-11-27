from app.almacen import conectar, esta_bajo_minimo, listar_productos
from app.demo import cargar_demo


def test_cargar_demo_carga_diez_productos_en_base_vacia(tmp_path):
    con = conectar(str(tmp_path / "demo.db"))
    try:
        cargar_demo(con)
        productos = listar_productos(con)
        assert len(productos) == 10
        nombres = {p["nombre"] for p in productos}
        assert "Piña en almíbar" in nombres
        assert "Fríjol cargamanto 500 g" in nombres
        assert sum(esta_bajo_minimo(p) for p in productos) == 3
        assert all(p["precio"] > 0 for p in productos)
    finally:
        con.close()


def test_cargar_demo_ejecutada_dos_veces_no_duplica(tmp_path):
    con = conectar(str(tmp_path / "demo.db"))
    try:
        cargar_demo(con)
        cargar_demo(con)
        productos = listar_productos(con, incluir_inactivos=True)
        assert len(productos) == 10
    finally:
        con.close()
