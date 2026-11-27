# Requisitos

> Resumen reconstruido a partir de `README.md`, `bitacora_ia.md` y los registros
> de pruebas. El documento de requisitos original de la Semana 2 debe reemplazar
> o completar este archivo donde diga [COMPLETAR].

## Usuario y contexto

Dueño de una tienda de barrio en Colombia. PC con 4 GB de RAM, sin conexión
estable a internet, sin personal técnico. Un solo usuario (el dueño).

## Historias implementadas

| Id | Historia | Dónde se implementa | Pruebas |
|---|---|---|---|
| HU-04 | Registrar la salida de mercancía | `app/registrar_salida.py` | `tests/test_registrar_salida.py`, `tests/test_abuso_producto.py`, `tests/test_reglas_semana7.py` |
| HU-entrada | Registrar la entrada de mercancía | `app/registrar_entrada.py` | `tests/test_registrar_entrada.py` |
| HU-producto | Crear, listar, buscar, editar y ocultar productos con precio en COP | `app/almacen.py`, `app/web.py` | `tests/test_edicion_productos.py`, `tests/test_web.py` |
| HU-alerta | Ver alerta cuando `cantidad_actual <= stock_minimo` | `esta_bajo_minimo` en `app/almacen.py` | `tests/test_web.py` |
| HU-historial | Consultar los últimos movimientos en hora local | `ultimos_movimientos` | `tests/test_web.py`, `tests/test_hora_local.py` |

Identificadores de las historias distintas de HU-04: [COMPLETAR] con los del documento original.

## Escenarios de HU-04 (según la bitácora, entradas 1 y 3)

- Salida válida: existencias menos la cantidad; se devuelve el movimiento `salida`.
- Salida mayor que las existencias: error «No hay suficientes existencias».

## Requisitos no funcionales

| Id | Requisito | Cómo se cumple |
|---|---|---|
| RNF-04 | Las existencias nunca quedan negativas (según bitácora, entrada 1) | Validación en `registrar_salida` y `CHECK (cantidad_actual >= 0)` en SQLite |
| RNF-local | Funciona sin internet, sin CDN ni servicios en la nube | Flask + SQLite + HTML/CSS puro |
| RNF-trazabilidad | «Eliminar» no pierde el historial | `activo = 0`; no se borran filas |
| RNF-datos | No guarda datos personales | Solo productos y movimientos |

Otros RNF del documento original: [COMPLETAR].

## Pendiente con el cliente

- Tope máximo de existencias en una entrada (hoy no hay; bitácora, entrada 15).
