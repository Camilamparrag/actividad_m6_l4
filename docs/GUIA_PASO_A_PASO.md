# Guía Paso a Paso — Formularios en Django (Form y ModelForm)

## Requisitos previos

- **Python 3.10+** instalado
- **pip** (gestor de paquetes)
- **venv** (entornos virtuales, viene con Python)
- Conexión a internet para instalar paquetes

---

## 1. Crear entorno virtual

```bash
# Desde la raíz del proyecto
python3 -m venv .venv
```

Activar el entorno:

| Sistema | Comando |
|---------|---------|
| Linux / macOS | `source .venv/bin/activate` |
| Windows (cmd) | `.venv\Scripts\activate` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |

Sabrás que está activo porque aparece `(.venv)` al inicio de la línea de comandos.

---

## 2. Instalar Django

```bash
pip install django
```

Verificar instalación:

```bash
python -m django --version
```

Congelar dependencias:

```bash
pip freeze > requirements.txt
```

---

## 3. Crear proyecto Django

Usamos `config` como nombre del proyecto:

```bash
django-admin startproject config .
```

El `.` (punto) al final hace que cree los archivos dentro del directorio actual, no en una subcarpeta.

**Estructura generada:**

```
config/
├── __init__.py
├── asgi.py
├── settings.py
├── urls.py
└── wsgi.py
manage.py
```

---

## 4. Crear app

```bash
python manage.py startapp core
```

Esto crea la carpeta `core/` con los archivos base de una aplicación Django.

**Estructura generada:**

```
core/
├── __init__.py
├── admin.py
├── apps.py
├── migrations/
│   └── __init__.py
├── models.py
├── tests.py
└── views.py
```

### 4.1. Registrar la app en `settings.py`

Abrir `config/settings.py` y agregar `"core"` en `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",  # <--- nuestra app
]
```

### 4.2. (Opcional) Configurar idioma y zona horaria

En `config/settings.py`:

```python
LANGUAGE_CODE = "es-es"
TIME_ZONE = "America/Santiago"
```

---

## 5. Template base — `base.html`

Crear la carpeta de templates:

```bash
mkdir -p core/templates/core
```

Dentro de `core/templates/core/` crear `base.html`:

**Archivo:** `core/templates/core/base.html`

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Mi Proyecto{% endblock %}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .errorlist {
            color: #dc3545;
            list-style: none;
            padding: 0;
            font-size: 0.9rem;
        }
        .errorlist li {
            margin-bottom: 0.25rem;
        }
        .field-error {
            border-color: #dc3545;
        }
    </style>
</head>
<body>
    <div class="container">
        {% block content %}
        {% endblock %}
    </div>
</body>
</html>
```

> **Explicación:** `{% block content %}` es un marcador que las plantillas hijas pueden llenar. `{% extend "base.html" %}` en una plantilla hija reemplaza este bloque con contenido propio.

---

## 6. Formulario personalizado — `ContactoForm`

Crear `core/forms.py`:

```python
from django import forms


class ContactoForm(forms.Form):
    nombre = forms.CharField(
        label="Nombre",
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Tu nombre"}),
    )
    correo = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"placeholder": "tu@email.com"}),
    )
    mensaje = forms.CharField(
        label="Mensaje",
        widget=forms.Textarea(attrs={"placeholder": "Escribe tu mensaje aquí...", "rows": 5}),
    )

    def clean_mensaje(self):
        """
        Valida que el mensaje tenga al menos 10 caracteres.
        clean_<nombre_campo>() → validador específico para ese campo.
        """
        mensaje = self.cleaned_data.get("mensaje", "")
        if len(mensaje) < 10:
            raise forms.ValidationError("El mensaje debe tener al menos 10 caracteres.")
        return mensaje
```

### Conceptos clave

| Concepto | Explicación |
|----------|-------------|
| `forms.Form` | Formulario sin modelo asociado. |
| `widget` | Controla el HTML del campo (input, textarea, etc.). |
| `attrs` | Atributos HTML adicionales (placeholder, class, etc.). |
| `clean_<campo>()` | Método de validación específico. Se llama automáticamente. |
| `cleaned_data` | Diccionario con los datos **limpios y validados**. |
| `ValidationError` | Lanzarlo dentro de `clean_*()` agrega el error a ese campo. |

---

## 7. Vista para procesar el formulario

En `core/views.py`:

```python
from django.shortcuts import render
from .forms import ContactoForm


def contacto(request):
    """
    Vista que maneja el formulario de contacto.
    - GET → muestra el formulario vacío.
    - POST → valida y muestra éxito o errores.
    """
    if request.method == "POST":
        form = ContactoForm(request.POST)
        if form.is_valid():
            # Aquí procesaríamos los datos (ej: enviar email, guardar en BD)
            # Por ahora solo mostramos éxito en la misma página.
            return render(request, "core/contacto.html", {"form": form, "exito": True})
    else:
        form = ContactoForm()

    return render(request, "core/contacto.html", {"form": form})
```

### ¿Qué pasa aquí?

1. **GET:** Se crea un `ContactoForm()` vacío → usuario ve campos en blanco.
2. **POST:** Se crea `ContactoForm(request.POST)` → se "vincula" con datos enviados.
3. `form.is_valid()` corre todas las validaciones (incluyendo `clean_mensaje()`).
4. Si es válido → `cleaned_data` tiene los datos. Se renderiza con `exito=True`.
5. Si no es válido → el formulario se renderiza con los errores automáticamente.

---

## 8. Template `contacto.html`

Crear `core/templates/core/contacto.html`:

```html
{% extends "core/base.html" %}

{% block title %}Contacto{% endblock %}

{% block content %}
    <h1>Formulario de Contacto</h1>

    {% if exito %}
        <p style="color: green; font-weight: bold;">
            ✅ Mensaje enviado correctamente.
        </p>
    {% endif %}

    <form method="post" novalidate>
        {% csrf_token %}

        {% for field in form %}
            <div style="margin-bottom: 1rem;">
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

### Alternativa: Renderizar con `form.as_p`

Si prefieres menos código (pero menos control visual):

```html
<form method="post" novalidate>
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Enviar</button>
</form>
```

### Explicación de cada parte

| Elemento | Función |
|----------|---------|
| `{% extends "core/base.html" %}` | Hereda la estructura de la plantilla base. |
| `{% block content %}...{% endblock %}` | Contenido que se inserta en el bloque de base.html. |
| `{% csrf_token %}` | Token de seguridad obligatorio en formularios POST. |
| `novalidate` | Desactiva la validación nativa del navegador (para ver los errores de Django). |
| `field.errors` | Lista de errores del campo (viene de `ValidationError`). |
| `field.id_for_label` | ID único del campo, vincula `<label>` con `<input>`. |

---

## 9. Configurar URLs

### 9.1. URLs de la app — `core/urls.py`

Crear `core/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path("contacto/", views.contacto, name="contacto"),
]
```

### 9.2. Incluir en las URLs del proyecto — `config/urls.py`

Modificar `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include  # ← agregar include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),  # ← incluir URLs de core
]
```

---

## 10. Probar

```bash
python manage.py runserver
```

Abrir en el navegador: [http://127.0.0.1:8000/contacto/](http://127.0.0.1:8000/contacto/)

**Pruebas rápidas:**
1. Enviar formulario vacío → deben aparecer errores en todos los campos.
2. Escribir mensaje de menos de 10 caracteres → error solo en "mensaje".
3. Llenar todo correctamente → mensaje de éxito.

---

## 11. (Opcional) ModelForm — `ConsultaContacto`

### 11.1. Crear el modelo

En `core/models.py`:

```python
from django.db import models


class ConsultaContacto(models.Model):
    nombre = models.CharField(max_length=100)
    correo = models.EmailField()
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.correo} ({self.fecha.strftime('%d/%m/%Y')})"
```

| Campo | Tipo | Explicación |
|-------|------|-------------|
| `nombre` | `CharField(max_length=100)` | Texto corto. |
| `correo` | `EmailField` | Valida que sea un email válido. |
| `mensaje` | `TextField` | Texto largo sin límite. |
| `fecha` | `DateTimeField(auto_now_add=True)` | Se asigna automáticamente al crear. |

### 11.2. Hacer migraciones

```bash
python manage.py makemigrations
python manage.py migrate
```

### 11.3. Crear el ModelForm

Agregar al mismo `core/forms.py`:

```python
from django import forms
from .models import ConsultaContacto


class ContactoForm(forms.Form):
    # ... (código anterior) ...


class ConsultaContactoForm(forms.ModelForm):
    class Meta:
        model = ConsultaContacto
        fields = ["nombre", "correo", "mensaje"]
        widgets = {
            "nombre": forms.TextInput(attrs={"placeholder": "Tu nombre"}),
            "correo": forms.EmailInput(attrs={"placeholder": "tu@email.com"}),
            "mensaje": forms.Textarea(attrs={"placeholder": "Escribe tu mensaje...", "rows": 5}),
        }

    def clean_mensaje(self):
        mensaje = self.cleaned_data.get("mensaje", "")
        if len(mensaje) < 10:
            raise forms.ValidationError("El mensaje debe tener al menos 10 caracteres.")
        return mensaje
```

### ¿Diferencia entre Form y ModelForm?

| `forms.Form` | `forms.ModelForm` |
|---|---|
| No está vinculado a un modelo. | Se basa en un modelo existente. |
| Hay que definir cada campo manualmente. | Los campos se infieren del modelo (`fields`). |
| Al validar, los datos quedan en `cleaned_data`. | Al validar, se puede llamar `form.save()` para guardar en BD. |

### 11.4. Vista que guarda en BD

En `core/views.py`, puedes reemplazar la vista anterior o crear una nueva:

```python
from django.shortcuts import render, redirect
from .forms import ConsultaContactoForm


def contacto(request):
    if request.method == "POST":
        form = ConsultaContactoForm(request.POST)
        if form.is_valid():
            form.save()  # ← guarda automáticamente en la BD
            return redirect("contacto_exitoso")
    else:
        form = ConsultaContactoForm()

    return render(request, "core/contacto.html", {"form": form})


def contacto_exitoso(request):
    return render(request, "core/contacto_exitoso.html")
```

Y agregar la URL en `core/urls.py`:

```python
path("contacto/exito/", views.contacto_exitoso, name="contacto_exitoso"),
```

---

## 12. Resumen de comandos útiles

| Comando | Qué hace |
|---------|----------|
| `python -m django --version` | Versión de Django instalada. |
| `django-admin startproject config .` | Crear proyecto en directorio actual. |
| `python manage.py startapp core` | Crear nueva app. |
| `python manage.py runserver` | Iniciar servidor de desarrollo. |
| `python manage.py makemigrations` | Detectar cambios en modelos. |
| `python manage.py migrate` | Aplicar migraciones a la BD. |
| `python manage.py shell` | Consola interactiva de Django. |
| `pip freeze > requirements.txt` | Guardar dependencias instaladas. |

---

## 13. Flujo completo resumido

```
1. python -m venv .venv && source .venv/bin/activate
2. pip install django
3. django-admin startproject config .
4. python manage.py startapp core
5. Agregar "core" a INSTALLED_APPS
6. Crear forms.py con ContactoForm
7. Crear vista en views.py
8. Crear templates: base.html → contacto.html
9. Crear core/urls.py y configurar config/urls.py
10. python manage.py runserver
```

---

## Posibles errores y solución

| Error | Causa | Solución |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'django'` | Entorno virtual no activado o Django no instalado. | Activar venv o `pip install django`. |
| `TemplateDoesNotExist` | Ruta incorrecta del template. | Verificar que esté en `core/templates/core/`. |
| `CSRF verification failed` | Falta `{% csrf_token %}` en el formulario. | Agregarlo dentro del `<form>`. |
| `OperationalError: no such table` | Migraciones no aplicadas. | Ejecutar `python manage.py migrate`. |
| `Reverse for '...' not found` | URL name no existe en urls.py. | Verificar `name="..."` en cada `path()`. |
