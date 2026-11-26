# Registro de pruebas: entradas de mercancía

## Regla bajo prueba

`registrar_entrada(producto, cantidad)` valida primero el producto y después
la cantidad. Si ambos son válidos, devuelve una copia del producto con
`cantidad_actual + cantidad`, conserva los demás campos y devuelve un
movimiento con `producto_id`, `tipo: "entrada"` y `cantidad`. No modifica el
producto original.

El producto debe ser un diccionario con `id` y `cantidad_actual` entero no
negativo distinto de `bool`. La cantidad debe ser un entero positivo distinto
de `bool`. Si ambos argumentos son inválidos, se espera
`ProductoInvalidoError`.

## Ambigüedades y reglas propuestas

- **Tope máximo:** se implementó sin máximo de existencias, tal como indica la
  propuesta del requisito. La confirmación del cliente sigue pendiente; la
  función no impone un límite.
- **Prioridad de errores:** el oráculo especifica que
  `ProductoInvalidoError` prevalece cuando producto y cantidad son inválidos.
  Las pruebas fijan esa prioridad.
- **Alerta de mínimo:** la pantalla ya considera bajo mínimo el stock menor o
  igual al mínimo. No se modificó esa regla; la entrada de una unidad desde el
  mínimo deja el producto por encima de él.

## Casos, particiones y límites

Los valores esperados se escribieron directamente desde el contrato, no se
calcularon llamando a la función bajo prueba.

| Partición o límite | Entrada / esperado | ID real de prueba |
|---|---|---|
| Cantidad positiva mínima (límite 1) | 10 unidades + 1 = 11 | `test_registrar_entrada_cantidades_validas[uno-limite]` |
| Cantidad positiva normal | 10 unidades + 10 = 20 | `test_registrar_entrada_cantidades_validas[diez-normal]` |
| Cantidad positiva grande | 10 unidades + 1000 = 1010 | `test_registrar_entrada_cantidades_validas[mil-grande]` |
| Cantidad cero (límite inválido) | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[cero-limite]` |
| Entero negativo | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[negativa]` |
| Decimal 2.5 | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[decimal-2-5]` |
| Texto `"3"` | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[texto-3]` |
| `None` como cantidad | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[none]` |
| `True` como cantidad | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[bool-true]` |
| `False` como cantidad | `CantidadInvalidaError` | `test_registrar_entrada_rechaza_cantidades_invalidas[bool-false]` |
| Producto `None` | `ProductoInvalidoError` | `test_registrar_entrada_rechaza_productos_invalidos[producto-none]` |
| Producto vacío | `ProductoInvalidoError` | `test_registrar_entrada_rechaza_productos_invalidos[producto-vacio]` |
| Producto sin `cantidad_actual` | `ProductoInvalidoError` | `test_registrar_entrada_rechaza_productos_invalidos[producto-sin-cantidad-actual]` |
| Producto con existencias -1 | `ProductoInvalidoError` | `test_registrar_entrada_rechaza_productos_invalidos[producto-existencias-negativas]` |
| Ambos argumentos inválidos | Prevalece `ProductoInvalidoError` | `test_producto_invalido_prevalece_sobre_cantidad_invalida` |
| Producto con cero existencias | Entrada de 8 deja 8 y un movimiento completo | `test_producto_sin_existencias_recibe_ocho_unidades` |
| Camino feliz y no mutación | ID 7, Arroz, stock 40, mínimo 5; entrada 3; resultado completo y original intacto | `test_registrar_entrada_devuelve_producto_y_movimiento_completos_sin_mutar_original` |
| Persistencia de entrada en web | Suma 5 y muestra el movimiento | `test_entrada_suma_y_deja_el_movimiento` |
| Cantidad de entrada inválida en web | Muestra error; stock y movimientos no cambian | `test_entrada_invalida_muestra_error_y_no_cambia_el_stock` |
| Producto inexistente en web | Muestra error; stock y movimientos no cambian | `test_entrada_producto_inexistente_muestra_error_y_no_registra_movimiento` |
| Entrada desde el mínimo | Stock 5 con mínimo 5 recibe 1; deja de marcarse bajo mínimo | `test_producto_en_minimo_deja_de_marcarse_al_recibir_una_unidad` |

## Mutaciones

Cada mutación se aplicó por separado en `app/registrar_entrada.py`, se revisó
con `git diff` antes de ejecutar `pytest -q` y se restauró con `git restore`.
Las pruebas detectaron las cuatro mutaciones.

| Mutación (archivo:línea real) | Resultado real | IDs que fallaron |
|---|---|---|
| Sumar por resta (`app/registrar_entrada.py:32`) | 7 fallidas, 69 pasaron | `test_registrar_entrada_cantidades_validas[uno-limite]`; `test_registrar_entrada_cantidades_validas[diez-normal]`; `test_registrar_entrada_cantidades_validas[mil-grande]`; `test_producto_sin_existencias_recibe_ocho_unidades`; `test_registrar_entrada_devuelve_producto_y_movimiento_completos_sin_mutar_original`; `test_entrada_suma_y_deja_el_movimiento`; `test_producto_en_minimo_deja_de_marcarse_al_recibir_una_unidad` |
| `TIPO_ENTRADA = "salida"` (`app/registrar_entrada.py:8`) | 6 fallidas, 70 pasaron | `test_registrar_entrada_cantidades_validas[uno-limite]`; `test_registrar_entrada_cantidades_validas[diez-normal]`; `test_registrar_entrada_cantidades_validas[mil-grande]`; `test_producto_sin_existencias_recibe_ocho_unidades`; `test_registrar_entrada_devuelve_producto_y_movimiento_completos_sin_mutar_original`; `test_entrada_suma_y_deja_el_movimiento` |
| Fijar `producto_id` en 1 (`app/registrar_entrada.py:35`) | 5 fallidas, 71 pasaron | `test_registrar_entrada_cantidades_validas[uno-limite]`; `test_registrar_entrada_cantidades_validas[diez-normal]`; `test_registrar_entrada_cantidades_validas[mil-grande]`; `test_producto_sin_existencias_recibe_ocho_unidades`; `test_registrar_entrada_devuelve_producto_y_movimiento_completos_sin_mutar_original` |
| Aceptar cero usando `< 0` (`app/registrar_entrada.py:29`) | 2 fallidas, 74 pasaron | `test_registrar_entrada_rechaza_cantidades_invalidas[cero-limite]`; `test_entrada_invalida_muestra_error_y_no_cambia_el_stock` |

Para la mutación del límite, se reprodujo temporalmente la condición defectuosa
en el nuevo módulo y se dejó intacto `app/registrar_salida.py`, que el requisito
prohíbe modificar. La implementación restaurada reutiliza
`_validar_cantidad` desde ese módulo.
