import os
import django
import random

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')
django.setup()

from tabla_general.models import Cartas

jor = "1"  # Jornada 1

jugadores = [
    "Bryan", "Alfonso", "Brian", "Saem", "Fernando", "Miguel", "Felix", "Omar", "Angel", "Josue", "Diego",
    "Manuel", "Juan Luis", "Erick", "Hector", "Leo", "Jorge", "Victor", "Rafa", "Horacio", 
]

for jugador in jugadores:
    cartas = ["PI", "PI", "OT", "OT", "MA", "MA", "MA", "M", "M", 
              "J", "J", "T", "T", "E", "E", "FM", "FM"]
    random.shuffle(cartas)
    
    # Obtener o crear el registro del jugador
    carta_obj, created = Cartas.objects.get_or_create(nombre=jugador)
    
    # Asignar cada carta a su columna correspondiente (j1, j2, ..., j17)
    for i, carta in enumerate(cartas, start=1):
        setattr(carta_obj, f'j{i}', carta)
    
    carta_obj.save()
    
    print(f"Cartas de {jugador}: {cartas}")
