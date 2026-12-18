"""
Revierte todos los cambios hechos por demo_manual_setup.py y por el flujo de registro
de prueba durante la captura de pantallas para el manual.

Uso:
    python demo_manual_cleanup.py
"""
import json
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from django.contrib.auth.models import User
from llenar_quiniela.models import Participante, Prediccion
from tabla_general.models import Cartas, Cartas_aux, Horarios_Equipos

NOMBRE_PRUEBA = 'Diego'
BACKUP_FILE = 'demo_manual_backup.json'


def main():
    with open(BACKUP_FILE, encoding='utf-8') as f:
        backup = json.load(f)

    participante = Participante.objects.get(nombre=NOMBRE_PRUEBA)
    participante.correo = backup['participante']['correo']
    participante.registrado = backup['participante']['registrado']
    participante.save(update_fields=['correo', 'registrado'])

    carta = Cartas.objects.get(nombre=NOMBRE_PRUEBA)
    carta.j1 = backup['carta_j1']
    carta.save(update_fields=['j1'])

    cartas_aux = Cartas_aux.objects.get(nombre=NOMBRE_PRUEBA)
    cartas_aux.j1 = backup['cartas_aux_j1']
    cartas_aux.save(update_fields=['j1'])

    prediccion = Prediccion.objects.get(nombre=NOMBRE_PRUEBA)
    prediccion.pJ1 = backup['prediccion_pJ1']
    prediccion.save(update_fields=['pJ1'])

    horarios = Horarios_Equipos.objects.first()
    horarios.j1 = backup['horarios_j1']
    horarios.save(update_fields=['j1'])

    # Eliminar el usuario de autenticación creado durante la prueba
    eliminados, _ = User.objects.filter(email__icontains='prueba.manual').delete()

    os.remove(BACKUP_FILE)

    print(f"Participante '{NOMBRE_PRUEBA}' restaurado a su estado original.")
    print(f"Usuarios de prueba eliminados: {eliminados}")
    print('Limpieza completa.')


if __name__ == '__main__':
    main()
