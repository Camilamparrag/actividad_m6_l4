# Detalle de Conceptos — Formularios en Django

Guía complementaria que explica **cada línea, cada import, cada tag** del ejercicio de formularios.

---

## Índice

1. [Estructura de archivos](#1-estructura-de-archivos)
2. [settings.py — Configuración del proyecto](#2-settingspy--configuración-del-proyecto)
3. [forms.py — Formularios](#3-formspy--formularios)
4. [views.py — Vistas](#4-viewspy--vistas)
5. [urls.py — Rutas](#5-urlspy--rutas)
6. [Templates — Sistema de plantillas](#6-templates--sistema-de-plantillas)
7. [Petición HTTP request.GET vs request.POST](#7-petición-http-requestget-vs-requestpost)
8. [Flujo completo de datos](#8-flujo-completo-de-datos)
9. [Glosario](#9-glosario)

---

## 1. Estructura de archivos

```
config/                          ← Proyecto (configuración general)
├── settings.py                  ← Configuración global
└── urls.py                      ← Rutas raíz

core/                            ← App (nuestra aplicación)
├── templates/
│   └── core/
│       ├── base.html            ← Template base (estructura HTML común)
│       └── contacto.html        ← Template del formulario
├── forms.py                     ← Formularios (ContactoForm, ConsultaContactoForm)
├── models.py                    ← Modelos (ConsultaContacto)
├── views.py                     ← Vistas (lógica de cada página)
└── urls.py                      ← Rutas de la app

manage.py                        ← CLI de Django
```

**Regla de oro:** El proyecto **config** sabe qué apps existen. La app **core** contiene la lógica de negocio.

---

## 2. `settings.py` — Configuración del proyecto

### 2.1. `INSTALLED_APPS`

```python
INSTALLED_APPS = [
    "django.contrib.admin",        # Panel admin
    "django.contrib.auth",         # Sistema de usuarios
    "django.contrib.contenttypes", # Tipos de contenido (relaciones)
    "django.contrib.sessions",     # Sesiones
    "django.contrib.messages",     # Mensajes flash
    "django.contrib.staticfiles",  # Archivos estáticos (CSS, JS)
    "core",                        # ← NUESTRA APP. Sin esto Django no sabe que existe.
]
```

**¿Qué pasa si no registro la app?**

```
django.core.exceptions.ImproperlyConfigured: Requested ... but app is not in INSTALLED_APPS
```

Django necesita saber qué apps existen para:
- Encontrar templates (`core/templates/`)
- Encontrar archivos estáticos
- Ejecutar migraciones
- Usar `reverse()` para URLs

### 2.2. `TEMPLATES`

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],                     # Directorios adicionales de templates
        "APP_DIRS": True,               # ← Busca templates dentro de cada app
        ...
    },
]
```

`APP_DIRS: True` le dice a Django: "busca carpetas `templates/` dentro de cada `INSTALLED_APPS`". Por eso nuestra estructura es `core/templates/core/base.html`.

---

## 3. `forms.py` — Formularios

### 3.1. Importaciones

```python
from django import forms
from .models import ConsultaContacto  # Solo para ModelForm
```

| Importación | Origen | ¿Qué trae? |
|---|---|---|
| `from django import forms` | Paquete `django.forms` | Clases `Form`, `ModelForm`, campos (`CharField`, `EmailField`, etc.), widgets (`TextInput`, `Textarea`) y validaciones (`ValidationError`) |
| `from .models import ConsultaContacto` | `core/models.py` (relativo) | El modelo para el ModelForm |

**El `.` en `from .models`** significa "desde el mismo paquete" (la app `core`). Equivale a `from core.models import ConsultaContacto`.

### 3.2. `forms.Form` — Formulario sin modelo

```python
class ContactoForm(forms.Form):
```

**`forms.Form`** es la clase base para formularios **no vinculados a un modelo**. Úsalo cuando:
- Los datos no vienen de la BD (búsqueda, filtros)
- Necesitas campos que no existen en tu modelo (confirmación, captcha)
- Quieres control total sobre los campos

### 3.3. Campos del formulario

```python
nombre = forms.CharField(
    label="Nombre",          # Texto que se muestra en <label>
    max_length=100,          # Longitud máxima (validación automática)
    widget=forms.TextInput(  # Widget → control HTML que se renderiza
        attrs={"placeholder": "Tu nombre"}  # Atributos HTML
    ),
)
```

**Tabla de campos comunes:**

| Campo Django | HTML generado | Uso |
|---|---|---|
| `CharField` | `<input type="text">` | Texto corto |
| `EmailField` | `<input type="email">` | Correo electrónico (valida formato) |
| `CharField(widget=Textarea)` | `<textarea>` | Texto largo |

### 3.4. Widgets

```python
widget=forms.TextInput(attrs={"placeholder": "Tu nombre"})
widget=forms.EmailInput(attrs={"placeholder": "tu@email.com"})
widget=forms.Textarea(attrs={"placeholder": "Escribe...", "rows": 5})
```

**Widget** = "¿cómo se renderiza este campo en HTML?"

| Widget | HTML |
|---|---|
| `TextInput` | `<input type="text">` |
| `EmailInput` | `<input type="email">` |
| `Textarea` | `<textarea></textarea>` |
| `PasswordInput` | `<input type="password">` |
| `Select` | `<select><option>...</select>` |

**`attrs`** es un diccionario que se convierte en atributos HTML del tag generado:

```python
attrs={"class": "form-control", "placeholder": "Tu nombre", "id": "id_nombre"}
# → <input class="form-control" placeholder="Tu nombre" id="id_nombre" ...>
```

### 3.5. Validación: `clean_<campo>()`

```python
def clean_mensaje(self):
    mensaje = self.cleaned_data.get("mensaje", "")
    if len(mensaje) < 10:
        raise forms.ValidationError("El mensaje debe tener al menos 10 caracteres.")
    return mensaje
```

**¿Cómo funciona el sistema de validación?**

```
request.POST → form.is_valid()
                    │
                    ▼
        1. Validación por campo (built-in)
           ─ CharField → ¿max_length? ¿required?
           ─ EmailField → ¿formato de email?
                    │
                    ▼
        2. clean_<campo>() — VALIDADOR PROPIO
           ─ Si existe clean_mensaje(), se ejecuta
           ─ Si raise ValidationError → error en ese campo
           ─ Si return valor → ese valor va a cleaned_data
                    │
                    ▼
        3. clean() — validación cruzada (varios campos)
                    │
                    ▼
         cleaned_data listo para usar
```

**Conceptos clave:**

| Concepto | ¿Qué es? |
|---|---|
| `self.cleaned_data` | Diccionario con datos **válidos** después de `is_valid()`. Solo contiene los campos que pasaron todas las validaciones. |
| `ValidationError` | Excepción que Django captura y asocia al campo correspondiente. |
| `return mensaje` | **Obligatorio.** El valor retornado es el que se guarda en `cleaned_data`. |

**¿Por qué return al final?** Porque `clean_mensaje()` puede **modificar** el valor (ej: limpiar espacios, capitalizar). Si solo validas y no devuelves nada → `cleaned_data["mensaje"]` será `None`.

### 3.6. `forms.ModelForm` — Formulario desde modelo

```python
class ConsultaContactoForm(forms.ModelForm):
    class Meta:
        model = ConsultaContacto          # Modelo vinculado
        fields = ["nombre", "correo", "mensaje"]  # Campos a incluir
        widgets = {
            "nombre": forms.TextInput(...),
            ...
        }

    def clean_mensaje(self):  # ← Misma validación personalizada
        ...
```

**Diferencia fundamental:**

| `forms.Form` | `forms.ModelForm` |
|---|---|
| Defines **todos** los campos manualmente | Los campos se heredan del modelo (`fields`) |
| `cleaned_data` tiene los datos | Además de `cleaned_data`, puedes llamar `form.save()` |
| No hay `save()` | `form.save()` crea/actualiza un registro en BD |
| Útil para formularios que no guardan en BD | Útil para CRUD de modelos |

**`class Meta`** es una clase interna que le da **metadatos** al formulario: qué modelo usar y qué campos incluir.

**`fields = "__all__"`** incluye todos los campos del modelo (usar con cuidado, podría exponer campos sensibles).

---

## 4. `views.py` — Vistas

### 4.1. Importaciones

```python
from django.shortcuts import render, redirect
from .forms import ContactoForm  # o ConsultaContactoForm
```

| Importación | ¿Qué hace? |
|---|---|
| `render(request, template, context)` | Combina un template con datos (`context`) y devuelve un `HttpResponse` |
| `redirect("nombre_url")` | Redirige el navegador a otra URL (código 302) |

**`render()` por dentro:**

```
render(request, "template.html", {"clave": valor})
           │                     │
           ▼                     ▼
    HttpRequest + diccionario
           │
           ▼
   Carga "template.html"
   Reemplaza {{ clave }} por valor
   Ejecuta {% tags %}
           │
           ▼
   Devuelve HttpResponse (HTML listo)
```

### 4.2. La vista `contacto`

```python
def contacto(request):
```

**`request`** es un objeto `HttpRequest` que Django crea automáticamente. Contiene:

| Atributo | Contenido |
|---|---|
| `request.method` | `"GET"` o `"POST"` (string en MAYÚSCULAS) |
| `request.GET` | `QueryDict` con parámetros de la URL (`?nombre=Juan`) |
| `request.POST` | `QueryDict` con datos del formulario enviado |
| `request.user` | Objeto del usuario autenticado (o `AnonymousUser`) |
| `request.session` | Diccionario de sesión |
| `request.FILES` | Archivos subidos |

### 4.3. Patrón GET / POST

```python
def contacto(request):
    if request.method == "POST":
        # 1. Vinculamos el formulario con los datos recibidos
        form = ContactoForm(request.POST)

        # 2. Validamos
        if form.is_valid():
            # 3. Éxito → guardar o mostrar mensaje
            return render(request, "core/contacto.html", {"form": form, "exito": True})

    else:  # GET (o cualquier otro método)
        # Formulario vacío
        form = ContactoForm()

    # 4. Renderizar (llega aquí si GET o si POST inválido)
    return render(request, "core/contacto.html", {"form": form})
```

**¿Por qué el `else` separado?**

Para que en **GET** el formulario esté vacío, y en **POST inválido** el formulario se renderice **con los datos que el usuario ya escribió + errores**. Si hicieras:

```python
form = ContactoForm()  # ← siempre vacío
if request.method == "POST":
    form = ContactoForm(request.POST)  # ← se sobreescribe
```

Funciona igual, pero el patrón con `else` es más claro.

### 4.4. `form.is_valid()` paso a paso

```
request.POST = {"nombre": "Juan", "correo": "juan@", "mensaje": "corto"}
                    │
                    ▼
form = ContactoForm(request.POST)
    form.is_bound = True  (tiene datos vinculados)
                    │
                    ▼
form.is_valid()
    │
    ├── 1. ¿Cada campo requerido tiene valor?
    │      nombre: ✓ "Juan"
    │      correo: ✓ "juan@" (falla validación EmailField)
    │      mensaje: ✓ "corto"
    │
    ├── 2. ¿Cada campo pasa sus validadores?
    │      nombre: ✓ (max 100)
    │      correo: ✗ "juan@" no es email válido
    │      mensaje: ✓ (no hay validador built-in de longitud)
    │
    ├── 3. ¿Existe clean_nombre()? No → saltar
    ├── 4. ¿Existe clean_correo()? No → saltar
    ├── 5. ¿Existe clean_mensaje()? Sí →
    │      len("corto") = 5 < 10 → ValidationError
    │
    └── Resultado: is_valid() = False
                    │
                    ▼
   form.errors = {
       "correo": ["Introduzca una dirección de correo electrónico válida."],
       "mensaje": ["El mensaje debe tener al menos 10 caracteres."]
   }
```

### 4.5. Vista con ModelForm + `form.save()`

```python
def contacto(request):
    if request.method == "POST":
        form = ConsultaContactoForm(request.POST)
        if form.is_valid():
            form.save()  # ← INSERT INTO consulta_contacto VALUES (...)
            return redirect("contacto_exitoso")  # ← redirige para evitar reenvío
    else:
        form = ConsultaContactoForm()

    return render(request, "core/contacto.html", {"form": form})
```

**`form.save()`** hace:
1. Toma `cleaned_data`
2. Crea una instancia de `ConsultaContacto`
3. Llama `instancia.save()` → `INSERT INTO ...`
4. Devuelve la instancia creada

**¿Por qué `redirect()` en vez de `render()`?**

Si haces `render()` en un POST exitoso y el usuario presiona **F5** (recargar), el navegador reenvía el POST → se duplica el registro. Con `redirect()` el navegador hace un GET a la nueva URL, y F5 ya no reenvía datos.

Patrón llamado **POST-Redirect-Get (PRG)**.

---

## 5. `urls.py` — Rutas

### 5.1. App URLs (`core/urls.py`)

```python
from django.urls import path
from . import views

urlpatterns = [
    path("contacto/", views.contacto, name="contacto"),
]
```

| Parte | ¿Qué significa? |
|---|---|
| `path("contacto/", ...)` | Cuando alguien visita `/contacto/`, ejecuta `views.contacto` |
| `name="contacto"` | Identificador único para usar en templates (`{% url "contacto" %}`) y vistas (`redirect("contacto")`) |
| `from . import views` | Importa `core/views.py` |

### 5.2. Proyecto URLs (`config/urls.py`)

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
]
```

**`include()`** delega el ruteo a `core/urls.py`. Cuando Django ve `include("core.urls")`, corta el prefijo `""` y pasa el resto a `core/urls.py`.

```
Petición: /contacto/
    │
    ▼
config/urls.py → ¿Algún path coincide?
    │
    ├── "admin/" → No
    └── "" → Sí → include("core.urls")
                 │
                 ▼
             core/urls.py → ¿Algún path coincide?
                 │
                 └── "contacto/" → Sí → views.contacto(request)
```

### 5.3. Namespace y `name`

```python
path("contacto/", views.contacto, name="contacto")
```

El `name` se usa en templates y vistas:

```html
<!-- En el template -->
<a href="{% url 'contacto' %}">Ir a contacto</a>
```

```python
# En la vista
return redirect("contacto")
```

Django busca entre todos los `urlpatterns` el que tenga `name="contacto"` y genera la URL.

**Ventaja:** Si cambias la ruta de `"contacto/"` a `"contactanos/"`, solo cambias el `path()` — todos los `{% url %}` y `redirect()` siguen funcionando.

---

## 6. Templates — Sistema de plantillas

### 6.1. `base.html` — Template base

```html
<!DOCTYPE html>
<html lang="es">
<head>
    ...
    <title>{% block title %}Mi Proyecto{% endblock %}</title>
</head>
<body>
    <div class="container">
        {% block content %}
        {% endblock %}
    </div>
</body>
</html>
```

**Tags de template:**

| Tag | Función |
|---|---|
| `{% block nombre %}` | Define una sección que las plantillas hijas pueden **reemplazar** |
| `{% endblock %}` | Cierra un bloque |
| `{% extends "ruta" %}` | Indica que esta plantilla hereda de otra |

**Herencia de templates (puzzle):**

```
base.html:           contacto.html:             Resultado final:
┌──────────┐         ┌──────────┐              ┌──────────────┐
│ <html>   │         │ extends  │              │ <html>       │
│ <head>   │         │ base     │              │ <head>       │
│  ┌─block ┤         │ ┌─block  │              │  ┌─CONTACTO──┤ ← reemplazó
│  │ title─┤   +     │ │ title  │    =====>    │  │ title     │
│  └──┘     │         │ │ CONTAC │              │  └───────────┘
│ <body>    │         │ └──┘     │              │ <body>       │
│  ┌─block ┤         │ ┌─block  │              │  ┌─<form>────┤ ← reemplazó
│  │ content│        │ │ content│              │  │ content   │
│  └──┘     │         │ │ <form> │              │  │ </form>   │
│ </html>   │         │ └──┘     │              │  └───────────┘
└──────────┘         └──────────┘              │ </html>      │
                                               └──────────────┘
```

**Reglas:**
1. `{% extends %}` debe ser lo **primero** en el archivo (antes de cualquier HTML)
2. Puedes tener múltiples `{% block %}` en una plantilla
3. Los bloques pueden tener **contenido por defecto** (lo que va entre `{% block %}` y `{% endblock %}`)

### 6.2. `contacto.html` — Template del formulario

```html
{% extends "core/base.html" %}

{% block title %}Contacto{% endblock %}

{% block content %}
    <h1>Formulario de Contacto</h1>

    {% if exito %}
        <p style="color: green;">✅ Mensaje enviado correctamente.</p>
    {% endif %}

    <form method="post" novalidate>
        {% csrf_token %}

        {% for field in form %}
            <div>
                <label for="{{ field.id_for_label }}">{{ field.label }}</label>
                {{ field }}
                {% if field.errors %}
                    <ul class="errorlist">
                        {% for error in field.errors %}
                            <li>{{ error }}</li>
                        {% endfor %}
                    </ul>
                {% endif %}
            </div>
        {% endfor %}

        <button type="submit">Enviar</button>
    </form>
{% endblock %}
```

### 6.3. Explicación de cada tag del template

#### `{% extends "core/base.html" %}`

Le dice a Django: "esta plantilla hereda de `core/base.html`. Solo voy a rellenar algunos bloques."

#### `{% block title %}Contacto{% endblock %}`

Rellena el bloque `title` de `base.html`. Si esta plantilla no definiera `{% block title %}`, se usaría el valor por defecto `"Mi Proyecto"`.

#### `{% if exito %}`

```python
# En la vista:
return render(request, "core/contacto.html", {"form": form, "exito": True})
#                                                              ────┬────
#                                                                  ▼
# En el template: {% if exito %} → True → se muestra el mensaje
```

`exito` es una variable del **contexto**. Si existe y es verdadera, se ejecuta el contenido del `{% if %}`.

#### `{% csrf_token %}`

Genera un input oculto:

```html
<input type="hidden" name="csrfmiddlewaretoken" value="a1b2c3d4e5...">
```

**¿Por qué es obligatorio?** Protege contra **CSRF** (Cross-Site Request Forgery). Django verifica que el token coincida con el de la sesión. Sin él → error 403 Forbidden.

#### `{% for field in form %}`

Itera sobre los campos del formulario. `field` es un objeto `BoundField` con propiedades:

| Propiedad | Descripción | Ejemplo |
|---|---|---|
| `field.label` | Texto del label | `"Nombre"` |
| `field.id_for_label` | ID del input para el atributo `for` del label | `"id_nombre"` |
| `field.html_name` | Nombre del campo en HTML | `"nombre"` |
| `field.errors` | Lista de errores del campo | `["Este campo es obligatorio."]` |
| `field.value()` | Valor actual del campo | `"Juan"` |
| `{{ field }}` | Renderiza el widget completo | `<input type="text" ...>` |

#### `{{ field }}` vs `{{ field.value }}`

`{{ field }}` renderiza el **widget completo** (input + atributos).

`{{ field.value }}` solo muestra el **valor** del campo (útil para depuración o readonly).

#### `{{ field.id_for_label }}` y el atributo `for`

```html
<label for="{{ field.id_for_label }}">{{ field.label }}</label>
<!-- Genera: -->
<label for="id_nombre">Nombre</label>
```

El `for` del label se vincula con el `id` del input. Al hacer clic en el label, el navegador enfoca el input.

#### `{% if field.errors %}` y `field.errors`

`field.errors` es un `ErrorList` (similar a una lista). Si tiene elementos, renderiza los errores:

```html
{% if field.errors %}
    <ul class="errorlist">
        {% for error in field.errors %}
            <li>{{ error }}</li>
        {% endfor %}
    </ul>
{% endif %}
```

### 6.4. Tags de plantilla — Resumen

| Tag | Tipo | ¿Qué hace? |
|---|---|---|
| `{% extends %}` | Herencia | Declara herencia de plantilla base |
| `{% block %}` | Herencia | Define / rellena una sección |
| `{% if %}` / `{% endif %}` | Control | Condicional |
| `{% for %}` / `{% endfor %}` | Control | Bucle |
| `{% csrf_token %}` | Seguridad | Token CSRF |
| `{{ variable }}` | Variable | Muestra el valor de una variable |
| `{{ variable.atributo }}` | Variable | Accede a un atributo o método |

### 6.5. `{{ form.as_p }}` — Atajo

```html
<form method="post" novalidate>
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enviar</button>
</form>
```

**`form.as_p`** renderiza todos los campos envueltos en `<p>` tags:

```html
<form method="post" novalidate>
    <input type="hidden" name="csrfmiddlewaretoken" value="...">
    <p>
        <label for="id_nombre">Nombre:</label>
        <input type="text" name="nombre" id="id_nombre">
    </p>
    <p>
        <label for="id_correo">Correo electrónico:</label>
        <input type="email" name="correo" id="id_correo">
    </p>
    ...
    <button type="submit">Enviar</button>
</form>
```

**Variantes:**

| Método | HTML generado |
|---|---|
| `form.as_p` | Campos envueltos en `<p>` |
| `form.as_table` | Campos dentro de `<table>` |
| `form.as_ul` | Campos dentro de `<li>` |
| `form.as_div` | Campos dentro de `<div>` (Django 5.0+) |
| Manual (`{% for %}`) | Control total |

---

## 7. Petición HTTP — `request.GET` vs `request.POST`

### 7.1. Métodos HTTP

```
GET  /contacto/                 → Muestra formulario vacío
POST /contacto/  (datos)        → Procesa formulario
```

| Método | Uso | Datos viajan en |
|---|---|---|
| **GET** | Solicitar datos (leer) | URL: `/buscar?q=algo` |
| **POST** | Enviar datos (crear/modificar) | Cuerpo de la petición |

### 7.2. `request.GET` — QueryDict

```python
# URL: /buscar/?q=django&page=2
request.GET["q"]      # "django"
request.GET["page"]   # "2"
request.GET.get("q")  # "django" (seguro, no lanza error si falta)
```

### 7.3. `request.POST` — QueryDict

```python
# Formulario enviado con method="post"
# Campos: nombre=Juan, correo=juan@email.com, mensaje=Hola mundo
request.POST["nombre"]   # "Juan"
request.POST["correo"]   # "juan@email.com"
request.POST.get("mensaje")  # "Hola mundo"
```

### 7.4. `novalidate` en el `<form>`

```html
<form method="post" novalidate>
```

**`novalidate`** desactiva la validación nativa del navegador. Sin esto, el navegador valida antes de enviar:

- Campos requeridos → "Please fill out this field"
- Email inválido → "Please enter an email address"

**¿Por qué desactivarla?** Para que podamos ver los errores **de Django** (los que definimos en `clean_mensaje()`), no los del navegador. En producción, muchos equipos la mantienen activada y usan ambas validaciones.

---

## 8. Flujo completo de datos

### 8.1. GET — Formulario vacío

```
Navegador: GET /contacto/
    │
    ▼
Django recibe request.method = "GET"
    │
    ▼
views.contacto(request)
    │
    ├── ¿method == "POST"? → NO
    │
    ├── form = ContactoForm()  ← vacío, sin datos
    │
    └── render("core/contacto.html", {"form": form})
    │
    ▼
Template: {% for field in form %}
          {{ field }} renderiza <input> vacío
    │
    ▼
Navegador muestra formulario vacío
```

### 8.2. POST — Formulario inválido

```
Navegador: POST /contacto/
    Body: nombre=Juan&correo=juan@&mensaje=corto
    │
    ▼
Django recibe request.method = "POST"
    request.POST = {"nombre": "Juan", "correo": "juan@", "mensaje": "corto"}
    │
    ▼
views.contacto(request)
    │
    ├── form = ContactoForm(request.POST)  ← VINCULADO
    │
    ├── form.is_valid() → False
    │     form.errors = {
    │       "correo": ["Introduzca una dirección de correo válida."],
    │       "mensaje": ["El mensaje debe tener al menos 10 caracteres."]
    │     }
    │
    └── render("core/contacto.html", {"form": form})
    │
    ▼
Template: {% for field in form %}
          {{ field }} renderiza <input value="Juan"> ← conserva datos
          {% if field.errors %} → se muestra el error
    │
    ▼
Navegador muestra formulario con datos + errores
```

### 8.3. POST — Formulario válido

```
Navegador: POST /contacto/
    Body: nombre=Juan&correo=juan@mail.com&mensaje=Hola mundo
    │
    ▼
views.contacto(request)
    │
    ├── form = ContactoForm(request.POST)
    ├── form.is_valid() → True
    │     form.cleaned_data = {
    │       "nombre": "Juan",
    │       "correo": "juan@mail.com",
    │       "mensaje": "Hola mundo"
    │     }
    │
    ├── return render(..., {"form": form, "exito": True})
    │
    ▼
Template: {% if exito %} → True → "Mensaje enviado correctamente."
    │
    ▼
Navegador muestra mensaje de éxito
```

---

## 9. Glosario

| Término | Definición |
|---|---|
| **Form** | Clase que define campos, validación y renderizado de formularios HTML |
| **ModelForm** | Formulario basado en un modelo Django, con `save()` automático |
| **Widget** | Define el HTML de un campo (input, textarea, select, etc.) |
| **Bound form** | Formulario vinculado a datos (`Form(data)`) — puede tener errores |
| **Unbound form** | Formulario vacío — no tiene datos ni errores |
| **`cleaned_data`** | Diccionario con datos validados y "limpios" después de `is_valid()` |
| **`is_bound`** | `True` si el formulario recibió datos (aunque sean inválidos) |
| **CSRF** | Cross-Site Request Forgery — ataque que Django previene con el token |
| **POST-Redirect-Get** | Patrón: POST → redirect → GET para evitar reenvío del formulario |
| **Template** | Archivo HTML con tags de Django (`{{ }}`, `{% %}`) |
| **Contexto** | Diccionario de variables que se pasa a un template (`{"form": form}`) |
| **`include()`** | Función de URLs que delega el ruteo a otra app |
| **`render()`** | Combina template + contexto → devuelve `HttpResponse` |
| **`redirect()`** | Devuelve una respuesta HTTP 302 → navegador va a otra URL |
| **`ValidationError`** | Excepción lanzada en validación → Django la captura y la muestra en el campo |
| **`QueryDict`** | Diccionario especial de Django (request.GET, request.POST) que permite claves múltiples |
| **`novalidate`** | Atributo HTML que desactiva validación del navegador |
