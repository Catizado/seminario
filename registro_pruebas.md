# Registro de pruebas: tabla de casos y pruebas de la IA

Proyecto: Sistema web de control de inventario para tiendas de barrio  
Estudiante: Emanuel Catizado Artunduaga  
Fecha: 2026-11-22

## 1. Tabla de casos

### Regla: `_validar_producto(producto)`

**Regla completa (el oráculo):** un producto es válido si es un diccionario con las claves `id` y `cantidad_actual`, y `cantidad_actual` es un entero (no `bool`) mayor o igual que cero. Si no cumple, lanza `ProductoInvalidoError`. Fuente: contrato de `README.md` y entrada 9 de `bitacora_ia.md`.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | Existencias positivas | `{"id": 1, "cantidad_actual": 30}` | No lanza error | `test_validar_producto[producto-completo]` |
| Límite válido | Existencias en cero | `{"id": 1, "cantidad_actual": 0}` | No lanza error | `test_validar_producto[existencias-cero]` |
| Partición inválida | Falta `cantidad_actual` | `{"id": 1}` | `ProductoInvalidoError` | `test_validar_producto[sin-cantidad-actual]` |
| Partición inválida | No es diccionario | `[]` | `ProductoInvalidoError` | `test_validar_producto[lista-no-dict]` |
| Partición inválida ya cubierta | Ningún producto (`None`) | `None` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[none]` |
| Partición inválida ya cubierta | Diccionario vacío | `{}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[vacio]` |
| Partición inválida ya cubierta | Falta `id` | `{"cantidad_actual": 3}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[sin-id]` |
| Partición inválida ya cubierta | Existencias `None` | `{"id": 1, "cantidad_actual": None}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-none]` |
| Partición inválida ya cubierta | Existencias decimales | `{"id": 1, "cantidad_actual": 2.5}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-decimales]` |
| Partición inválida ya cubierta | Existencias de texto | `{"id": 1, "cantidad_actual": "3"}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-texto]` |
| Partición inválida ya cubierta | Existencias negativas | `{"id": 1, "cantidad_actual": -1}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-negativas]` |
| Partición inválida ya cubierta | Existencias `True` | `{"id": 1, "cantidad_actual": True}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-bool-true]` |
| Partición inválida ya cubierta | Existencias `False` | `{"id": 1, "cantidad_actual": False}` | `ProductoInvalidoError` | `test_producto_invalido_se_rechaza[existencias-bool-false]` |

**Ambigüedades encontradas:** el README no define si `id`, `nombre` o `stock_minimo` deben validarse ni qué restricciones tendrían; se prueba solo la regla explícita. El tratamiento de existencias negativas como producto inválido se confirma en la entrada 9 de `bitacora_ia.md`.

### Regla: `_validar_cantidad(cantidad)`

**Regla completa (el oráculo):** la cantidad es válida si es un entero (no `bool`) mayor que cero; de lo contrario, lanza `CantidadInvalidaError`. Fuente: contrato de `README.md`.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Límite válido | Menor cantidad positiva | `1` | No lanza error | `test_validar_cantidad[uno-limite]` |
| Partición válida | Entero positivo grande | `1000` | No lanza error | `test_validar_cantidad[mil]` |
| Límite inválido | Cero | `0` | `CantidadInvalidaError` | `test_validar_cantidad[cero-limite]` |
| Partición inválida | Entero negativo | `-1` | `CantidadInvalidaError` | `test_validar_cantidad[menos-uno]` |
| Partición inválida | Otro entero negativo solicitado | `-3` | `CantidadInvalidaError` | `test_validar_cantidad[menos-tres]` |
| Partición inválida | Decimal no entero | `2.5` | `CantidadInvalidaError` | `test_validar_cantidad[decimal-2-5]` |
| Partición inválida | `float` con valor integral | `2.0` | `CantidadInvalidaError` | `test_validar_cantidad[float-2-0]` |
| Partición inválida | Texto numérico | `"3"` | `CantidadInvalidaError` | `test_validar_cantidad[texto-3]` |
| Partición inválida | Valor nulo | `None` | `CantidadInvalidaError` | `test_validar_cantidad[none]` |
| Partición inválida | Booleano verdadero | `True` | `CantidadInvalidaError` | `test_validar_cantidad[bool-true]` |
| Partición inválida | Booleano falso | `False` | `CantidadInvalidaError` | `test_validar_cantidad[bool-false]` |

**Ambigüedades encontradas:** el README define el tipo y el límite de cantidad, pero no especifica el orden entre validar la cantidad y comprobar existencias; esa ambigüedad se anota también para `registrar_salida`.

### Regla: `_validar_existencias(producto, cantidad)`

**Regla completa (el oráculo):** lanza `ExistenciasInsuficientesError` si `cantidad` supera `producto["cantidad_actual"]`; si no la supera, no lanza error. Fuente: contrato de `README.md`.

| Técnica | Partición o límite | Entrada (`cantidad_actual`, `cantidad`) | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Partición válida | Cantidad menor | `(25, 24)` | No lanza error | `test_validar_existencias[menor-que-existencias]` |
| Límite válido | Cantidad igual a existencias | `(25, 25)` | No lanza error | `test_validar_existencias[igual-a-existencias-limite]` |
| Límite inválido | Cantidad una unidad mayor | `(25, 26)` | `ExistenciasInsuficientesError` | `test_validar_existencias[mayor-que-existencias-limite]` |
| Límite inválido | Cero existencias | `(0, 1)` | `ExistenciasInsuficientesError` | `test_validar_existencias[cero-existencias]` |
| Límite válido | Una existencia y salida total | `(1, 1)` | No lanza error | `test_validar_existencias[una-existencia]` |

**Ambigüedades encontradas:** el orden de validación de cantidad frente a existencias no está definido en el README; se registra en la regla combinada.

### Regla: `registrar_salida(producto, cantidad)`

**Regla completa (el oráculo):** validar primero el producto. Si es inválido, lanzar `ProductoInvalidoError`. Con producto válido, una cantidad que no sea entero positivo distinto de `bool` lanza `CantidadInvalidaError`; una cantidad válida superior a existencias lanza `ExistenciasInsuficientesError`. Si producto, cantidad y existencias son válidos, devolver un resultado con el producto copiado, sus existencias descontadas y los demás campos intactos, más el movimiento con `producto_id`, `tipo: "salida"` y `cantidad`. Fuente: contrato de `README.md`; la prioridad del producto se confirma en la entrada 9 de `bitacora_ia.md`.

| Técnica | Partición o límite | Entrada | Esperado | Prueba que lo cubre |
|---|---|---|---|---|
| Decisión R1 | Producto inválido | `producto=[]`, `cantidad=1` | `ProductoInvalidoError` | `test_registrar_salida_reglas_y_prioridades[R1-producto-invalido]` |
| Decisión R2 | Producto válido, cantidad inválida | `{"id": 7, "cantidad_actual": 25}`, `0` | `CantidadInvalidaError` | `test_registrar_salida_reglas_y_prioridades[R2-cantidad-invalida]` |
| Decisión R3 | Producto y cantidad válidos, salida supera existencias | `{"id": 7, "cantidad_actual": 25}`, `26` | `ExistenciasInsuficientesError` | `test_registrar_salida_reglas_y_prioridades[R3-existencias-insuficientes]` |
| Decisión R4 | Camino feliz; se comprueba resultado completo | Producto `{id: 7, nombre: "Arroz", cantidad_actual: 40, stock_minimo: 5}`, cantidad `3` | Producto completo con existencias `37`; movimiento completo con id `7`, tipo `"salida"` y cantidad `3` | `test_registrar_salida_reglas_y_prioridades[R4-salida-valida-completa]` |
| Prioridad | Producto y cantidad inválidos a la vez | `producto=[]`, `cantidad=0` | `ProductoInvalidoError` | `test_registrar_salida_reglas_y_prioridades[prioridad-producto-sobre-cantidad]` |
| Partición inválida | Decimal mayor que existencias | Producto con 25 existencias, cantidad `30.5` | `CantidadInvalidaError` | `test_registrar_salida_reglas_y_prioridades[decimal-mayor-que-existencias]` |
| Partición inválida | Booleano como cantidad | Producto con 25 existencias, cantidad `True` | `CantidadInvalidaError` | `test_registrar_salida_reglas_y_prioridades[bool-true]` |
| Límite válido | Salida total | Producto con 25 existencias, cantidad `25` | Producto con cantidad `0` y movimiento completo de cantidad `25` | `test_registrar_salida_reglas_y_prioridades[salida-total]` |

**Tabla de decisión**

| Regla | A: producto válido | B: cantidad válida | C: cantidad <= existencias | Resultado | Prueba |
|---|---|---|---|---|---|
| R1 | No | No importa | No importa | `ProductoInvalidoError` | `test_registrar_salida_reglas_y_prioridades[R1-producto-invalido]` |
| R2 | Sí | No | No importa | `CantidadInvalidaError` | `test_registrar_salida_reglas_y_prioridades[R2-cantidad-invalida]` |
| R3 | Sí | Sí | No | `ExistenciasInsuficientesError` | `test_registrar_salida_reglas_y_prioridades[R3-existencias-insuficientes]` |
| R4 | Sí | Sí | Sí | Resultado completo con existencias descontadas | `test_registrar_salida_reglas_y_prioridades[R4-salida-valida-completa]` |
| Prioridad adicional | No | No | No importa | `ProductoInvalidoError` prevalece | `test_registrar_salida_reglas_y_prioridades[prioridad-producto-sobre-cantidad]` |

**Ambigüedades encontradas:**

- `stock_minimo`, `nombre` e `id` no se validan y el README no dice si deberían validarse.
- El orden de validación de cantidad antes de existencias no está en el README; solo está indicado que el producto se valida primero en la entrada 9 de `bitacora_ia.md`.
- Las existencias negativas dan `ProductoInvalidoError`, según la entrada 9 de `bitacora_ia.md`.

`pytest.approx` no hace falta: todos los resultados numéricos esperados son enteros.

## 2. Pruebas existentes y nuevas: revisión

**Prompt usado:** diseño y generación de pruebas conforme al README y la entrada 9, sin editar las pruebas existentes; registro del trabajo en `bitacora_ia.md`, entrada 12.

En cada fila se responden, en orden, estas preguntas: ¿el esperado sale de la regla?, ¿fallaría ante una ruptura pertinente?, ¿aporta cobertura que otra no cubre? Las recomendaciones son propuestas; no se modificaron pruebas existentes.

| Prueba (ID real de pytest) | ¿Esperado de la regla? | ¿Falla si se rompe? | ¿Cobertura distinta? | Propuesta y razón |
|---|---|---|---|---|
| `test_producto_invalido_se_rechaza[none]` | Sí | Sí, si se acepta `None` | Sí, entrada nula | Conservar |
| `test_producto_invalido_se_rechaza[vacio]` | Sí | Sí, si se acepta un dict sin claves | Sí, dict vacío | Conservar |
| `test_producto_invalido_se_rechaza[sin-id]` | Sí | Sí, si `id` deja de ser requerido | Sí, falta `id` | Conservar |
| `test_producto_invalido_se_rechaza[existencias-none]` | Sí | Sí, si se acepta cantidad no entera | Sí, `None` | Conservar |
| `test_producto_invalido_se_rechaza[existencias-decimales]` | Sí | Sí, si se acepta float | Sí, float no entero | Conservar |
| `test_producto_invalido_se_rechaza[existencias-texto]` | Sí | Sí, si se acepta texto | Sí, tipo texto | Conservar |
| `test_producto_invalido_se_rechaza[existencias-negativas]` | Sí, entrada 9 | Sí, si se aceptan existencias negativas | Sí, signo negativo | Conservar |
| `test_producto_invalido_se_rechaza[existencias-bool-true]` | Sí | Sí, si `True` cuenta como entero | Sí, booleano verdadero | Conservar |
| `test_producto_invalido_se_rechaza[existencias-bool-false]` | Sí | Sí, si `False` cuenta como entero | Sí, booleano falso | Conservar |
| `test_salida_de_5_con_30_unidades_deja_25` | Sí | Sí, si cambia el descuento | Sí, cantidad ordinaria; solo verifica existencias | Corregir: proponer comprobar también el producto y movimiento completos, sin editarla ahora |
| `test_devuelve_el_movimiento_de_tipo_salida` | Sí | Sí, si algún campo del movimiento cambia | Sí, movimiento exacto | Conservar |
| `test_salida_igual_a_las_existencias_deja_el_producto_en_0` | Sí | Sí, si falla el límite inclusivo | Sí, salida total; solo comprueba cantidad actual | Corregir: proponer aserción del resultado completo |
| `test_salida_de_una_sola_unidad_es_valida` | Sí | Sí, si se rechaza la cantidad mínima | Sí, camino feliz con cantidad 1 | Conservar |
| `test_salida_de_existencias_mas_uno_se_rechaza` | Sí | Sí, si se permite superar existencias | Sí, límite de existencias + 1 | Conservar |
| `test_salida_mayor_que_las_existencias_dice_no_hay_suficientes_existencias` | Sí | Sí, si se permite exceder o cambia el mensaje | Aporta mensaje exacto y un exceso mayor | Conservar; hay solapamiento con el caso +1, pero aquí se verifica el mensaje |
| `test_cantidad_cero_se_rechaza` | Sí | Sí, si se admite cero | Sí, límite no positivo en la API | Conservar |
| `test_cantidad_negativa_se_rechaza` | Sí | Sí, si se admite negativo | Sí, validación de cantidad en la API | Conservar |
| `test_cantidad_decimal_se_rechaza` | Sí | Sí, si se admite decimal | Sí, cantidad decimal en la API | Conservar |
| `test_no_modifica_el_producto_original` | Sí, README | Sí, si se muta cantidad actual | Sí, efecto sobre el objeto original | Corregir: proponer comparar el producto original completo, no solo su cantidad |
| `test_validar_producto[producto-completo]` | Sí | Sí, si se rechaza un producto válido | Sí, diccionario válido con 30 | Conservar |
| `test_validar_producto[existencias-cero]` | Sí | Sí, si cero se considera inválido | Sí, límite de producto | Conservar |
| `test_validar_producto[sin-cantidad-actual]` | Sí | Sí, si falta la clave requerida | Sí, falta `cantidad_actual` | Conservar |
| `test_validar_producto[lista-no-dict]` | Sí | Sí, si se aceptan listas | Sí, tipo de contenedor inválido | Conservar |
| `test_validar_cantidad[uno-limite]` | Sí | Sí, si se rechaza 1 | Sí, mínimo positivo | Conservar |
| `test_validar_cantidad[mil]` | Sí | Sí, si se rechazan positivos válidos | Sí, positivo grande | Conservar |
| `test_validar_cantidad[cero-limite]` | Sí | Sí, si se admite cero | Sí, límite inferior | Conservar |
| `test_validar_cantidad[menos-uno]` | Sí | Sí, si se admite un negativo | Sí, partición negativa solicitada | Conservar |
| `test_validar_cantidad[menos-tres]` | Sí | Sí, si se admite un negativo | Se solapa con `menos-uno` en la partición negativa | Conservar por ser un caso pedido; candidato a consolidar más adelante |
| `test_validar_cantidad[decimal-2-5]` | Sí | Sí, si se admite float no entero | Sí, decimal no entero | Conservar |
| `test_validar_cantidad[float-2-0]` | Sí | Sí, si se admite un float integral | Sí, distingue `float` de `int` | Conservar |
| `test_validar_cantidad[texto-3]` | Sí | Sí, si se acepta texto numérico | Sí, tipo texto | Conservar |
| `test_validar_cantidad[none]` | Sí | Sí, si se acepta `None` | Sí, valor nulo | Conservar |
| `test_validar_cantidad[bool-true]` | Sí | Sí, si `True` cuenta como entero | Sí, booleano verdadero | Conservar |
| `test_validar_cantidad[bool-false]` | Sí | Sí, si `False` cuenta como entero | Sí, booleano falso | Conservar |
| `test_validar_existencias[menor-que-existencias]` | Sí | Sí, si se rechaza una salida menor | Sí, menor que existencias | Conservar |
| `test_validar_existencias[igual-a-existencias-limite]` | Sí | Sí, si `>` cambia a `>=` | Sí, límite de igualdad | Conservar |
| `test_validar_existencias[mayor-que-existencias-limite]` | Sí | Sí, si se permite superar existencias | Sí, existencias + 1 | Conservar |
| `test_validar_existencias[cero-existencias]` | Sí | Sí, si no se rechaza retirar de cero | Sí, existencias cero | Conservar |
| `test_validar_existencias[una-existencia]` | Sí | Sí, si se rechaza la igualdad | Sí, igualdad con una unidad | Conservar |
| `test_registrar_salida_reglas_y_prioridades[R1-producto-invalido]` | Sí | Sí, si R1 no lanza el tipo exacto | Sí, regla R1 | Conservar |
| `test_registrar_salida_reglas_y_prioridades[R2-cantidad-invalida]` | Sí | Sí, si R2 no lanza el tipo exacto | Sí, regla R2 | Conservar |
| `test_registrar_salida_reglas_y_prioridades[R3-existencias-insuficientes]` | Sí | Sí, si R3 no lanza el tipo exacto | Sí, regla R3 | Conservar |
| `test_registrar_salida_reglas_y_prioridades[R4-salida-valida-completa]` | Sí | Sí, si cálculo, copia o movimiento cambian | Sí, resultado completo y conservación de campos | Conservar |
| `test_registrar_salida_reglas_y_prioridades[prioridad-producto-sobre-cantidad]` | Sí, entrada 9 | Sí, si se invierte la prioridad | Sí, ambos inválidos a la vez | Conservar |
| `test_registrar_salida_reglas_y_prioridades[decimal-mayor-que-existencias]` | Sí | Sí, si existencias se valida antes que tipo | Sí, discrimina el orden ante decimal excesivo | Conservar |
| `test_registrar_salida_reglas_y_prioridades[bool-true]` | Sí | Sí, si `True` se acepta | Sí, booleano en el flujo público | Conservar |
| `test_registrar_salida_reglas_y_prioridades[salida-total]` | Sí | Sí, si no se permite salida total | Sí, resultado completo en límite cero | Conservar |
| `test_productos_sinteticos_conservan_resultados` | Sí | Sí, si cambian salidas o el error de stock cero | Sí, datos textuales y stock mínimo cero | Conservar |

**Decisión:** conservar las pruebas nuevas y existentes. Las propuestas de corrección o consolidación anteriores quedan pendientes de la decisión del estudiante; no se borró ni editó ningún caso existente.

## 3. Romper el código a propósito

Cada mutación se aplicó por separado y se ejecutó `pytest -v`. Tras cada ejecución se restauró el contenido original de `app/registrar_salida.py`; el SHA-256 final coincidió con el inicial. Al no haber repositorio Git, no fue posible usar `git restore`; la restauración se hizo desde una copia byte a byte guardada antes de cada experimento.

| Cambio introducido | Archivo y línea | ¿Alguna prueba falló? | Qué hice |
|---|---|---|---|
| Cambiar `cantidad > existencias` por `cantidad >= existencias` | `app/registrar_salida.py:48` | Sí: `test_salida_igual_a_las_existencias_deja_el_producto_en_0`, `test_validar_existencias[igual-a-existencias-limite]`, `test_validar_existencias[una-existencia]`, `test_registrar_salida_reglas_y_prioridades[salida-total]` | Ningún caso adicional; la mutación fue detectada |
| Cambiar `cantidad_actual < 0` por `cantidad_actual <= 0` | `app/registrar_salida.py:37` | Sí: `test_validar_producto[existencias-cero]`, `test_productos_sinteticos_conservan_resultados` | Ningún caso adicional; la mutación fue detectada |
| Fijar `producto_id` en `1` | `app/registrar_salida.py:78` | Sí: `test_registrar_salida_reglas_y_prioridades[R4-salida-valida-completa]`, `test_registrar_salida_reglas_y_prioridades[salida-total]`, `test_productos_sinteticos_conservan_resultados` | Ningún caso adicional; la mutación fue detectada |
| Quitar `not isinstance(cantidad, bool)` | `app/registrar_salida.py:42` | Sí: `test_validar_cantidad[bool-true]`, `test_registrar_salida_reglas_y_prioridades[bool-true]` | Ningún caso adicional; la mutación fue detectada |
| Quitar del producto devuelto los campos `nombre` y `stock_minimo` | `app/registrar_salida.py:74` | Sí: `test_registrar_salida_reglas_y_prioridades[R4-salida-valida-completa]`, `test_productos_sinteticos_conservan_resultados` | Ningún caso adicional; la mutación fue detectada |
| Invertir la llamada a `_validar_cantidad` y `_validar_existencias` | `app/registrar_salida.py:70` | Sí: `test_registrar_salida_reglas_y_prioridades[decimal-mayor-que-existencias]` | Ningún caso adicional; la mutación fue detectada |

## 4. Datos de prueba

**Origen:** datos sintéticos escritos para esta tarea en `tests/conftest.py`; no contienen marcas ni personas reales.

**Casos difíciles incluidos:** `"Fríjol cargamanto 500 g"` (tilde y ñ), `"Piña en almíbar"` (tilde), `"Dulce 'Doña Rosa'"` (apóstrofo y ñ), nombre vacío `""`, `cantidad_actual=0` y `stock_minimo=0`. Para cada producto se escribió manualmente el resultado esperado de `registrar_salida(producto, 1)`: producto completo y movimiento completo para los cuatro productos con stock, y `ExistenciasInsuficientesError` para el producto sin existencias.
