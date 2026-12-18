import os
import random

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')
django.setup()

from tabla_general.models import Cartas

# Mazo de 17 cartas (una por jornada, j1 a j17).
MAZO = ["PI", "PI", "OT", "OT", "MA", "MA", "MA", "M", "M",
        "J", "J", "T", "T", "E", "E", "FM", "FM"]

# Se toman los jugadores directamente de la tabla Cartas, para que el
# sorteo siempre coincida con quien esté realmente registrado en la BD.
for carta in Cartas.objects.all():
    mazo_jugador = MAZO.copy()
    random.shuffle(mazo_jugador)
    for jornada, valor in enumerate(mazo_jugador, start=1):
        setattr(carta, f'j{jornada}', valor)
    carta.save()
    print(f"Cartas de {carta.nombre}: {mazo_jugador}")
