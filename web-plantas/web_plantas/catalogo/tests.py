from unittest.mock import Mock, patch

import requests
from django.test import TestCase

# Se simula la respuesta de la API (mock) para probar la vista sin tener la API corriendo.


class CatalogoViewTests(TestCase):
    def _respuesta(self, status, data=None):
        r = Mock(status_code=status)
        r.json.return_value = data or []
        return r

    @patch('catalogo.views.requests.get')
    def test_200_muestra_productos_y_envia_auth_basica(self, mock_get):
        mock_get.return_value = self._respuesta(200, [
            {'nombre': 'Monstera', 'categoria': 'interior', 'precio': 18990, 'stock': 3, 'disponible': True}])
        r = self.client.get('/catalogo/')
        self.assertContains(r, 'Monstera')
        self.assertContains(r, '18.990')
        self.assertIn('auth', mock_get.call_args.kwargs)

    @patch('catalogo.views.requests.get')
    def test_401_muestra_mensaje_de_permisos(self, mock_get):
        mock_get.return_value = self._respuesta(401)
        self.assertContains(self.client.get('/catalogo/'), 'No tienes los permisos suficientes')

    @patch('catalogo.views.requests.get')
    def test_api_caida_muestra_error_generico(self, mock_get):
        mock_get.side_effect = requests.exceptions.ConnectionError()
        self.assertContains(self.client.get('/catalogo/'), 'no está disponible')
