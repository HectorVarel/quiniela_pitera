"""
Actualiza las tablas tabla_general_equipos y tabla_general_horarios_equipos
usando los datos del archivo partidos_todas_jornadas.txt (17 jornadas).

Por cada jornada, la quiniela maneja 11 partidos:
  - 9 partidos reales tomados del archivo de texto (si faltan, se completan con "X vs X")
  - 2 partidos extra, que no vienen en el archivo, siempre se completan con "X vs X"

Para los horarios se usa el mismo criterio pero con "NA" en vez de "X vs X".

Uso:
    python actualizar_tablas_jornadas.py
    python actualizar_tablas_jornadas.py --archivo partidos_todas_jornadas.txt --dry-run
"""
import argparse
import os
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from tabla_general.models import Equipos, Horarios_Equipos

PARTIDOS_POR_JORNADA = 9
PARTIDOS_EXTRA = 2
TOTAL_JORNADAS = 17

PLACEHOLDER_EQUIPO = 'X vs X'
PLACEHOLDER_HORARIO = 'NA'

RE_JORNADA = re.compile(r'^JORNADA\s+(\d+)\s*\(')
RE_PARTIDO = re.compile(r'^(\d{2}/\d{2})\s*-\s*(\d{2}:\d{2})\s*hr\s*\|\s*(.+)$')


def parsear_archivo(ruta):
    """Devuelve un dict {jornada: [(fecha, hora, 'EquipoA vs EquipoB'), ...]}."""
    jornadas = {}
    jornada_actual = None

    with open(ruta, encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue

            match_jornada = RE_JORNADA.match(linea)
            if match_jornada:
                jornada_actual = int(match_jornada.group(1))
                jornadas[jornada_actual] = []
                continue

            match_partido = RE_PARTIDO.match(linea)
            if match_partido and jornada_actual is not None:
                fecha, hora, equipos = match_partido.groups()
                jornadas[jornada_actual].append((fecha, hora, equipos.strip()))

    return jornadas


def construir_campos(jornadas):
    """Devuelve (campos_equipos, campos_horarios) con 11 valores por jornada."""
    campos_equipos = {}
    campos_horarios = {}

    for jornada in range(1, TOTAL_JORNADAS + 1):
        partidos = jornadas.get(jornada, [])

        equipos = [equipos_texto for _, _, equipos_texto in partidos]
        horarios = [f'{fecha} - {hora}' for fecha, hora, _ in partidos]

        # Completar hasta 9 partidos reales si faltan
        while len(equipos) < PARTIDOS_POR_JORNADA:
            equipos.append(PLACEHOLDER_EQUIPO)
            horarios.append(PLACEHOLDER_HORARIO)

        # Agregar los 2 partidos extra (siempre sin datos disponibles)
        for _ in range(PARTIDOS_EXTRA):
            equipos.append(PLACEHOLDER_EQUIPO)
            horarios.append(PLACEHOLDER_HORARIO)

        campos_equipos[f'j{jornada}'] = ', '.join(equipos)
        campos_horarios[f'j{jornada}'] = ', '.join(horarios)

    return campos_equipos, campos_horarios


def main():
    parser = argparse.ArgumentParser(description='Actualiza tabla_general_equipos y tabla_general_horarios_equipos')
    parser.add_argument('--archivo', default='partidos_todas_jornadas.txt', help='Ruta al archivo de partidos')
    parser.add_argument('--dry-run', action='store_true', help='Solo muestra los cambios, no los guarda')
    args = parser.parse_args()

    jornadas = parsear_archivo(args.archivo)
    campos_equipos, campos_horarios = construir_campos(jornadas)

    for jornada in range(1, TOTAL_JORNADAS + 1):
        n_partidos = len(jornadas.get(jornada, []))
        estado = 'OK' if n_partidos == PARTIDOS_POR_JORNADA else f'INCOMPLETA ({n_partidos}/9)'
        print(f'Jornada {jornada}: {estado}')
        print(f'  equipos : {campos_equipos[f"j{jornada}"]}')
        print(f'  horarios: {campos_horarios[f"j{jornada}"]}')

    if args.dry_run:
        print('\n--dry-run activado: no se guardaron cambios.')
        return

    equipos_obj = Equipos.objects.first()
    horarios_obj = Horarios_Equipos.objects.first()

    if equipos_obj is None or horarios_obj is None:
        print('ERROR: no existe un registro en Equipos u Horarios_Equipos. Crea uno antes de ejecutar este script.')
        return

    for campo, valor in campos_equipos.items():
        setattr(equipos_obj, campo, valor)
    equipos_obj.save(update_fields=list(campos_equipos.keys()))

    for campo, valor in campos_horarios.items():
        setattr(horarios_obj, campo, valor)
    horarios_obj.save(update_fields=list(campos_horarios.keys()))

    print('\nListo. Tablas tabla_general_equipos y tabla_general_horarios_equipos actualizadas.')


if __name__ == '__main__':
    main()
