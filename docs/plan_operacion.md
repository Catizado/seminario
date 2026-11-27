# Plan de operación

## Copia de seguridad

- Cerrar la aplicación y copiar `inventario.db` a otro lugar (USB u otro disco)
  con la fecha en el nombre, por ejemplo `inventario_2026-11-27.db`.
- Frecuencia sugerida: al cerrar la tienda cada semana [COMPLETAR: confirmar con el dueño].
- `inventario.db` y `inventario_respaldo.db` están en `.gitignore`: no se suben a GitHub.

## Restauración

1. Cerrar la aplicación.
2. Reemplazar `inventario.db` por la copia deseada.
3. Iniciar con `python -m app.web` y revisar el listado y los últimos movimientos.

## Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| El navegador no abre la página | La aplicación no está en ejecución | Ejecutar `python -m app.web` |
| El puerto 5000 está ocupado | Otro programa lo usa | Cerrar el otro programa o reiniciar el PC |
| «No hay suficientes existencias» | La salida supera el stock | Registrar primero la entrada, o corregir la cantidad |
| Un producto «desapareció» | Fue ocultado con Eliminar | Marcar «Ver desactivados» y pulsar Reactivar |
| La hora de un movimiento parece distinta | Huso del sistema mal configurado | Revisar zona horaria del PC (la app usa la hora local) |

## Datos y privacidad

El sistema no guarda datos personales. Si algún día se agregan clientes o
proveedores, antes hay que revisar la Ley 1581 de 2012 (autorización,
finalidad y seguridad).

## Responsables

- Desarrollo y mantenimiento: Emanuel Catizado Artunduaga.
- Datos del inventario: el dueño de la tienda.
