# Guía de despliegue (instalación local)

## Requisitos

- Python 3.10 o superior.
- Sin internet en ejecución. Para instalar las dependencias sí se necesita red una vez.

## Instalación

Linux o macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Datos de demostración (opcional)

```sh
python -m app.demo
```

Carga 10 productos sintéticos solo si la tabla está vacía.

## Ejecución

```sh
python -m app.web
```

Abrir <http://127.0.0.1:5000>. Los datos quedan en `inventario.db`.

## Variables de entorno

- `SECRET_KEY` (opcional): firma los mensajes de aviso. Si no existe, se genera
  una al iniciar. No hay otros secretos (`.env.example`).

## Verificación posterior a la instalación

```sh
pytest -q
```

Deben pasar todas las pruebas. En GitHub, el mismo control corre en
`.github/workflows/ci.yml`.

## Actualización

Al abrir una base de datos antigua, `conectar()` agrega las columnas `activo` y
`precio` si faltan, sin perder datos. Antes de actualizar, copiar `inventario.db`.
