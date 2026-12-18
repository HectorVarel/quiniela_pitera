"""
Elimina el superusuario 'admin' y crea un nuevo superusuario para entrar al modo admin.

Uso:
    python crear_admin.py
"""
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from django.contrib.auth.models import User

USUARIO_VIEJO = 'admin'
USUARIO_NUEVO = 'HectorV'
PASSWORD_NUEVO = 'pajmapajma'


def main():
    eliminados, _ = User.objects.filter(username=USUARIO_VIEJO).delete()
    if eliminados:
        print(f"Usuario '{USUARIO_VIEJO}' eliminado.")
    else:
        print(f"Usuario '{USUARIO_VIEJO}' no existia.")

    user, creado = User.objects.get_or_create(username=USUARIO_NUEVO)
    user.is_staff = True
    user.is_superuser = True
    user.set_password(PASSWORD_NUEVO)
    user.save()

    accion = 'creado' if creado else 'actualizado'
    print(f"Superusuario '{USUARIO_NUEVO}' {accion} con la nueva contraseña.")


if __name__ == '__main__':
    main()
