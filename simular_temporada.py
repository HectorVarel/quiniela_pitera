import argparse
import io
import json
import os
import re
import sqlite3
import unicodedata
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import connection, models, transaction
from django.test import Client
from django.test.utils import setup_test_environment
from django.urls import reverse
from llenar_quiniela.models import (
    Equipos_gol, Equipos_tiempo, Estadisticas, Momios, Participante, Prediccion,
)
from tabla_general.models import (
    Cartas, Cartas_aux, Colores, Equipos, Horarios_Equipos, Jornadas,
    Num_quiniela, PI, Puntos_cartas, Puntos_extra, jugadores_gol, tiempo,
)
from jornadas.views import partido_ya_inicio


CARTAS_PRUEBA = ('M', 'J', 'E', 'T', 'PI', 'OT', 'MA', 'FM')
MARCADORES = ('2-1', '0-1', '1-1', '3-0', '0-0', '1-2', '2-2')
RANGOS = ((15, 20), (15, 30), (30, 60), (45, 90))
EQUIPO_ANTERIOR = re.compile(r'\bmazatl[a\u00e1]n\b', re.IGNORECASE)
TOTAL_JORNADAS = 17


def comprobar(condicion, mensaje):
    if not condicion:
        raise RuntimeError(mensaje)


def normalizar(nombre):
    return ''.join(
        caracter for caracter in unicodedata.normalize('NFD', nombre)
        if unicodedata.category(caracter) != 'Mn'
    ).lower().replace(' ', '_')


def solicitar(cliente, metodo, ruta, datos=None, estado=200, **opciones):
    with redirect_stdout(io.StringIO()):
        respuesta = getattr(cliente, metodo)(reverse(ruta), data=datos, **opciones)
    comprobar(respuesta.status_code == estado, f'{ruta}: HTTP {respuesta.status_code}, esperado {estado}')
    return respuesta


def registro_unico(modelo):
    comprobar(modelo.objects.count() <= 1, f'{modelo.__name__} tiene varias filas; revisar antes de simular.')
    return modelo.objects.first() or modelo.objects.create()


def reemplazar_equipo(valor):
    if isinstance(valor, str):
        return EQUIPO_ANTERIOR.sub(
            lambda coincidencia: 'atlante' if coincidencia[0].islower() else 'Atlante', valor,
        )
    if isinstance(valor, list):
        return [reemplazar_equipo(elemento) for elemento in valor]
    if isinstance(valor, dict):
        return {reemplazar_equipo(clave): reemplazar_equipo(elemento) for clave, elemento in valor.items()}
    return valor


def sustituir_equipos():
    cambios = 0
    for modelo in apps.get_models():
        if modelo._meta.app_label not in {'llenar_quiniela', 'tabla_general', 'principal', 'jornadas'}:
            continue
        campos = [campo.name for campo in modelo._meta.fields if isinstance(campo, (models.CharField, models.TextField))]
        if not campos:
            continue
        filtro = models.Q()
        for campo in campos:
            filtro |= models.Q(**{f'{campo}__icontains': 'mazatl'})
        for registro in modelo.objects.filter(filtro):
            nuevos = {}
            for campo in campos:
                valor = getattr(registro, campo)
                if not isinstance(valor, str) or 'mazatl' not in valor.lower():
                    continue
                try:
                    datos = json.loads(valor)
                except (TypeError, ValueError):
                    nuevo = reemplazar_equipo(valor)
                else:
                    datos_nuevos = reemplazar_equipo(datos)
                    nuevo = json.dumps(datos_nuevos, ensure_ascii=False, separators=(',', ':')) if datos_nuevos != datos else valor
                if nuevo != valor:
                    nuevos[campo] = nuevo
            if nuevos:
                modelo.objects.filter(pk=registro.pk).update(**nuevos)
                cambios += len(nuevos)
    return cambios


def registrar_participantes():
    clientes = {}
    cuentas = []
    usuario_modelo = get_user_model()
    for participante in Participante.objects.all():
        alias = f'prueba_{normalizar(participante.nombre)}'
        correo = f'{alias}@example.test'
        existente = usuario_modelo.objects.filter(email=correo).first()
        comprobar(
            not existente or (existente.username == alias and not existente.is_staff and not existente.is_superuser),
            f'El correo de prueba {correo} pertenece a otro usuario.',
        )
        participante.registrado = 0
        participante.correo = None
        participante.save(update_fields=['registrado', 'correo'])
        cliente = Client()
        solicitar(cliente, 'post', 'llenar_quiniela:index', {
            'accion': 'login' if existente else 'register', 'correo': correo,
        }, estado=302)
        solicitar(cliente, 'post', 'llenar_quiniela:select_participante', {'participante_id': participante.pk})
        participante.refresh_from_db()
        comprobar(participante.registrado == 1 and participante.correo == correo, 'Registro no persistido.')
        clientes[participante.nombre] = cliente
        cuentas.append({'nombre': participante.nombre, 'correo': correo})
        for modelo in (Prediccion, Cartas, Cartas_aux, Jornadas, Puntos_extra, Puntos_cartas, Colores):
            modelo.objects.get_or_create(nombre=participante.nombre)
        for modelo in (Equipos_gol, Equipos_tiempo):
            registro, _ = modelo.objects.get_or_create(nombre=participante.nombre)
            campos = {campo.name: '1' for campo in modelo._meta.fields if campo.name not in {'id', 'nombre'}}
            modelo.objects.filter(pk=registro.pk).update(**campos)
    return clientes, cuentas


def letra_resultado(marcador):
    local, visita = map(int, marcador.split('-'))
    return 'L' if local > visita else 'V' if local < visita else 'E'


def generar_pronostico(indice, numero, carta, marcadores, equipo):
    predicciones = []
    for partido, marcador in enumerate(marcadores):
        selector = (indice * 7 + partido * 3 + numero) % 10
        if selector == 0:
            valor = 'X'
        elif carta == 'MA':
            valor = marcador if selector < 6 else MARCADORES[(partido + indice) % len(MARCADORES)]
        else:
            valor = letra_resultado(marcador) if selector < 6 else 'LEV'[(indice + partido) % 3]
        predicciones.append(valor)
    datos = {'carta': carta}
    if carta in {'M', 'J', 'E', 'T'}:
        datos['equipo'] = equipo
    if carta == 'J':
        datos['jugadores'] = {
            'jugador_1': f'Goleador {equipo} 1',
            'jugador_2': f'Goleador {equipo} 2',
        }
    elif carta == 'E':
        texto_mas = 'M\u00e1s de'
        datos['momios'] = {
            categoria: f'{texto_mas if (indice + categoria_indice) % 2 else "Menos de"} {limite}'
            for categoria_indice, (categoria, limite) in enumerate((('goles', '2.5'), ('tarjetas', '4.5'), ('tiros_esquina', '8.5')))
        }
    elif carta == 'T':
        inicio, fin = RANGOS[(indice + numero) % len(RANGOS)]
        datos['tiempo'] = {'inicio': inicio, 'fin': fin}
    elif carta == 'PI':
        datos['pi'] = {'partido': 10 + indice % 2, 'puntos': 1 + indice % 3}
    elif carta == 'OT':
        datos['ot'] = [str(1 + indice % 9), str(2 + indice % 9)]
        for partido in datos['ot']:
            predicciones[int(partido) - 1] = 'LEV'
    elif carta == 'FM':
        for partido in (indice % 11, (indice + 4) % 11):
            predicciones[partido] = 'C'
    return {'predicciones': predicciones, 'datos_extra': datos}


def fijar_resultados(numero, encuentros, marcadores, iniciados):
    campo = f'j{numero}'
    resultados, _ = Prediccion.objects.get_or_create(nombre='Resultados')
    valores = [marcador if indice < iniciados else 'NA' for indice, marcador in enumerate(marcadores)]
    Prediccion.objects.filter(pk=resultados.pk).update(**{f'pJ{numero}': ', '.join(valores)})
    estadisticas = []
    goleadores = []
    rangos_gol = []
    for indice, encuentro in enumerate(encuentros[:min(iniciados, 9)]):
        for equipo, goles in zip(encuentro.split(' vs '), map(int, marcadores[indice].split('-'))):
            signos = ['+' if (indice + numero + categoria) % 2 else '-' for categoria in range(3)]
            estadisticas.append(f'{" ".join(signos)} {equipo}')
            goleadores.extend(f'Goleador {equipo} {orden}' for orden in range(1, min(goles, 2) + 1))
            minutos = (17, 37, 62)[:goles]
            rangos_gol.extend(f'{inicio}-{fin}:{equipo}' for inicio, fin in RANGOS if any(inicio <= minuto <= fin for minuto in minutos))
    for modelo, valor in (
        (Estadisticas, ', '.join(estadisticas) or 'NA'),
        (jugadores_gol, ', '.join(goleadores) or 'NA'),
        (tiempo, ', '.join(rangos_gol) or 'NA'),
        (Momios, '2.5 4.5 8.5'),
        (PI, ', '.join(encuentros[9:iniciados]) or 'NA'),
    ):
        registro = registro_unico(modelo)
        modelo.objects.filter(pk=registro.pk).update(**{campo: valor})


def simular():
    cambios = sustituir_equipos()
    clientes, cuentas = registrar_participantes()
    encuentros_registro = registro_unico(Equipos)
    horarios = registro_unico(Horarios_Equipos)
    configuracion = registro_unico(Num_quiniela)
    ahora = datetime.now().replace(second=0, microsecond=0)
    resumen = {'cuentas': cuentas, 'campos_atlante_actualizados': cambios, 'jornadas': []}
    for numero in range(1, TOTAL_JORNADAS + 1):
        campo = f'j{numero}'
        encuentros = getattr(encuentros_registro, campo).split(', ')
        comprobar(len(encuentros) == 11 and all(len(partido.split(' vs ')) == 2 for partido in encuentros), f'Partidos invalidos en J{numero}')
        Num_quiniela.objects.filter(pk=configuracion.pk).update(num_jor=str(numero))
        futuros = ', '.join([(ahora + timedelta(days=7)).strftime('%d/%m - %H:%M')] * 11)
        Horarios_Equipos.objects.filter(pk=horarios.pk).update(**{campo: futuros})
        marcadores = [MARCADORES[(indice + numero) % len(MARCADORES)] for indice in range(11)]
        fijar_resultados(numero, encuentros, marcadores, 0)
        esperadas = {}
        omitidos = []
        parciales = []
        for indice, (nombre, cliente) in enumerate(clientes.items()):
            carta = CARTAS_PRUEBA[(indice + (numero - 1) * 3) % len(CARTAS_PRUEBA)]
            Cartas.objects.filter(nombre=nombre).update(**{campo: carta})
            Cartas_aux.objects.filter(nombre=nombre).update(**{campo: '{}'})
            blancos = ['X'] * 11
            Prediccion.objects.filter(nombre=nombre).update(**{f'pJ{numero}': ', '.join(blancos)})
            for modelo in (Jornadas, Puntos_extra, Puntos_cartas):
                modelo.objects.filter(nombre=nombre).update(**{campo: 0})
            if (indice + 2 * numero) % 11 == 0:
                omitidos.append(nombre)
                esperadas[nombre] = blancos
                continue
            formulario = solicitar(cliente, 'get', 'llenar_quiniela:quiniela_principal')
            comprobar(len(formulario.context['partidos']) == 11, f'No se muestran los partidos de {nombre} J{numero}')
            disponibles = formulario.context.get('equipos_disponibles', [])
            equipo = None
            if carta in {'M', 'J', 'E', 'T'}:
                comprobar(bool(disponibles), f'{nombre} no tiene equipos disponibles.')
                equipo = disponibles[(indice + numero) % len(disponibles)]
            datos = generar_pronostico(indice, numero, carta, marcadores, equipo)
            respuesta = solicitar(cliente, 'post', 'llenar_quiniela:guardar_prediccion',
                json.dumps(datos), content_type='application/json')
            comprobar(respuesta.json().get('ok'), f'No se guardo {nombre} J{numero}')
            esperadas[nombre] = datos['predicciones']
            if 'X' in datos['predicciones']:
                parciales.append(nombre)
        fechas = []
        iniciados = 11 if numero < TOTAL_JORNADAS else 5
        for indice in range(11):
            if numero < TOTAL_JORNADAS:
                fecha = ahora - timedelta(days=(TOTAL_JORNADAS - numero) * 7) + timedelta(hours=indice)
            elif indice < iniciados:
                fecha = ahora - timedelta(days=2, hours=5 - indice)
            else:
                fecha = ahora + timedelta(days=3, hours=(indice - iniciados) * 4)
            comprobar(fecha.year == ahora.year, 'Los horarios sin anio requieren ejecutar esta simulacion lejos del cambio de anio.')
            fechas.append(fecha.strftime('%d/%m - %H:%M'))
        Horarios_Equipos.objects.filter(pk=horarios.pk).update(**{campo: ', '.join(fechas)})
        comprobar(sum(partido_ya_inicio(fecha) for fecha in fechas) == iniciados, 'Horarios inconsistentes.')
        fijar_resultados(numero, encuentros, marcadores, iniciados)
        respuesta = solicitar(Client(), 'post', 'jornadas:jornadas', {'opciones': str(numero)})
        detalle = respuesta.context['detalle_jugadores']
        comprobar(len(detalle) == 20, f'Cantidad incorrecta en detalle J{numero}')
        for nombre, predicciones in esperadas.items():
            almacenadas = getattr(Prediccion.objects.get(nombre=nombre), f'pJ{numero}').split(', ')
            comprobar(almacenadas == predicciones, f'Jornadas altero las predicciones de {nombre} J{numero}: {almacenadas}')
        for jugador in detalle:
            comprobar(len(jugador['juegos']) == iniciados, f'Numero de juegos visibles incorrecto en J{numero}')
            if jugador['nombre'] in omitidos:
                comprobar(jugador['puntos'] == 0, f'La jornada omitida de {jugador["nombre"]} J{numero} tiene puntos.')
            base = getattr(Jornadas.objects.get(nombre=jugador['nombre']), campo)
            extra = getattr(Puntos_extra.objects.get(nombre=jugador['nombre']), campo)
            comprobar(jugador['puntos'] == base + extra, 'Diferencia entre detalle y puntos persistidos.')
            carta = getattr(Cartas.objects.get(nombre=jugador['nombre']), campo)
            auxiliar = getattr(Cartas_aux.objects.get(nombre=jugador['nombre']), campo)
            if carta in {'M', 'J', 'E', 'T'} and jugador['nombre'] not in omitidos:
                equipo = json.loads(auxiliar)['equipo']
                indice_equipo = next(indice for indice, encuentro in enumerate(encuentros) if normalizar(equipo) in [normalizar(parte) for parte in encuentro.split(' vs ')])
                disponibilidad = getattr(Equipos_gol.objects.get(nombre=jugador['nombre']), normalizar(equipo))
                comprobar(disponibilidad == ('0' if indice_equipo < iniciados else '1'), f'Disponibilidad incorrecta: {jugador["nombre"]}, {equipo}')
        resumen['jornadas'].append({
            'numero': numero, 'iniciados': iniciados, 'futuros': 11 - iniciados,
            'sin_llenar': omitidos, 'con_blancos': parciales, 'horarios': fechas,
            'puntos': {jugador['nombre']: jugador['puntos'] for jugador in detalle},
            'cartas': dict(Cartas.objects.values_list('nombre', campo)),
            'extras': dict(Puntos_extra.objects.values_list('nombre', campo)),
        })
        print(f'J{numero}: {20 - len(omitidos)} quinielas guardadas, {len(omitidos)} omitidas, {iniciados} partidos iniciados.')
    iniciados_ultima = resumen['jornadas'][-1]['iniciados']
    for nombre, cliente in clientes.items():
        formulario = solicitar(cliente, 'get', 'llenar_quiniela:quiniela_principal')
        comprobar(
            json.loads(formulario.context['partidos_deshabilitados']) == list(range(1, iniciados_ultima + 1)),
            f'Bloqueos de J{TOTAL_JORNADAS} incorrectos: {nombre}',
        )
    primer_nombre, primer_cliente = next(iter(clientes.items()))
    campo_ultima = f'pJ{TOTAL_JORNADAS}'
    guardadas = getattr(Prediccion.objects.get(nombre=primer_nombre), campo_ultima).split(', ')
    editadas = guardadas.copy()
    editadas[0] = 'L' if guardadas[0] != 'L' else 'V'
    solicitar(primer_cliente, 'post', 'llenar_quiniela:guardar_prediccion', json.dumps({
        'predicciones': editadas, 'datos_extra': {},
    }), estado=403, content_type='application/json')
    comprobar(
        getattr(Prediccion.objects.get(nombre=primer_nombre), campo_ultima).split(', ') == guardadas,
        'Se permitio cambiar un partido iniciado.',
    )
    valores_extra = [valor for jornada in resumen['jornadas'] for valor in jornada['extras'].values()]
    comprobar(any(valor < 0 for valor in valores_extra) and any(valor > 0 for valor in valores_extra), 'Faltan ejemplos de extras positivos o negativos.')
    tabla = solicitar(Client(), 'get', 'tabla_general:tabla_general')
    for fila in tabla.context['jornadas']:
        esperado = sum(jornada['puntos'][fila.nombre] for jornada in resumen['jornadas'])
        comprobar(fila.suma_j == esperado, f'Total incorrecto para {fila.nombre}')
        comprobar(len(fila.puntos_jornada) == TOTAL_JORNADAS, f'No aparecen las {TOTAL_JORNADAS} columnas en Tabla General.')
    return resumen


def respaldar_base():
    if connection.vendor != 'sqlite':
        raise RuntimeError('Esta simulacion solo admite una base SQLite local.')
    origen = Path(connection.settings_dict['NAME'])
    carpeta = origen.parent / 'respaldos'
    carpeta.mkdir(exist_ok=True)
    destino = carpeta / f'antes_simulacion_{datetime.now():%Y%m%d_%H%M%S_%f}.sqlite3'
    with sqlite3.connect(str(origen)) as fuente, sqlite3.connect(str(destino)) as copia:
        fuente.backup(copia)
        if copia.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
            raise RuntimeError('No se pudo validar el respaldo.')
    return destino


def main():
    parser = argparse.ArgumentParser(description='Prepara la simulacion local de las 17 jornadas.')
    parser.add_argument('--respaldo', action='store_true', help='Crea un respaldo sin cambiar datos.')
    parser.add_argument('--aplicar', action='store_true', help='Conserva la simulacion; sin esta opcion se revierte la prueba.')
    argumentos = parser.parse_args()
    nombres = list(Participante.objects.values_list('nombre', flat=True))
    if len(nombres) != 20:
        raise RuntimeError(f'Se esperaban 20 participantes, se encontraron {len(nombres)}.')
    print(f'Participantes verificados: {len(nombres)}')
    if argumentos.respaldo:
        print(f'Respaldo validado: {respaldar_base()}')
        return
    setup_test_environment()
    respaldo = respaldar_base() if argumentos.aplicar else None
    if respaldo:
        print(f'Respaldo validado: {respaldo}')
    with transaction.atomic():
        resumen = simular()
        if not argumentos.aplicar:
            transaction.set_rollback(True)
    if argumentos.aplicar:
        resumen['respaldo'] = str(respaldo)
        destino = Path(__file__).with_name('pruebas_temporada.json')
        destino.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Simulacion guardada. Jornada activa: {TOTAL_JORNADAS}. Informe: {destino}')
    else:
        print('Simulacion validada y revertida. Usa --aplicar para conservarla.')


if __name__ == '__main__':
    main()