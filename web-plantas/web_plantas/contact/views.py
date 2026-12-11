import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import ContactForm

logger = logging.getLogger(__name__)


# Vista de la página Contacto, conectada en web_plantas/urls.py con path('contact/', ...) name="contact".
# - GET: muestra el formulario vacío.
# - POST: valida los datos; si son correctos envía un correo al Sandbox de Mailtrap (SMTP configurado
#   en settings.py) con lo que escribió el usuario, y redirige a la misma página con un mensaje.
#   Si hay errores, vuelve a mostrar el formulario con los datos y los errores de cada campo.
def contact(request):
    if request.method == "POST":
        contact_form = ContactForm(data=request.POST)
        if contact_form.is_valid():
            name = contact_form.cleaned_data['name']
            email = contact_form.cleaned_data['email']
            content = contact_form.cleaned_data['content']

            correo = EmailMessage(
                subject=f"Plantas Edén: nuevo mensaje de {name}",
                body=f"Nombre: {name}\nCorreo: {email}\n\nMensaje:\n{content}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=settings.CONTACT_EMAIL_TO,
                reply_to=[email],  # "Responder" en el correo le contesta directo al usuario
            )
            try:
                correo.send(fail_silently=False)
            except Exception as e:
                # Credenciales faltantes o incorrectas, puerto SMTP bloqueado, sin internet, etc.
                logger.error("No se pudo enviar el correo de contacto: %s", e)
                messages.error(request, "No pudimos enviar tu mensaje en este momento. "
                                        "Inténtalo de nuevo más tarde.")
                # Se vuelve a mostrar el formulario con lo que escribió, para que no lo pierda
                return render(request, "contact/contact.html", {'form': contact_form})

            logger.info("Correo de contacto enviado (remitente: %s)", email)
            messages.success(request, f"¡Gracias, {name}! Recibimos tu mensaje y te responderemos pronto.")
            # Patrón POST/redirect/GET: al recargar la página no se reenvía el formulario
            return redirect(reverse('contact') + '#contactanos')
    else:
        contact_form = ContactForm()

    return render(request, "contact/contact.html", {'form': contact_form})
