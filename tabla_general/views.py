from django.shortcuts import render
from .models import Jornadas, Num_quiniela, Puntos_extra

# Create your views here.

def tabla_general(request):
    try:
        jornada_actual = int(Num_quiniela.objects.first().num_jor)
    except (AttributeError, TypeError, ValueError):
        jornada_actual = 1
    jornada_actual = max(1, min(jornada_actual, 17))
    campos_jornada = [f'j{numero}' for numero in range(1, jornada_actual + 1)]
    extras_por_nombre = {
        punto_extra.nombre: punto_extra
        for punto_extra in Puntos_extra.objects.all()
    }
    jornadas = []

    for jornada in Jornadas.objects.all().order_by('pk'):
        punto_extra = extras_por_nombre.get(jornada.nombre)
        jornada.puntos_jornada = []
        for campo in campos_jornada:
            puntos_base = getattr(jornada, campo) or 0
            puntos_extra = getattr(punto_extra, campo) or 0 if punto_extra else 0
            jornada.puntos_jornada.append(puntos_base + puntos_extra)
        jornada.suma_j = sum(jornada.puntos_jornada)
        jornada.extras_acumulados = sum(
            (getattr(punto_extra, campo) or 0) if punto_extra else 0
            for campo in campos_jornada
        )
        jornadas.append(jornada)

    jornadas.sort(key=lambda jornada: (-jornada.suma_j, jornada.extras_acumulados))
    total_anterior = None
    extras_anteriores = None
    posicion = 0
    for indice, jornada in enumerate(jornadas):
        if (jornada.suma_j, jornada.extras_acumulados) != (total_anterior, extras_anteriores):
            posicion = indice + 1
            total_anterior = jornada.suma_j
            extras_anteriores = jornada.extras_acumulados
        jornada.posicion = posicion

    # Pasar las jornadas al template
    return render(request, 'tabla_general/tabla_general.html', {
        'jornadas': jornadas,
        'page': 'tabla_general',
        'j_range': range(1, jornada_actual + 1),
    })
