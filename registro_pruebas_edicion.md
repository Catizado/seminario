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

## Mutaciones (por ejecutar manualmente)

Aplicar cada mutación por separado sobre `app/almacen.py`, correr `pytest -q`,
anotar el resultado real y restaurar con `git restore app/almacen.py`.

| Mutación | Archivo y línea real | Resultado real | IDs que fallaron |
|---|---|---|---|
| (a) `listar_productos` ya no filtra inactivos (`filtro_activo = ""`) | `app/almacen.py:113` | | |
| (b) Quitar validación de nombre vacío en `editar_producto` (`nombre_limpio = nombre.strip()`) | `app/almacen.py:81` | | |
| (c) Cambiar `valor >= 0` por `valor > 0` (rechaza `stock_minimo = 0`) | `app/almacen.py:45` | | |
| (d) No rechazar productos inactivos en `_registrar_movimiento` (afecta `salida_de_producto` en `app/almacen.py:146`) | `app/almacen.py:129-130` | | |
| (e) Quitar `'localtime'` en `ultimos_movimientos` (`SELECT m.fecha, ...`) | `app/almacen.py:156` | | |
