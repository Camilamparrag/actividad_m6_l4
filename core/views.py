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