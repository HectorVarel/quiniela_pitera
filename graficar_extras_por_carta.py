"""Genera graficas resumen de los puntos extra acumulados por cada jugador, agrupados por carta.
No incluye la carta OT porque nunca otorga puntos extra.
"""
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

import matplotlib.pyplot as plt

from tabla_general.models import Cartas, Puntos_extra

TOTAL_JORNADAS = 17
CARTAS_CON_EXTRA = ['M', 'J', 'E', 'T', 'MA', 'PI']
NOMBRES_CARTAS = {
    'M': 'Multiplicador (M)',
    'J': 'Jugador Gol (J)',
    'E': 'Estadistica (E)',
    'T': 'Tiempo (T)',
    'MA': 'Marcador (MA)',
    'PI': 'Partido Internacional (PI)',
}
CARPETA_SALIDA = os.path.join(os.path.dirname(__file__), 'graficas', 'extras_por_carta')


def calcular_extras_por_carta():
    """Suma, para cada jugador, los puntos extra obtenidos en las jornadas donde tuvo cada carta."""
    cartas_registros = {registro.nombre: registro for registro in Cartas.objects.exclude(nombre='Resultados')}
    extras_registros = {registro.nombre: registro for registro in Puntos_extra.objects.exclude(nombre='Resultados')}
    nombres = sorted(set(cartas_registros) & set(extras_registros))
    if len(nombres) != 20:
        raise RuntimeError(f'Se esperaban 20 jugadores, se encontraron {len(nombres)}.')

    extras = {carta: {nombre: 0 for nombre in nombres} for carta in CARTAS_CON_EXTRA}
    for nombre in nombres:
        carta_registro = cartas_registros[nombre]
        extra_registro = extras_registros[nombre]
        for jornada in range(1, TOTAL_JORNADAS + 1):
            carta = getattr(carta_registro, f'j{jornada}')
            if carta not in CARTAS_CON_EXTRA:
                continue
            extras[carta][nombre] += getattr(extra_registro, f'j{jornada}')
    return extras


def graficar(extras):
    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    figura, ejes = plt.subplots(2, 3, figsize=(20, 11))
    figura.suptitle('Resumen de puntos extra acumulados por carta (17 jornadas)', fontsize=16, fontweight='bold')

    for indice, carta in enumerate(CARTAS_CON_EXTRA):
        clasificacion = sorted(extras[carta].items(), key=lambda item: item[1], reverse=True)
        nombres_orden = [nombre for nombre, _ in clasificacion]
        valores = [valor for _, valor in clasificacion]
        colores = ['#2e9b60' if valor >= 0 else '#d75252' for valor in valores]

        eje = ejes.flat[indice]
        eje.barh(nombres_orden, valores, color=colores)
        eje.invert_yaxis()
        eje.set_title(NOMBRES_CARTAS[carta], fontsize=12, fontweight='bold')
        eje.set_xlabel('Puntos extra acumulados')
        eje.axvline(0, color='#333333', linewidth=0.8)
        eje.tick_params(axis='y', labelsize=8)

        grafica_individual, eje_individual = plt.subplots(figsize=(9, 8))
        eje_individual.barh(nombres_orden, valores, color=colores)
        eje_individual.invert_yaxis()
        eje_individual.set_title(f'Puntos extra por carta {NOMBRES_CARTAS[carta]}', fontsize=13, fontweight='bold')
        eje_individual.set_xlabel('Puntos extra acumulados')
        eje_individual.axvline(0, color='#333333', linewidth=0.8)
        grafica_individual.tight_layout()
        ruta_individual = os.path.join(CARPETA_SALIDA, f'extras_{carta.lower()}.png')
        grafica_individual.savefig(ruta_individual, dpi=150)
        plt.close(grafica_individual)

    figura.tight_layout(rect=(0, 0, 1, 0.96))
    ruta_resumen = os.path.join(CARPETA_SALIDA, 'resumen_extras_por_carta.png')
    figura.savefig(ruta_resumen, dpi=150)
    plt.close(figura)
    return ruta_resumen


def imprimir_lideres(extras):
    print('Lider de puntos extra por carta:')
    for carta in CARTAS_CON_EXTRA:
        lider, puntos = max(extras[carta].items(), key=lambda item: item[1])
        print(f'  {NOMBRES_CARTAS[carta]}: {lider} ({puntos} pts)')


def main():
    extras = calcular_extras_por_carta()
    ruta_resumen = graficar(extras)
    imprimir_lideres(extras)
    print(f'Grafica resumen guardada en: {ruta_resumen}')
    print(f'Graficas individuales guardadas en: {CARPETA_SALIDA}')


if __name__ == '__main__':
    main()
