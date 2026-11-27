# ADR-001: Arquitectura del sistema

> Registro reconstruido a partir del README y la revisión de seguridad. Si
> existe el ADR-001 original de la Semana 3, debe reemplazar este archivo.

- **Estado:** aceptada con desviación.
- **Fecha de la desviación:** noviembre de 2026.

## Decisión original

React + Node.js + MySQL, con la transacción en una API REST.

## Decisión implementada

Python 3.10+ (probado en 3.12), Flask 3.1.3, SQLite local (`inventario.db`) y
HTML/CSS puro.

## Motivos de la desviación

- PC de 4 GB de RAM.
- Sin conexión estable a internet: nada de CDN, imágenes externas ni nube.
- Un solo desarrollador y el seminario pide Python con pytest.

## Lo que se conserva del diseño original

- Las reglas de negocio son funciones puras, sin base de datos
  (`app/registrar_salida.py`, `app/registrar_entrada.py`). La transacción va en la
  capa de persistencia (`app/almacen.py`), como pedía el ADR.
- La regla pura se puede llevar a un servidor Node.js sin reescribir la lógica.

## Consecuencias

- (+) Las reglas se prueban en menos de un segundo, sin base de datos.
- (+) Cero dependencias de red en ejecución.
- (-) No hay API REST ni cliente React; la integración queda pendiente
  (`revision_seguridad.md`, sección 4).
- (-) SQLite no atiende varios usuarios simultáneos; es suficiente para un dueño.
