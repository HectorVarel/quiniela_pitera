"""
Middleware para separar las sesiones del admin y la aplicación de quiniela.
Utiliza nombres de cookie diferentes: sessionid_admin y sessionid_quiniela
"""
from django.conf import settings
import re


class SeparateSessionMiddleware:
    """
    Middleware ANTES de SessionMiddleware que intercambia el nombre de la cookie.
    Modifica el header HTTP_COOKIE para que SessionMiddleware encuentre la cookie correcta.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.cookie_name = None

    def __call__(self, request):
        # Determinar qué cookie de sesión corresponde según la ruta
        if request.path.startswith('/admin/'):
            self.cookie_name = 'sessionid_admin'
        elif request.path.startswith('/llenar_quiniela/'):
            self.cookie_name = 'sessionid_quiniela'
        else:
            self.cookie_name = 'sessionid'

        # ANTES de que SessionMiddleware procese: intercambiar en HTTP_COOKIE
        http_cookie = request.META.get('HTTP_COOKIE', '')
        
        if self.cookie_name != 'sessionid' and http_cookie:
            # Extraer el valor de la cookie específica
            pattern = rf'{self.cookie_name}=([^;]+)'
            match = re.search(pattern, http_cookie)
            
            if match:
                app_session_value = match.group(1)
                # Reemplazar en el header HTTP_COOKIE para que SessionMiddleware lo encuentre
                # Remover la cookie genérica 'sessionid' si existe
                http_cookie = re.sub(r'sessionid=[^;]*;?\s*', '', http_cookie)
                # Agregar sessionid con el valor de la app
                http_cookie = f'sessionid={app_session_value}; {http_cookie}'
                request.META['HTTP_COOKIE'] = http_cookie

        response = self.get_response(request)

        # DESPUÉS: establecer la cookie con el nombre correcto en la respuesta
        if hasattr(request, 'session') and request.session.session_key:
            # Eliminar la cookie genérica 'sessionid'
            response.delete_cookie('sessionid', path='/')
            
            # Establecer la cookie específica para esta app
            response.set_cookie(
                self.cookie_name,
                request.session.session_key,
                max_age=settings.SESSION_COOKIE_AGE,
                expires=None,
                path='/',
                domain=settings.SESSION_COOKIE_DOMAIN,
                secure=settings.SESSION_COOKIE_SECURE,
                httponly=settings.SESSION_COOKIE_HTTPONLY,
                samesite=settings.SESSION_COOKIE_SAMESITE,
            )

        return response
