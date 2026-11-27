"""Persistencia del inventario y sus movimientos en SQLite."""
import sqlite3

from app.errores import ProductoInvalidoError
from app.registrar_entrada import registrar_entrada
from app.registrar_salida import registrar_salida

ESQUEMA = """
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    cantidad_actual INTEGER NOT NULL CHECK (cantidad_actual >= 0),
    stock_minimo INTEGER NOT NULL CHECK (stock_minimo >= 0),
    activo INTEGER NOT NULL DEFAULT 1,
    precio INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL REFERENCES productos(id),
    tipo TEXT NOT NULL,
    cantidad INTEGER NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def conectar(ruta):
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    conexion.executescript(ESQUEMA)
    info = conexion.execute("PRAGMA table_info(productos)")
    columnas = {fila["name"] for fila in info}
    with conexion:
        if "activo" not in columnas:
            conexion.execute(
                "ALTER TABLE productos ADD COLUMN activo INTEGER NOT NULL DEFAULT 1"
            )
        if "precio" not in columnas:
            conexion.execute(
                "ALTER TABLE productos ADD COLUMN precio INTEGER NOT NULL DEFAULT 0"
            )
    return conexion


def _entero_no_negativo(valor):
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= 0


def _validar_nombre(nombre):
    if not isinstance(nombre, str) or not nombre.strip():
        raise ProductoInvalidoError()
    return nombre.strip()


def _obtener_producto(conexion, producto_id):
    fila = conexion.execute(
        "SELECT * FROM productos WHERE id = ?", (producto_id,)
    ).fetchone()
    if fila is None:
        raise ProductoInvalidoError()
    return dict(fila)


def crear_producto(conexion, nombre, cantidad_actual, stock_minimo, precio=0):
    """Crea un producto. Nombre no vacío; existencias, mínimo y precio enteros >= 0."""
    nombre_limpio = _validar_nombre(nombre)
    if (
        not _entero_no_negativo(cantidad_actual)
        or not _entero_no_negativo(stock_minimo)
        or not _entero_no_negativo(precio)
    ):
        raise ProductoInvalidoError()
    with conexion:
        cursor = conexion.execute(
            "INSERT INTO productos (nombre, cantidad_actual, stock_minimo, precio) "
            "VALUES (?, ?, ?, ?)",
            (nombre_limpio, cantidad_actual, stock_minimo, precio),
        )
    return cursor.lastrowid


def editar_producto(conexion, producto_id, nombre, stock_minimo, precio):
    """Actualiza nombre, stock_minimo y precio de un producto sin tocar existencias."""
    nombre_limpio = _validar_nombre(nombre)
    if not _entero_no_negativo(stock_minimo) or not _entero_no_negativo(precio):
        raise ProductoInvalidoError()
    _obtener_producto(conexion, producto_id)
    with conexion:
        conexion.execute(
            "UPDATE productos "
            "SET nombre = ?, stock_minimo = ?, precio = ? WHERE id = ?",
            (nombre_limpio, stock_minimo, precio, producto_id),
        )


def _cambiar_estado(conexion, producto_id, activo):
    _obtener_producto(conexion, producto_id)
    with conexion:
        conexion.execute(
            "UPDATE productos SET activo = ? WHERE id = ?",
            (activo, producto_id),
        )


def desactivar_producto(conexion, producto_id):
    """Desactiva un producto conservando su fila y su historial."""
    _cambiar_estado(conexion, producto_id, 0)


def reactivar_producto(conexion, producto_id):
    """Reactiva un producto previamente desactivado."""
    _cambiar_estado(conexion, producto_id, 1)


def listar_productos(conexion, busqueda="", incluir_inactivos=False):
    patron = f"%{busqueda.strip()}%"
    if incluir_inactivos:
        consulta = (
            "SELECT * FROM productos WHERE nombre LIKE ? "
            "ORDER BY nombre COLLATE NOCASE"
        )
    else:
        consulta = (
            "SELECT * FROM productos WHERE nombre LIKE ? AND activo = 1 "
            "ORDER BY nombre COLLATE NOCASE"
        )
    filas = conexion.execute(consulta, (patron,)).fetchall()
    return [dict(fila) for fila in filas]


def esta_bajo_minimo(producto):
    """Regla propuesta (confirmar con el cliente): alerta si existencias <= mínimo."""
    return producto["cantidad_actual"] <= producto["stock_minimo"]


def _registrar_movimiento(conexion, producto_id, cantidad, aplicar_regla):
    producto = _obtener_producto(conexion, producto_id)
    if not producto["activo"]:
        raise ProductoInvalidoError()
    resultado = aplicar_regla(producto, cantidad)
    with conexion:
        conexion.execute(
            "UPDATE productos SET cantidad_actual = ? WHERE id = ?",
            (resultado["producto"]["cantidad_actual"], producto_id),
        )
        conexion.execute(
            "INSERT INTO movimientos (producto_id, tipo, cantidad) VALUES (?, ?, ?)",
            (producto_id, resultado["movimiento"]["tipo"], cantidad),
        )
    return resultado


def salida_de_producto(conexion, producto_id, cantidad):
    """Aplica registrar_salida al producto guardado y persiste todo."""
    return _registrar_movimiento(conexion, producto_id, cantidad, registrar_salida)


def entrada_de_producto(conexion, producto_id, cantidad):
    """Aplica registrar_entrada al producto guardado y persiste todo."""
    return _registrar_movimiento(conexion, producto_id, cantidad, registrar_entrada)


def ultimos_movimientos(conexion, limite=8):
    filas = conexion.execute(
        "SELECT datetime(m.fecha, 'localtime') AS fecha, p.nombre, m.tipo, m.cantidad "
        "FROM movimientos m "
        "JOIN productos p ON p.id = m.producto_id ORDER BY m.id DESC LIMIT ?",
        (limite,),
    ).fetchall()
    return [dict(fila) for fila in filas]
