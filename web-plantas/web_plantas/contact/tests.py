# Pruebas automáticas: se ejecutan con "python manage.py test".
# Django crea una base de datos temporal vacía para las pruebas (no toca db.sqlite3).
from unittest.mock import patch

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

VALIDO = {'name': 'María José', 'email': 'MJ@Correo.cl', 'content': 'Hola, ¿tienen monsteras grandes?'}


# locmem guarda los correos en mail.outbox en vez de enviarlos por SMTP
@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class ContactViewTests(TestCase):
    def test_pagina_responde_200_con_su_template(self):
        # Contacto: la página carga y hereda de la plantilla base
        response = self.client.get(reverse("contact"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "contact/contact.html")
        self.assertTemplateUsed(response, "core/base.html")
        self.assertContains(response, "Estamos aquí para ayudarte")

    def test_get_muestra_formulario(self):
        self.assertContains(self.client.get('/contact/'), 'Contáctanos')

    def test_post_valido_envia_correo_con_los_datos_del_formulario(self):
        r = self.client.post('/contact/', VALIDO, follow=True)
        self.assertEqual(len(mail.outbox), 1)
        correo = mail.outbox[0]
        self.assertIn('María José', correo.subject)
        self.assertIn('¿tienen monsteras grandes?', correo.body)
        self.assertEqual(correo.reply_to, ['mj@correo.cl'])
        self.assertContains(r, 'Recibimos tu mensaje')

    def test_post_invalido_no_envia_y_muestra_errores(self):
        r = self.client.post('/contact/', {'name': 'Juan 4', 'email': 'no-es-correo', 'content': '..........'})
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(r, 'solo puede contener letras')
        self.assertContains(r, 'Ingresa un correo válido')
        self.assertContains(r, 'al menos algunas palabras')

    def test_post_vacio_muestra_campos_obligatorios(self):
        r = self.client.post('/contact/', {})
        self.assertContains(r, 'Ingresa tu nombre.')
        self.assertEqual(len(mail.outbox), 0)

    @patch('contact.views.EmailMessage.send', side_effect=OSError('SMTP bloqueado'))
    def test_error_smtp_muestra_mensaje_y_conserva_datos(self, _):
        r = self.client.post('/contact/', VALIDO)
        self.assertContains(r, 'No pudimos enviar tu mensaje')
        self.assertContains(r, 'María José')
