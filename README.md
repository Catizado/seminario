# Inventario para tiendas de barrio

## 1. Qué es

Este repositorio contiene las funciones Python `registrar_salida` y
`registrar_entrada`, además de una pantalla web local con Flask y SQLite para
gestionar productos y persistir movimientos.

Las funciones de negocio calculan los movimientos sin modificar el producto
original. La persistencia en SQLite está en `app/almacen.py` y la pantalla en
`app/web.py`.

### Contrato de `registrar_salida`

```python
def registrar_salida(producto: dict, cantidad: int) -> dict:
    ...
```

- **Recibe:** un diccionario de producto con `id`, `nombre`,
  `cantidad_actual` y `stock_minimo`; `cantidad` debe ser un entero positivo.
  La implementación valida que el producto sea un diccionario, tenga las
  claves `id` y `cantidad_actual`, y que las existencias sean un entero no
  negativo distinto de `bool`. `cantidad` también debe ser un entero distinto
  de `bool`.
- **Devuelve:** un diccionario con `producto` (copia con las existencias
  descontadas) y `movimiento` (`producto_id`, `tipo: "salida"` y `cantidad`).
- **Errores:** `ProductoInvalidoError` si el producto no cumple la validación;
  `CantidadInvalidaError` si la cantidad no es un entero positivo; y
  `ExistenciasInsuficientesError` si la salida supera las existencias.

### Contrato de `registrar_entrada`

```python
def registrar_entrada(producto: dict, cantidad: int) -> dict:
    ...
```

- **Recibe:** un diccionario con `id` y `cantidad_actual`; las existencias
  deben ser un entero no negativo distinto de `bool`. La cantidad debe ser un
  entero positivo distinto de `bool`.
- **Devuelve:** `producto` como copia con `cantidad_actual + cantidad` y los
  demás campos intactos, junto con `movimiento` (`producto_id`,
  `tipo: "entrada"` y `cantidad`).
- **Errores:** `ProductoInvalidoError` si el producto no cumple la validación;
  `CantidadInvalidaError` si la cantidad no es válida. Si ambos son inválidos,
  prevalece `ProductoInvalidoError`.
- **Tope de existencias:** la regla propuesta no establece un máximo; queda
  pendiente de confirmación con el cliente.

### Reglas de edición y desactivación (`app/almacen.py`)

- **Precio en pesos colombianos:** `crear_producto` recibe `precio=0` como parámetro
  opcional (entero >= 0, distinto de `bool`). En pantalla se muestra en formato
  colombiano (`$ 12.500`).
- **Edición (`editar_producto`):** valida que `nombre` no sea vacío (se recorta) y
  que `stock_minimo` y `precio` sean enteros >= 0 distintos de `bool`; si falla o
  el producto no existe lanza `ProductoInvalidoError`. Las existencias
  (`cantidad_actual`) nunca se modifican al editar.
- **Desactivación y reactivación (`desactivar_producto` / `reactivar_producto`):**
  "Eliminar" en la pantalla oculta el producto (`activo = 0`) sin borrar ninguna
  fila ni su historial en `movimientos`. `listar_productos` oculta los inactivos por
  defecto (`incluir_inactivos=False`), y tanto `salida_de_producto` como
  `entrada_de_producto` rechazan productos inactivos con `ProductoInvalidoError`.
- **Migración automática:** `conectar` agrega las columnas `activo` y `precio` con
  `ALTER TABLE` si abre una base antigua, conservando los datos previos.

## 2. Requisitos

- Python 3.10 o superior.
- pytest 9.2.0 y Flask 3.1.3, fijados en `requirements.txt`.

## 3. Instalación

Desde la carpeta del proyecto, crea y activa un entorno virtual e instala las
dependencias.

**Windows PowerShell** (con Python en la ruta indicada):

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**Linux o macOS:**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 4. Ejecución

Para iniciar la pantalla web local:

```sh
python -m app.web
```

Abre <http://127.0.0.1:5000> en el navegador. Los datos se guardan en
`inventario.db` en el directorio del proyecto.

Para cargar 10 productos de demostración (solo si la tabla está vacía):

```sh
python -m app.demo
```

Las funciones también se pueden importar y ejecutar directamente:

```sh
python -c "from app.registrar_salida import registrar_salida; p={'id': 1, 'nombre': 'Arroz', 'cantidad_actual': 30, 'stock_minimo': 5}; print(registrar_salida(p, 5))"
```

## 5. Pruebas

Con el entorno virtual activado, ejecuta:

```sh
pytest -v
```

Actualmente pasan 104 pruebas (`pytest -q`).

## 6. Estructura

```text
app/
  almacen.py
  demo.py
  errores.py
  registrar_entrada.py
  registrar_salida.py
  web.py
  templates/
    index.html
tests/
  __init__.py
  conftest.py
  test_abuso_producto.py
  test_demo.py
  test_edicion_productos.py
  test_registrar_entrada.py
  test_registrar_salida.py
  test_reglas_semana7.py
  test_web.py
requirements.txt
pytest.ini
pyproject.toml
.env.example
.gitignore
bitacora_ia.md
registro_pruebas.md
registro_pruebas_entradas.md
README.md
```

`inventario.db` se crea localmente al iniciar la pantalla y está excluida de
Git. `.env.example` solo indica que actualmente el proyecto no usa secretos.

## 7. Desviación técnica

El diseño previsto originalmente era **React + Node + MySQL**; se implementó con
**Python + Flask + SQLite** por ajustarse a un PC de 4 GB de RAM, sin conexión a
internet estable y con un solo desarrollador.

## 8. Uso de IA

Las interacciones y decisiones de uso de IA están registradas en
`bitacora_ia.md`.

## 9. Autor y licencia

- **Autor:** Emanuel Catizado Artunduaga.
- **Institución:** Fundación Escuela Tecnológica de Neiva.
- **Docente:** Jorge Trujillo.
- **Licencia:** este repositorio no especifica una licencia.
