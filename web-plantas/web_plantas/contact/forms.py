import re

from django import forms

# Formulario de contacto.
# Es un forms.Form y no un ModelForm: no se guarda nada en la BD, por eso la app no tiene modelos.
# Al enviarlo, la vista valida los datos (form.is_valid()) y, si están correctos, manda un correo
# al Sandbox de Mailtrap con lo que escribió el usuario.

# Solo letras (con tildes y ñ), espacios, apóstrofo y guion: "María José", "O'Higgins", "Pérez-Cotapos"
NOMBRE_VALIDO = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]+$")


class ContactForm(forms.Form):
    name = forms.CharField(label="Nombre", required=True, min_length=3, max_length=100,
                           error_messages={'required': "Ingresa tu nombre.",
                                           'min_length': "El nombre debe tener al menos 3 caracteres.",
                                           'max_length': "El nombre no puede superar los 100 caracteres."},
                           widget=forms.TextInput(attrs={'placeholder': "Escribe aquí tu nombre",
                                                         'class': 'form-control'}))
    email = forms.EmailField(label="Email", required=True, min_length=3, max_length=100,
                             error_messages={'required': "Ingresa tu correo.",
                                             'invalid': "Ingresa un correo válido, por ejemplo nombre@correo.cl."},
                             widget=forms.EmailInput(attrs={'placeholder': "Escribe aquí tu correo",
                                                            'class': 'form-control'}))
    content = forms.CharField(label="Mensaje", required=True, min_length=10, max_length=500,
                              error_messages={'required': "Escribe tu mensaje.",
                                              'min_length': "El mensaje debe tener al menos 10 caracteres.",
                                              'max_length': "El mensaje no puede superar los 500 caracteres."},
                              widget=forms.Textarea(attrs={'placeholder': "Escribe aquí tu Mensaje",
                                                           'rows': 3, 'class': 'form-control'}))

    # clean_<campo>: validaciones extra que Django ejecuta después de las básicas (required, largo, formato)
    def clean_name(self):
        # CharField ya quita los espacios de los extremos (strip=True por defecto)
        name = " ".join(self.cleaned_data['name'].split())  # colapsa espacios repetidos
        if not NOMBRE_VALIDO.match(name):
            raise forms.ValidationError("El nombre solo puede contener letras y espacios.")
        return name

    def clean_email(self):
        return self.cleaned_data['email'].lower()

    def clean_content(self):
        content = self.cleaned_data['content']
        # Evita mensajes de puros símbolos o números (ej. "..........")
        if len(re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", content)) < 5:
            raise forms.ValidationError("Escribe un mensaje con al menos algunas palabras.")
        return content
