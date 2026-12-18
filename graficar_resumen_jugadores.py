"""Genera, para cada jugador, una imagen resumen de su temporada:
foto, puntos totales, posicion final, puntos extra acumulados,
sus 3 equipos favoritos (a los que mas le atino) y sus 3 cartas
favoritas (las que mas puntos extra le dieron), ademas de una
grafica de como fue subiendo y bajando de posicion jornada a jornada.
"""
import base64
import io
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
from PIL import Image

from django.db.utils import OperationalError, ProgrammingError

from llenar_quiniela.models import Prediccion
from tabla_general.models import Cartas, Equipos, Fotos_jugadores, Jornadas, Puntos_extra
from jornadas.views import estado_prediccion, nombre_a_campo, normalizar_equipo

TOTAL_JORNADAS = 17
JUEGOS_LIGA = 9  # los primeros 9 partidos de cada jornada son de los 18 equipos fijos
CARTAS_CON_EXTRA = ['M', 'J', 'E', 'T', 'MA', 'PI']
CARPETA_SALIDA = os.path.join(os.path.dirname(__file__), 'graficas', 'resumen_jugadores')

# Paleta tomada del estilo de Jornadas / Tabla General (verde-teal + dorado).
COLOR_FONDO = '#eef7f4'
COLOR_TARJETA = '#ffffff'
COLOR_BORDE = '#16b99a'
COLOR_PRIMARIO = '#087b68'
COLOR_TEXTO = '#063d32'
COLOR_ACENTO = '#f0b429'
COLOR_ACIERTO = '#2e9b60'
COLOR_FALLO = '#d75252'
COLOR_GRID = '#cbe6df'

# Si la tabla de fotos no existe (migracion pendiente, BD distinta, etc.) se desactiva
# una sola vez y se continua generando las graficas sin foto en lugar de tronar.
TABLA_FOTOS_DISPONIBLE = True

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['text.color'] = COLOR_TEXTO
plt.rcParams['axes.edgecolor'] = COLOR_BORDE
plt.rcParams['axes.labelcolor'] = COLOR_TEXTO
plt.rcParams['xtick.color'] = COLOR_TEXTO
plt.rcParams['ytick.color'] = COLOR_TEXTO


def agregar_tarjeta(eje, pad=0.045):
    """Dibuja una tarjeta blanca redondeada detras de un eje, al estilo del sitio (sin borde)."""
    eje.set_facecolor('none')
    caja = FancyBboxPatch(
        (-pad, -pad), 1 + 2 * pad, 1 + 2 * pad,
        transform=eje.transAxes,
        boxstyle='round,pad=0,rounding_size=0.045',
        linewidth=0,
        edgecolor='none',
        facecolor=COLOR_TARJETA,
        zorder=-1,
        clip_on=False,
    )
    eje.add_patch(caja)


def agregar_chip_estadistica(eje, y, etiqueta, valor, color_fondo, color_texto):
    """Dibuja un chip de color con una etiqueta y un valor grande, como los de col-total/col-extras."""
    caja = FancyBboxPatch(
        (0.04, y - 0.14), 0.92, 0.28,
        boxstyle='round,pad=0.02,rounding_size=0.07',
        transform=eje.transAxes,
        facecolor=color_fondo,
        edgecolor='none',
        zorder=1,
    )
    eje.add_patch(caja)
    eje.text(0.5, y + 0.055, etiqueta, transform=eje.transAxes, ha='center', va='center',
              fontsize=11.5, color=color_texto, fontweight='bold')
    eje.text(0.5, y - 0.06, str(valor), transform=eje.transAxes, ha='center', va='center',
              fontsize=22, color=color_texto, fontweight='bold')


def clave_equipo(nombre):
    """Normaliza el nombre de un equipo para usarlo como llave (sin acentos ni espacios)."""
    return normalizar_equipo(nombre).replace(' ', '_').replace('-', '_')


def calcular_tabla_por_jornada():
    """Calcula, para cada jugador, el acumulado de puntos/extras y su posicion en cada jornada."""
    extras_por_nombre = {registro.nombre: registro for registro in Puntos_extra.objects.all()}
    acumulados = {}

    for jornada in Jornadas.objects.all().order_by('pk'):
        extra = extras_por_nombre.get(jornada.nombre)
        totales, extras_totales = [], []
        acumulado_total = acumulado_extra = 0
        for numero in range(1, TOTAL_JORNADAS + 1):
            # jN ya incluye los puntos extra de esa jornada; no se vuelven a sumar.
            base = getattr(jornada, f'j{numero}') or 0
            extra_j = (getattr(extra, f'j{numero}') or 0) if extra else 0
            acumulado_total += base
            acumulado_extra += extra_j
            totales.append(acumulado_total)
            extras_totales.append(acumulado_extra)
        acumulados[jornada.nombre] = {'totales': totales, 'extras': extras_totales}

    posiciones_por_jugador = {nombre: [] for nombre in acumulados}
    for indice_jornada in range(TOTAL_JORNADAS):
        clasificacion = sorted(
            acumulados,
            key=lambda nombre: (
                -acumulados[nombre]['totales'][indice_jornada],
                acumulados[nombre]['extras'][indice_jornada],
            ),
        )
        posicion, clave_anterior = 0, None
        for indice, nombre in enumerate(clasificacion):
            clave = (acumulados[nombre]['totales'][indice_jornada], acumulados[nombre]['extras'][indice_jornada])
            if clave != clave_anterior:
                posicion = indice + 1
                clave_anterior = clave
            posiciones_por_jugador[nombre].append(posicion)

    return acumulados, posiciones_por_jugador


def calcular_extras_por_carta():
    """Suma, para cada jugador, los puntos extra obtenidos con cada carta a lo largo de la temporada."""
    cartas_registros = {registro.nombre: registro for registro in Cartas.objects.exclude(nombre='Resultados')}
    extras_registros = {registro.nombre: registro for registro in Puntos_extra.objects.all()}
    extras = {nombre: {carta: 0 for carta in CARTAS_CON_EXTRA} for nombre in cartas_registros}

    for nombre, carta_registro in cartas_registros.items():
        extra_registro = extras_registros.get(nombre)
        if not extra_registro:
            continue
        for numero in range(1, TOTAL_JORNADAS + 1):
            carta = getattr(carta_registro, f'j{numero}')
            if carta not in CARTAS_CON_EXTRA:
                continue
            extras[nombre][carta] += getattr(extra_registro, f'j{numero}')

    return extras


def calcular_aciertos_por_equipo():
    """Cuenta, para cada jugador, cuantas veces atino el resultado de cada uno de los 18 equipos fijos."""
    resultados_registro = Prediccion.objects.get(nombre='Resultados')
    predicciones_registros = {p.nombre: p for p in Prediccion.objects.exclude(nombre='Resultados')}
    equipos_registro = Equipos.objects.first()

    aciertos = {nombre: {} for nombre in predicciones_registros}
    nombres_equipos = {}

    for numero in range(1, TOTAL_JORNADAS + 1):
        partidos = [partido.strip() for partido in getattr(equipos_registro, f'j{numero}').split(',')]
        resultados = [resultado.strip() for resultado in getattr(resultados_registro, f'pJ{numero}').split(',')]

        for indice in range(min(JUEGOS_LIGA, len(partidos))):
            if ' vs ' not in partidos[indice]:
                continue
            local, visita = (equipo.strip() for equipo in partidos[indice].split(' vs '))
            resultado = resultados[indice] if indice < len(resultados) else 'NA'
            for equipo in (local, visita):
                nombres_equipos.setdefault(clave_equipo(equipo), equipo)

            for nombre, prediccion_registro in predicciones_registros.items():
                prediccion = getattr(prediccion_registro, f'pJ{numero}').split(',')[indice].strip()
                if estado_prediccion(prediccion, resultado) != 'acertado':
                    continue
                for equipo in (local, visita):
                    clave = clave_equipo(equipo)
                    aciertos[nombre][clave] = aciertos[nombre].get(clave, 0) + 1

    return aciertos, nombres_equipos


def obtener_imagen_jugador(nombre):
    global TABLA_FOTOS_DISPONIBLE
    if not TABLA_FOTOS_DISPONIBLE:
        return None

    try:
        fotos = Fotos_jugadores.objects.first()
    except (OperationalError, ProgrammingError):
        TABLA_FOTOS_DISPONIBLE = False
        print('Aviso: no existe la tabla de fotos de jugadores; se omitiran las fotos.')
        return None

    datos_b64 = getattr(fotos, nombre_a_campo(nombre), '') if fotos else ''
    if not datos_b64:
        return None
    try:
        return Image.open(io.BytesIO(base64.b64decode(datos_b64))).convert('RGB')
    except (ValueError, OSError):
        return None


def graficar_jugador(nombre, acumulados, posiciones_por_jugador, extras_por_carta, aciertos, nombres_equipos):
    puntos_finales = acumulados[nombre]['totales'][-1]
    extra_finales = acumulados[nombre]['extras'][-1]
    posicion_final = posiciones_por_jugador[nombre][-1]

    top_equipos = sorted(aciertos.get(nombre, {}).items(), key=lambda item: item[1], reverse=True)[:3]
    cartas_jugador = sorted(
        extras_por_carta.get(nombre, {}).items(),
        key=lambda item: item[1],
        reverse=True,
    )

    figura = plt.figure(figsize=(11, 13), facecolor=COLOR_FONDO)
    cuadricula = figura.add_gridspec(3, 2, height_ratios=[1.1, 1.0, 1.0], hspace=0.55, wspace=0.35)

    eje_foto = figura.add_subplot(cuadricula[0, 0])
    agregar_tarjeta(eje_foto)
    imagen = obtener_imagen_jugador(nombre)
    if imagen is not None:
        eje_foto.imshow(imagen, extent=(-1, 1, -1, 1))
        for im in eje_foto.get_images():
            im.set_clip_path(Circle((0, 0), 1, transform=eje_foto.transData))
    eje_foto.add_patch(Circle((0, 0), 1, transform=eje_foto.transData, fill=False,
                               edgecolor=COLOR_PRIMARIO, linewidth=3))
    eje_foto.set_xlim(-1, 1)
    eje_foto.set_ylim(-1, 1)
    eje_foto.set_aspect('equal')
    eje_foto.axis('off')
    eje_foto.set_title(nombre, fontsize=17, fontweight='bold', color=COLOR_TEXTO, pad=12)

    eje_stats = figura.add_subplot(cuadricula[0, 1])
    agregar_tarjeta(eje_stats)
    eje_stats.axis('off')
    agregar_chip_estadistica(eje_stats, 0.80, 'POSICION FINAL', posicion_final, COLOR_ACENTO, COLOR_TEXTO)
    agregar_chip_estadistica(eje_stats, 0.47, 'PUNTOS TOTALES', puntos_finales, COLOR_PRIMARIO, 'white')
    agregar_chip_estadistica(eje_stats, 0.14, 'PUNTOS EXTRA', extra_finales, COLOR_ACIERTO, 'white')

    eje_equipos = figura.add_subplot(cuadricula[1, 0])
    agregar_tarjeta(eje_equipos)
    nombres_top_equipos = [nombres_equipos.get(clave, clave) for clave, _ in top_equipos] or ['Sin datos']
    valores_equipos = [valor for _, valor in top_equipos] or [0]
    eje_equipos.barh(nombres_top_equipos, valores_equipos, color=COLOR_PRIMARIO, zorder=2)
    eje_equipos.invert_yaxis()
    eje_equipos.set_title('Equipos favoritos (mas aciertos)', fontsize=12, fontweight='bold', color=COLOR_TEXTO)
    eje_equipos.set_xlabel('Aciertos')
    for lado in ('top', 'right', 'left'):
        eje_equipos.spines[lado].set_visible(False)
    eje_equipos.spines['bottom'].set_color(COLOR_BORDE)
    eje_equipos.grid(axis='x', linestyle='--', alpha=0.5, color=COLOR_GRID, zorder=0)

    eje_cartas = figura.add_subplot(cuadricula[1, 1])
    agregar_tarjeta(eje_cartas)
    nombres_cartas = [carta for carta, _ in cartas_jugador]
    valores_cartas = [valor for _, valor in cartas_jugador]
    colores_cartas = [COLOR_ACIERTO if valor >= 0 else COLOR_FALLO for valor in valores_cartas]
    eje_cartas.barh(nombres_cartas, valores_cartas, color=colores_cartas, zorder=2)
    eje_cartas.invert_yaxis()
    eje_cartas.axvline(0, color=COLOR_TEXTO, linewidth=0.8)
    eje_cartas.set_title('Puntos extra por carta', fontsize=12, fontweight='bold', color=COLOR_TEXTO)
    eje_cartas.set_xlabel('Puntos extra')
    for lado in ('top', 'right', 'left'):
        eje_cartas.spines[lado].set_visible(False)
    eje_cartas.spines['bottom'].set_color(COLOR_BORDE)
    eje_cartas.grid(axis='x', linestyle='--', alpha=0.5, color=COLOR_GRID, zorder=0)

    eje_linea = figura.add_subplot(cuadricula[2, :])
    agregar_tarjeta(eje_linea)
    jornadas_x = list(range(1, TOTAL_JORNADAS + 1))
    eje_linea.plot(
        jornadas_x, posiciones_por_jugador[nombre],
        marker='o', color=COLOR_PRIMARIO, markerfacecolor=COLOR_ACENTO,
        markeredgecolor=COLOR_PRIMARIO, markersize=7, linewidth=2.4, zorder=2,
    )
    eje_linea.invert_yaxis()
    eje_linea.set_xticks(jornadas_x)
    eje_linea.set_yticks(range(1, 21))
    eje_linea.set_title('Posicion en la tabla general por jornada', fontsize=12, fontweight='bold', color=COLOR_TEXTO)
    eje_linea.set_xlabel('Jornada')
    eje_linea.set_ylabel('Posicion')
    for lado in ('top', 'right', 'left'):
        eje_linea.spines[lado].set_visible(False)
    eje_linea.spines['bottom'].set_color(COLOR_BORDE)
    eje_linea.grid(True, linestyle='--', alpha=0.5, color=COLOR_GRID, zorder=0)

    figura.suptitle(f'Resumen de temporada - {nombre}', fontsize=19, fontweight='bold', color=COLOR_TEXTO)
    figura.tight_layout(rect=(0.02, 0.02, 0.98, 0.95))

    os.makedirs(CARPETA_SALIDA, exist_ok=True)
    ruta = os.path.join(CARPETA_SALIDA, f'resumen_{nombre_a_campo(nombre)}.png')
    figura.savefig(ruta, dpi=150, facecolor=COLOR_FONDO)
    plt.close(figura)
    return ruta


def main():
    acumulados, posiciones_por_jugador = calcular_tabla_por_jornada()
    extras_por_carta = calcular_extras_por_carta()
    aciertos, nombres_equipos = calcular_aciertos_por_equipo()

    for nombre in acumulados:
        ruta = graficar_jugador(nombre, acumulados, posiciones_por_jugador, extras_por_carta, aciertos, nombres_equipos)
        print(f'Generado: {ruta}')

    print(f'Total de resumenes generados: {len(acumulados)}')
    print(f'Carpeta de salida: {CARPETA_SALIDA}')


if __name__ == '__main__':
    main()
