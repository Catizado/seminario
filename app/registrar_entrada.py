from app.registrar_salida import (
    CLAVE_CANTIDAD_ACTUAL,
    CLAVE_ID,
    _validar_cantidad,
    _validar_producto,
)

TIPO_ENTRADA = "entrada"


def registrar_entrada(producto: dict, cantidad: int) -> dict:
    """Calcula la entrada de existencias y el movimiento correspondiente.

    Args:
        producto: Diccionario con ``id`` y ``cantidad_actual`` entero no
            negativo.
        cantidad: Número entero positivo de unidades que entran.

    Returns:
        Diccionario con una copia actualizada del producto y el movimiento.

    Raises:
        ProductoInvalidoError: Si el producto no cumple la validación.
        CantidadInvalidaError: Si ``cantidad`` no es un entero positivo
            distinto de bool.
    """
    _validar_producto(producto)
    _validar_cantidad(cantidad)

    producto_actualizado = {
        **producto,
        CLAVE_CANTIDAD_ACTUAL: producto[CLAVE_CANTIDAD_ACTUAL] + cantidad,
    }
    movimiento = {
        "producto_id": producto[CLAVE_ID],
        "tipo": TIPO_ENTRADA,
        "cantidad": cantidad,
    }
    return {"producto": producto_actualizado, "movimiento": movimiento}
