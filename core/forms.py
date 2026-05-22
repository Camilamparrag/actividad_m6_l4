from django import forms
from .models import ConsultaContacto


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