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
    stock_minimo INTEGER NOT NULL CHECK (stock_minimo >= 0)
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
    return conexion


def _entero_no_negativo(valor):
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= 0


def crear_producto(conexion, nombre, cantidad_actual, stock_minimo):
    """Crea un producto. Nombre no vacío; existencias y mínimo enteros >= 0."""
    if not isinstance(nombre, str) or not nombre.strip():
        raise ProductoInvalidoError()
    if not _entero_no_negativo(cantidad_actual) or not _entero_no_negativo(stock_minimo):
        raise ProductoInvalidoError()
    with conexion:
        cursor = conexion.execute(
            "INSERT INTO productos (nombre, cantidad_actual, stock_minimo) VALUES (?, ?, ?)",
            (nombre.strip(), cantidad_actual, stock_minimo),
        )
    return cursor.lastrowid


def listar_productos(conexion, busqueda=""):
    patron = f"%{busqueda.strip()}%"
    filas = conexion.execute(
        "SELECT * FROM productos WHERE nombre LIKE ? ORDER BY nombre COLLATE NOCASE",
        (patron,),
    ).fetchall()
    return [dict(fila) for fila in filas]


def esta_bajo_minimo(producto):
    """Regla propuesta (confirmar con el cliente): alerta si existencias <= mínimo."""
    return producto["cantidad_actual"] <= producto["stock_minimo"]


def salida_de_producto(conexion, producto_id, cantidad):
    """Aplica registrar_salida al producto guardado y persiste todo en una transacción."""
    fila = conexion.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if fila is None:
        raise ProductoInvalidoError()
    resultado = registrar_salida(dict(fila), cantidad)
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


def entrada_de_producto(conexion, producto_id, cantidad):
    """Aplica registrar_entrada al producto guardado y persiste todo en una transacción."""
    fila = conexion.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if fila is None:
        raise ProductoInvalidoError()
    resultado = registrar_entrada(dict(fila), cantidad)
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


def ultimos_movimientos(conexion, limite=8):
    filas = conexion.execute(
        "SELECT datetime(m.fecha, 'localtime') AS fecha, p.nombre, m.tipo, m.cantidad "
        "FROM movimientos m "
        "JOIN productos p ON p.id = m.producto_id ORDER BY m.id DESC LIMIT ?",
        (limite,),
    ).fetchall()
    return [dict(fila) for fila in filas]
