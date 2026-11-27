"""Carga de datos iniciales de demostración para el minimercado."""
from app.almacen import conectar, crear_producto, listar_productos

PRODUCTOS_DEMO = [
    ("Arroz blanco 500 g", 18, 6, 2600),
    ("Fríjol cargamanto 500 g", 12, 4, 4800),
    ("Piña en almíbar", 3, 4, 7500),
    ("Panela redonda 500 g", 14, 5, 3200),
    ("Aceite vegetal 1 L", 5, 5, 11500),
    ("Leche entera 1 L", 20, 8, 4300),
    ("Huevos docena", 10, 4, 8400),
    ("Café molido 250 g", 2, 3, 9800),
    ("Azúcar morena 1 kg", 16, 5, 4500),
    ("Sal yodada 500 g", 22, 6, 1800),
]


def cargar_demo(conexion):
    """Carga 10 productos de tienda de barrio solo si la tabla productos está vacía."""
    if listar_productos(conexion, incluir_inactivos=True):
        return 0
    for nombre, cantidad_actual, stock_minimo, precio in PRODUCTOS_DEMO:
        crear_producto(conexion, nombre, cantidad_actual, stock_minimo, precio=precio)
    return len(PRODUCTOS_DEMO)


if __name__ == "__main__":
    con = conectar("inventario.db")
    try:
        creados = cargar_demo(con)
        print(f"Productos cargados: {creados}")
    finally:
        con.close()
