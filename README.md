## ¿Qué aprendiste sobre el flujo entre formulario, vista y template?

El flujo sigue tres capas bien definidas:

1. **Formulario (`forms.py`)** — Define los campos, los widgets (HTML que se renderiza) y las reglas de validación (`clean_<campo>()`). El formulario **no sabe** de vistas ni templates; solo sabe qué datos acepta y si son válidos.

2. **Vista (`views.py`)** — Actúa como **orquestador**: recibe el `request`, decide si es GET (formulario vacío) o POST (datos enviados), vincula los datos al formulario, llama a `is_valid()`, y según el resultado renderiza un template con un contexto (datos + estado).

3. **Template (`contacto.html`)** — Recibe el formulario del contexto y lo renderiza. Usa herencia (`{% extends "base.html" %}`) para reutilizar estructura. Muestra errores campo por campo con `{% for error in field.errors %}`.

**Conexión clave:** El formulario viaja como **variable de contexto** (`{"form": form}`) desde la vista al template. Si el formulario está "bound" (recibió datos), el template renderiza los valores que el usuario ingresó más los errores. Si es GET, renderiza campos vacíos. La misma plantilla sirve para ambos casos.

## ¿Cuál es la ventaja de usar ModelForm?

La principal ventaja es que **elimina código repetitivo** al vincular un formulario directamente con un modelo de base de datos:

| Aspecto | `forms.Form` | `forms.ModelForm` |
|---|---|---|
| Definición de campos | Manual (cada campo se escribe a mano) | Automática desde el modelo (`fields` en `class Meta`) |
| Widgets | Hay que asignarlos manualmente | Se pueden personalizar, pero los defaults vienen del modelo |
| Validación | Se escribe toda desde cero | Hereda validaciones del modelo (`max_length`, `null`, etc.) |
| Guardado | No existe; hay que hacerlo manualmente | `form.save()` crea/actualiza el registro en una línea |

Además, `ModelForm` garantiza **consistencia**: los campos en el formulario siempre coinciden con los del modelo, y cualquier cambio en el modelo (ej: agregar un campo) se refleja automáticamente si usas `fields = "__all__"`.

## Captura de formulario y mensaje de error en pantalla

![Error de formulario](img/error_pantalla.png)