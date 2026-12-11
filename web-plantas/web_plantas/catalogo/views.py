import logging

import requests
from django.conf import settings
from django.shortcuts import render

logger = logging.getLogger(__name__)


# Vista de la página Catálogo, conectada en web_plantas/urls.py con path('catalogo/', ...) name="catalogo".
# En vez de un queryset, le pide los productos a la API REST (proyecto api_plantas, puerto 8181)
# con requests.get(), enviando la autenticación básica (usuario y contraseña) que exige la API.
def catalogo(request):
    url = f"{settings.API_PLANTAS_URL}/plantas/api"
    plantas = []
    error = None

    try:
        # auth=(usuario, clave) arma la cabecera "Authorization: Basic ..." de la autenticación básica.
        # timeout evita que la página quede cargando para siempre si la API no responde.
        response = requests.get(url, auth=(settings.API_PLANTAS_USER, settings.API_PLANTAS_PASSWORD),
                                timeout=5)
        # Se registra siempre el código recibido para poder depurar (se ve en la consola del runserver)
        logger.info("GET %s -> %s", url, response.status_code)

        if response.status_code == 200:
            plantas = response.json()
            # Precio con punto de miles al estilo chileno: 18990 -> "18.990"
            for planta in plantas:
                planta['precio_clp'] = f"{planta.get('precio') or 0:,}".replace(",", ".")
        elif response.status_code in (401, 403):
            # Mensaje genérico: no se dice qué falló (usuario, clave, permisos)
            error = "No tienes los permisos suficientes para ver este listado."
        else:
            error = "No pudimos cargar el catálogo en este momento. Inténtalo más tarde."
    except requests.exceptions.RequestException as e:
        # API apagada, sin red, tiempo de espera agotado, etc.
        logger.error("Error al consultar la API %s: %s", url, e)
        error = "El catálogo no está disponible en este momento. Inténtalo más tarde."
    except ValueError:
        # La API respondió 200 pero el cuerpo no era un JSON válido
        logger.error("La API %s no devolvió un JSON válido", url)
        error = "No pudimos cargar el catálogo en este momento. Inténtalo más tarde."

    return render(request, "catalogo/catalogo.html", {'plantas': plantas, 'error': error})
