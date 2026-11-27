# Registro de pruebas: edición, precios y desactivación

## Reglas bajo prueba (`app/almacen.py`)

- **`editar_producto(conexion, producto_id, nombre, stock_minimo, precio)`:**
  valida que `nombre` sea texto no vacío (sin contar espacios) y lo guarda
  recortado; exige que `stock_minimo` y `precio` sean enteros `>= 0` distintos
  de `bool`. Si el producto no existe o algún dato es inválido lanza
  `ProductoInvalidoError`. Nunca modifica `cantidad_actual`.
- **`desactivar_producto` y `reactivar_producto(conexion, producto_id)`:**
  cambian el campo `activo` (`0` o `1`); si el producto no existe lanzan
  `ProductoInvalidoError`. Nunca eliminan filas ni movimientos.
- **Consultas y movimientos:** `listar_productos(conexion, busqueda="", incluir_inactivos=False)`
  oculta los productos inactivos por defecto; `salida_de_producto` y
  `entrada_de_producto` rechazan productos inactivos con `ProductoInvalidoError`.

## Ambigüedades y decisiones

- **Existencias:** no se editan desde `editar_producto`; solo cambian con entradas
  y salidas para conservar la trazabilidad en `movimientos`.
- **Nunca se borra:** la acción «Eliminar» de la pantalla solo oculta el
  producto (`activo = 0`) y conserva intacto su historial.
- **Precio:** se almacena como entero en pesos colombianos (`>= 0`, sin decimales);
  los productos creados antes de la migración quedan con `precio = 0` y
  `activo = 1`.

## Mutaciones (ejecutadas)

Cada mutación se aplicó por separado sobre `app/almacen.py`, se ejecutó
`pytest -q --tb=no` y se restauró `app/almacen.py` antes de la siguiente.

| Mutación | Archivo y línea real | Resultado real | IDs que fallaron |
|---|---|---|---|
| (a) `listar_productos` ya no filtra inactivos (`filtro_activo = ""`) | `app/almacen.py:113` | 2 failed, 102 passed | `tests/test_edicion_productos.py::test_desactivar_oculta_conserva_historial_y_reactivar_devuelve`; `tests/test_web.py::test_eliminar_oculta_producto_y_ver_desactivados_lo_muestra` |
| (b) Quitar validación de nombre vacío en `editar_producto` (`nombre_limpio = nombre.strip()`) | `app/almacen.py:81` | 2 failed, 102 passed | `tests/test_edicion_productos.py::test_editar_producto_nombre_invalido[]`; `tests/test_edicion_productos.py::test_editar_producto_nombre_invalido[   ]` |
| (c) Cambiar `valor >= 0` por `valor > 0` (rechaza `0` en `stock_minimo` y `precio`) | `app/almacen.py:45` | 18 failed, 86 passed | 3 en `tests/test_edicion_productos.py` (`test_editar_producto_admite_minimo_y_precio_cero[0-3000]`, `[2-0]`, `[0-0]`) y 15 en `tests/test_web.py` (`test_producto_nuevo_aparece_en_la_pantalla`, `test_salida_descuenta_y_deja_el_movimiento`, `test_salida_invalida_muestra_error_y_no_cambia_el_stock[10-11-No hay suficientes existencias]`, `[10-0-mayor que cero]`, `[10-abc-mayor que cero]`, `test_producto_con_existencias_en_el_minimo_se_marca_como_bajo`, `test_entrada_suma_y_deja_el_movimiento`, `test_entrada_invalida_muestra_error_y_no_cambia_el_stock`, `test_entrada_producto_inexistente_muestra_error_y_no_registra_movimiento`, `test_producto_en_minimo_deja_de_marcarse_al_recibir_una_unidad`, `test_subtitulo_usa_singular_solo_para_un_producto[nombres1-1 producto · 0 por debajo del mínimo]`, `[nombres2-2 productos · 0 por debajo del mínimo]`, `test_cada_fila_tiene_una_sola_casilla_de_cantidad`, `test_editar_desde_pantalla_cambia_nombre_y_precio_formateado`, `test_eliminar_oculta_producto_y_ver_desactivados_lo_muestra`) |
| (d) No rechazar productos inactivos en `_registrar_movimiento` (afecta `salida_de_producto` en `app/almacen.py:146`) | `app/almacen.py:129-130` | 1 failed, 103 passed | `tests/test_edicion_productos.py::test_entrada_y_salida_sobre_producto_inactivo_fallan_sin_cambios` |
| (e) Quitar `'localtime'` en `ultimos_movimientos` (`SELECT m.fecha, ...`) | `app/almacen.py:156` | 104 passed | Ninguna (la hora local se verifica manualmente en pantalla; sin aserción automatizada) |

## Seguimiento de la mutación (e)

El hueco quedó cubierto con `tests/test_hora_local.py`: inserta un movimiento con
fecha UTC `2026-01-15 15:00:00` y espera `2026-01-15 10:00:00` (UTC-5, escrito a
mano). Repetida la mutación (e), el resultado real fue `1 failed, 104 passed`; con
el código restaurado, `105 passed`.
