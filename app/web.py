"""Pantalla web local del inventario. Ejecutar: python -m app.web"""
from flask import Flask, flash, redirect, render_template, request, url_for

from app import almacen
from app.errores import (
    CantidadInvalidaError,
    ExistenciasInsuficientesError,
    ProductoInvalidoError,
)


def _entero(texto):
    """Convierte el texto de un formulario a int; si no es un entero devuelve None."""
    try:
        return int(texto)
    except (TypeError, ValueError):
        return None


def create_app(ruta_db="inventario.db"):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "local-sin-secretos"  # solo para mensajes flash locales
    app.config["RUTA_DB"] = ruta_db

    def conexion():
        return almacen.conectar(app.config["RUTA_DB"])

    @app.get("/")
    def inicio():
        busqueda = request.args.get("q", "")
        con = conexion()
        productos = almacen.listar_productos(con, busqueda)
        for p in productos:
            p["bajo_minimo"] = almacen.esta_bajo_minimo(p)
        return render_template(
            "index.html",
            productos=productos,
            movimientos=almacen.ultimos_movimientos(con),
            busqueda=busqueda,
            alertas=sum(p["bajo_minimo"] for p in productos),
        )

    @app.post("/producto")
    def nuevo_producto():
        try:
            almacen.crear_producto(
                conexion(),
                request.form.get("nombre", ""),
                _entero(request.form.get("cantidad_actual")),
                _entero(request.form.get("stock_minimo")),
            )
            flash("Producto creado.", "ok")
        except ProductoInvalidoError:
            flash("Revisa el producto: nombre obligatorio y cantidades enteras desde 0.", "error")
        return redirect(url_for("inicio"))

    @app.post("/entrada")
    def entrada():
        try:
            resultado = almacen.entrada_de_producto(
                conexion(),
                _entero(request.form.get("producto_id")),
                _entero(request.form.get("cantidad")),
            )
            quedan = resultado["producto"]["cantidad_actual"]
            flash(f"Entrada registrada. Ahora hay {quedan} unidades.", "ok")
        except CantidadInvalidaError:
            flash("La cantidad debe ser un entero mayor que cero.", "error")
        except ProductoInvalidoError:
            flash("El producto no existe o no es válido.", "error")
        return redirect(url_for("inicio"))

    @app.post("/salida")
    def salida():
        try:
            resultado = almacen.salida_de_producto(
                conexion(),
                _entero(request.form.get("producto_id")),
                _entero(request.form.get("cantidad")),
            )
            quedan = resultado["producto"]["cantidad_actual"]
            flash(f"Salida registrada. Quedan {quedan} unidades.", "ok")
        except CantidadInvalidaError:
            flash("La cantidad debe ser un entero mayor que cero.", "error")
        except ExistenciasInsuficientesError:
            flash("No hay suficientes existencias para esa salida.", "error")
        except ProductoInvalidoError:
            flash("El producto no existe o no es válido.", "error")
        return redirect(url_for("inicio"))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
