"""
Prepara datos temporales para tomar capturas de pantalla del manual de usuario:
- Guarda un respaldo de los valores originales (Horarios_Equipos.j1, Cartas.Diego.j1,
  Prediccion.Diego.pJ1, Cartas_aux.Diego.j1, Participante Diego).
- Pone horarios futuros en la jornada 1 para que los partidos no aparezcan deshabilitados.

Uso:
    python demo_manual_setup.py
"""
import json
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from llenar_quiniela.models import Participante, Prediccion
from tabla_general.models import Cartas, Cartas_aux, Horarios_Equipos

NOMBRE_PRUEBA = 'Diego'
BACKUP_FILE = 'demo_manual_backup.json'

HORARIOS_FUTUROS = (
    '28/12 - 19:00, 28/12 - 21:10, 29/12 - 19:00, 29/12 - 19:00, 29/12 - 21:00, '
    '30/12 - 17:00, 30/12 - 19:05, 30/12 - 19:07, 30/12 - 21:10, NA, NA'
)


def main():
    participante = Participante.objects.get(nombre=NOMBRE_PRUEBA)
    carta = Cartas.objects.get(nombre=NOMBRE_PRUEBA)
    cartas_aux = Cartas_aux.objects.get(nombre=NOMBRE_PRUEBA)
    prediccion = Prediccion.objects.get(nombre=NOMBRE_PRUEBA)
    horarios = Horarios_Equipos.objects.first()

    backup = {
        'participante': {
            'correo': participante.correo,
            'registrado': participante.registrado,
        },
        'carta_j1': carta.j1,
        'cartas_aux_j1': cartas_aux.j1,
        'prediccion_pJ1': prediccion.pJ1,
        'horarios_j1': horarios.j1,
    }

    with open(BACKUP_FILE, 'w', encoding='utf-8') as f:
        json.dump(backup, f, ensure_ascii=False, indent=2)

    horarios.j1 = HORARIOS_FUTUROS
    horarios.save(update_fields=['j1'])

    print('Respaldo guardado en', BACKUP_FILE)
    print('Horarios de jornada 1 actualizados temporalmente a fechas futuras.')


if __name__ == '__main__':
    main()
