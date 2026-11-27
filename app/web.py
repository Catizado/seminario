"""Pantalla web local del inventario. Ejecutar: python -m app.web"""
import os
import secrets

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
    # Solo firma los mensajes flash locales; si no hay variable, se genera una.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(16)
    app.config["RUTA_DB"] = ruta_db

    @app.template_filter("pesos")
    def formato_pesos(valor):
        return f"$ {int(valor or 0):,}".replace(",", ".")

    def conexion():
        return almacen.conectar(app.config["RUTA_DB"])

    @app.get("/")
    def inicio():
        busqueda = request.args.get("q", "")
        ver_desactivados = request.args.get("ver_desactivados") == "1"
        con = conexion()
        productos = almacen.listar_productos(
            con, busqueda, incluir_inactivos=ver_desactivados
        )
        for p in productos:
            p["bajo_minimo"] = almacen.esta_bajo_minimo(p)
        return render_template(
            "index.html",
            productos=productos,
            movimientos=almacen.ultimos_movimientos(con),
            busqueda=busqueda,
            ver_desactivados=ver_desactivados,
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
                _entero(request.form.get("precio", "0")),
            )
            flash("Producto creado.", "ok")
        except ProductoInvalidoError:
            flash(
                "Revisa el producto: nombre obligatorio y cantidades enteras desde 0.",
                "error",
            )
        return redirect(url_for("inicio"))

    @app.post("/producto/<int:producto_id>/editar")
    def editar(producto_id):
        try:
            almacen.editar_producto(
                conexion(),
                producto_id,
                request.form.get("nombre", ""),
                _entero(request.form.get("stock_minimo")),
                _entero(request.form.get("precio")),
            )
            flash("Producto actualizado.", "ok")
        except ProductoInvalidoError:
            flash(
                "Revisa el producto: nombre obligatorio, mínimo y precio "
                "enteros desde 0.",
                "error",
            )
        return redirect(url_for("inicio"))

    @app.post("/producto/<int:producto_id>/estado")
    def cambiar_estado(producto_id):
        accion = request.form.get("accion", "")
        try:
            if accion == "desactivar":
                almacen.desactivar_producto(conexion(), producto_id)
                flash("Producto ocultado. Su historial se conserva.", "ok")
            elif accion == "reactivar":
                almacen.reactivar_producto(conexion(), producto_id)
                flash("Producto reactivado.", "ok")
            else:
                flash("Acción no válida para el producto.", "error")
        except ProductoInvalidoError:
            flash("El producto no existe o no es válido.", "error")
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
