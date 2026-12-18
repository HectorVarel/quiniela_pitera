from django.shortcuts import render, get_object_or_404
from llenar_quiniela.models import Prediccion, Estadisticas, Momios, Equipos_gol
from tabla_general.models import Equipos, Jornadas, Cartas, Puntos_extra, Colores, Cartas_aux, jugadores_gol, Puntos_cartas, tiempo, PI, Fotos_jugadores, Horarios_Equipos
from datetime import datetime
import json
import unicodedata
import sqlite3
# Create your views here.

Jugadores = ['Felix', 'Victor', 'Manuel', 'Leo', 'Juan Luis', 'Omar', 'Hector', 'Horacio', 'Fernando', 'Bryan', 'Jorge', 'Rafa', 'Erick', 'Miguel', 'Alfonso', 'Saem', 'Brian', 'Diego', 'Josue', 'Angel', 'Jose', 'Arturo']

def sec_resultados(nj):
    jornada = f'pJ{nj}'
    
    # Obtener el valor de la jornada desde el modelo Prediccion
    resultado = Prediccion.objects.filter(nombre='Resultados').values_list(jornada, flat=True)
    resultado = str(resultado[0])
    #print(resultado)
    return resultado
def marcador_a_secuencia(secuencia):
    elementos = secuencia.split(', ')

    letras_resultado = []

    for elemento in elementos:
        if '-' in elemento:
            numero1, numero2 = map(int, elemento.split('-'))

            if numero1 > numero2:
                letras_resultado.append('L')
            elif numero1 < numero2:
                letras_resultado.append('V')
            else:
                letras_resultado.append('E')
        else:
            letras_resultado.append(elemento)

    return ', '.join(letras_resultado)


def estado_prediccion(prediccion, resultado):
    """Devuelve el estado visual de una prediccion frente al resultado real."""
    if not resultado or resultado.upper() == 'NA':
        return 'pendiente'

    prediccion = prediccion.strip().upper()
    resultado = resultado.strip().upper()

    if '-' in prediccion:
        prediccion = marcador_a_secuencia(prediccion)

    if '-' in resultado:
        resultado = marcador_a_secuencia(resultado)

    return 'acertado' if resultado in prediccion else 'fallado'


def partido_ya_inicio(horario):
    """Indica si la fecha y hora de inicio de un partido ya se alcanzaron."""
    if not horario or horario.strip() == '0':
        return False

    try:
        fecha, hora = horario.strip().split(' - ')
        inicio = datetime.strptime(f'{fecha}/{datetime.now().year} {hora}', '%d/%m/%Y %H:%M')
        return datetime.now() >= inicio
    except ValueError:
        return False
def get_card(nj, nombre):
    jornada = f'j{nj}'
    
    # Realizar la consulta utilizando los modelos de Django
    resultados = Cartas.objects.filter(nombre=nombre).values_list(jornada, flat=True)
    resultados = str(resultados[0])
    return resultados
def get_predict(nj, nombre):
    jornada = f'pJ{nj}'
    # Realizar la consulta utilizando los modelos de Django
    resultados = Prediccion.objects.filter(nombre=nombre).values_list(jornada, flat=True)
    resultados = str(resultados[0])
    return resultados
def get_jugadores_gol(nj):
    jornada = f'j{nj}'
    
    # Obtener el objeto de jugadores_gol
    jugadores_gol_obj = jugadores_gol.objects.first()
    


    if jugadores_gol_obj:
        # Obtener el valor del campo correspondiente (j1, j2, etc.)
        return getattr(jugadores_gol_obj, jornada)
    
    return None
def get_PI(nj):
    jornada = f'j{nj}'

    equipos_PI = PI.objects.first()

    if equipos_PI:
        return getattr(equipos_PI, jornada)

    return None

def get_tiempo(nj):
    jornada = f'j{nj}'
    
    # Obtener el objeto de jugadores_gol
    tiempo_obj = tiempo.objects.first()
    
    if tiempo_obj:
        # Obtener el valor del campo correspondiente (j1, j2, etc.)
        return getattr(tiempo_obj, jornada)
    
    
    return None

def get_estadisticas(nj):
    jornada = f'j{nj}'
    
    # Obtener el objeto de jugadores_gol
    tiempo_obj = Estadisticas.objects.first()
    
    if tiempo_obj:
        # Obtener el valor del campo correspondiente (j1, j2, etc.)
        return getattr(tiempo_obj, jornada)
    
    
    return None

def get_card_aux(nj, nombre):
    jornada = f'j{nj}'
    # Realizar la consulta utilizando los modelos de Django
    resultados = Cartas_aux.objects.filter(nombre=nombre).values_list(jornada, flat=True)
    resultados = str(resultados[0])
    return resultados


def nombre_a_campo(nombre):
    """Convierte el nombre del jugador al nombre de su campo de foto."""
    normalizado = unicodedata.normalize('NFD', nombre)
    normalizado = ''.join(caracter for caracter in normalizado if unicodedata.category(caracter) != 'Mn')
    return normalizado.lower().replace(' ', '_')


def normalizar_equipo(nombre):
    """Normaliza nombres de equipos para compararlos sin acentos ni mayusculas."""
    normalizado = unicodedata.normalize('NFD', nombre or '')
    return ''.join(caracter for caracter in normalizado if unicodedata.category(caracter) != 'Mn').lower().strip()


def desactivar_equipo_gol(nombre_jugador, equipo, equipos_jornada, horarios_jornada):
    """Marca como no disponible el equipo de una carta cuando su juego inicio."""
    campo_equipo = normalizar_equipo(equipo).replace(' ', '_').replace('-', '_')
    campos_validos = {
        campo.name for campo in Equipos_gol._meta.fields
        if campo.name not in {'id', 'nombre'}
    }
    if not campo_equipo or campo_equipo not in campos_validos:
        return

    indice_partido = next(
        (indice for indice, encuentro in enumerate(equipos_jornada)
         if normalizar_equipo(equipo) in normalizar_equipo(encuentro)),
        None,
    )
    if (
        indice_partido is not None
        and indice_partido < len(horarios_jornada)
        and partido_ya_inicio(horarios_jornada[indice_partido])
    ):
        Equipos_gol.objects.filter(nombre=nombre_jugador).update(**{campo_equipo: '0'})


def resumir_apartado_especial(valor_auxiliar):
    """Convierte los datos auxiliares nuevos o heredados a textos para el detalle."""
    if not valor_auxiliar or valor_auxiliar == 'NA':
        return []

    try:
        datos = json.loads(valor_auxiliar)
    except (TypeError, json.JSONDecodeError):
        return [valor_auxiliar]

    resumen = []
    if datos.get('ot'):
        resumen.append(f"OT en juegos: {', '.join(map(str, datos['ot']))}")
    if datos.get('equipo'):
        resumen.append(f"Equipo: {datos['equipo']}")
    if datos.get('jugadores'):
        jugadores = [jugador for jugador in datos['jugadores'].values() if jugador]
        if jugadores:
            resumen.append(f"Jugadores: {', '.join(jugadores)}")
    if datos.get('tiempo'):
        inicio = datos['tiempo'].get('inicio')
        fin = datos['tiempo'].get('fin')
        if inicio is not None and fin is not None:
            resumen.append(f'Tiempo: {inicio} - {fin} min')
    if datos.get('momios'):
        resumen.append('Momios: ' + ', '.join(f'{clave}: {valor}' for clave, valor in datos['momios'].items()))
    if datos.get('pi'):
        resumen.append(f"Apuesta: juego {datos['pi'].get('partido')} por {datos['pi'].get('puntos')} puntos")
    for apuesta in datos.get('apuestas', []):
        resumen.append(f"Apuesta: juego {apuesta.get('partido')} por {apuesta.get('puntos')} puntos")

    return resumen


def obtener_juegos_ot(valor_auxiliar):
    """Obtiene los numeros de juego con opcion triple desde Cartas_aux."""
    try:
        datos = json.loads(valor_auxiliar)
        return {int(numero) for numero in datos.get('ot', [])}
    except (TypeError, ValueError, json.JSONDecodeError):
        return set()


def obtener_equipo_m(valor_auxiliar):
    """Obtiene el equipo elegido por la carta Multiplicador desde Cartas_aux."""
    try:
        return json.loads(valor_auxiliar).get('equipo', '')
    except (TypeError, json.JSONDecodeError):
        return valor_auxiliar if valor_auxiliar and valor_auxiliar != 'NA' else ''


def obtener_datos_jugador_gol(valor_auxiliar):
    """Obtiene el equipo y los dos jugadores seleccionados para la carta J."""
    try:
        datos = json.loads(valor_auxiliar)
    except (TypeError, json.JSONDecodeError):
        return '', []

    jugadores = [jugador for jugador in datos.get('jugadores', {}).values() if jugador]
    return datos.get('equipo', ''), jugadores[:2]


def normalizar_nombre(nombre):
    """Normaliza nombres de jugadores para compararlos sin acentos ni mayusculas."""
    return normalizar_equipo(nombre)


def obtener_datos_estadistica(valor_auxiliar):
    """Obtiene el equipo y las tres elecciones de momios de la carta E."""
    try:
        datos = json.loads(valor_auxiliar)
    except (TypeError, json.JSONDecodeError):
        return '', {}
    return datos.get('equipo', ''), datos.get('momios', {})


def signo_momio(valor):
    """Convierte 'Mas de' o 'Menos de' al signo usado en Estadisticas."""
    valor_normalizado = normalizar_equipo(valor)
    if valor_normalizado.startswith('mas de'):
        return '+'
    if valor_normalizado.startswith('menos de'):
        return '-'
    return ''


def obtener_estadisticas_equipo(estadisticas, equipo):
    """Devuelve los signos reales de goles, tarjetas y esquinas para un equipo."""
    for estadistica in estadisticas.split(','):
        partes = estadistica.strip().split()
        if len(partes) >= 4 and normalizar_equipo(' '.join(partes[3:])) == normalizar_equipo(equipo):
            return partes[:3]
    return []


def obtener_datos_tiempo(valor_auxiliar):
    """Obtiene el equipo y el rango elegido por la carta T."""
    try:
        datos = json.loads(valor_auxiliar)
        tiempo_elegido = datos.get('tiempo', {})
        inicio = tiempo_elegido.get('inicio')
        fin = tiempo_elegido.get('fin')
        if inicio is None or fin is None:
            return datos.get('equipo', ''), None
        return datos.get('equipo', ''), (int(inicio), int(fin))
    except (TypeError, ValueError, json.JSONDecodeError):
        return '', None


def rango_tiempo_en_registro(tiempos, equipo, rango):
    """Indica si el rango inicio-fin del equipo aparece en tabla_general_tiempo."""
    if not rango:
        return False

    inicio, fin = rango
    for entrada in tiempos.split(','):
        try:
            rango_real, equipo_real = entrada.strip().split(':', 1)
        except ValueError:
            continue
        if rango_real.strip() == f'{inicio}-{fin}' and normalizar_equipo(equipo_real) == normalizar_equipo(equipo):
            return True
    return False


def obtener_apuesta_pi(valor_auxiliar):
    """Obtiene la apuesta de Partido Internacional en formatos nuevos y heredados."""
    try:
        datos = json.loads(valor_auxiliar)
    except (TypeError, json.JSONDecodeError):
        return None

    apuesta = datos.get('pi')
    if isinstance(apuesta, dict):
        return apuesta

    apuestas = datos.get('apuestas', [])
    if isinstance(apuestas, list) and apuestas:
        return apuestas[0]

    return None
def get_points(prediccion_n, prediccion_s, carta, pred_j, carta_aux, jug_gol, tiempos, nj, est_jueg, p_i):
    sec_colores = ['lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon', 'lightsalmon']
    correctos = [item.strip() for item in prediccion_s.split(',')]
    pred = [item.strip() for item in pred_j.split(',')]
    p_extra = 0
    #print(prediccion_s)
    #print(pred_j)
    # Suma de puntos para Opcion doble y Opcion triple
    if carta == 'OD' or carta == 'OT' or carta == 'IQ' or carta == 'NC' or carta == "E" or carta == "PI" or carta =="CM" or carta == "FM":
        contador = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, pred)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'

            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
        
        if carta == "E" or carta == "PI":
            p_extra, sec_colores = extra_points(carta, carta_aux, jug_gol, correctos, pred, prediccion_n, pred_j, sec_colores, tiempos, nj, est_jueg, p_i)
        contador += p_extra

        #print(contador)
    elif carta == 'DQ':
        q1 = [elemento[0] for elemento in pred]
        q2 = [elemento[1] for elemento in pred]
        arr_col1 = []
        arr_col2 = []
        contador_q1 = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, q1)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador_q1 += 1
                    arr_col1.append(idx)
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador_q1 += 1
                    arr_col1.append(idx)
        contador_q2 = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, q2)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador_q2 += 1
                    arr_col2.append(idx)
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador_q2 += 1
                    arr_col2.append(idx)
        if contador_q1 > contador_q2:
            contador = contador_q1
            for i in arr_col1:
                sec_colores[i] = 'lightgreen'
            q = q1
        elif contador_q2 > contador_q1:
            contador = contador_q2
            for i in arr_col2:
                sec_colores[i] = 'lightgreen'
            q = q2
        else:
            contador = contador_q1
            for i in arr_col1:
                sec_colores[i] = 'lightgreen'
            q = q1

        #print('Doble Quiniela: ', contador, q)
    elif carta == 'J':
        contador = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, pred)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
        p_extra, sec_colores = extra_points(carta, carta_aux, jug_gol, correctos, pred, prediccion_n, pred_j, sec_colores, tiempos, nj, est_jueg, p_i)
        contador += p_extra
        #print('Jugador: ', contador)
    elif carta == 'T':
        contador = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, pred)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
        p_extra, sec_colores = extra_points(carta, carta_aux, jug_gol, correctos, pred, prediccion_n, pred_j, sec_colores, tiempos, nj, est_jueg, p_i)
        contador += p_extra
    elif carta == 'M':
        pred_M = [letra.upper() for letra in pred]
        contador = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, pred_M)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
        p_extra, sec_colores = extra_points(carta, carta_aux, jug_gol, correctos, pred, prediccion_n, pred_j, sec_colores, tiempos, nj, est_jueg, p_i)
        contador += p_extra
        #print(p_extra, sec_colores)
    elif carta == 'MA':
        q_s = marcador_a_secuencia(pred_j)
        q_s = [item.strip() for item in q_s.split(',')]
        contador = 0
        for idx, (valor1, valor2) in enumerate(zip(correctos, q_s)):
            if len(valor2) == 1:
                if valor1 == valor2 or valor1 in valor2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
            else:
                subvalores2 = [valor2[i:i+1] for i in range(0, len(valor2), 1)]
                if valor1 == valor2 or valor1 in subvalores2:
                    contador += 1
                    sec_colores[idx] = 'lightgreen'
        p_extra, sec_colores = extra_points(carta, carta_aux, jug_gol, correctos, pred, prediccion_n, pred_j, sec_colores, tiempos,nj, est_jueg, p_i)
        contador += p_extra
        #print('Marcador: ', contador)
    else:
        contador = 0
        #print('No aplica')
    #print(correctos, pred)
    cadena_resultante = ', '.join(sec_colores)
    return contador, p_extra, cadena_resultante

def quitar_mayusculas_y_acentos(palabra):
    
    if palabra == 'San Luis':
        palabra_sin_acentos = 'san_luis'
    elif palabra == 'Cruz azul':
        palabra_sin_acentos = 'cruz_azul'
    else:
        # Convertir la palabra a minúsculas
        palabra = palabra.lower()
        # Eliminar los acentos
        palabra_sin_acentos = ''.join((c for c in unicodedata.normalize('NFD', palabra) if unicodedata.category(c) != 'Mn'))
    return palabra_sin_acentos

def extra_points(carta, carta_aux, jug_gol, correctos, pred, pred_n, pred_j_n, colo, tiempos, nj, est_jueg, p_i):
    puntos = 0

    if carta == 'E':
        partes_auxiliar = carta_aux.split()
        if len(partes_auxiliar) < 4:
            return puntos, colo

        for i in est_jueg:
            partes_estadistica = i.split()
            if len(partes_estadistica) < 4:
                continue

            if partes_auxiliar[3] == partes_estadistica[3]:
                if partes_auxiliar[0] == partes_estadistica[0]:
                    puntos += 1
                if partes_auxiliar[1] == partes_estadistica[1]:
                    puntos += 1
                if partes_auxiliar[2] == partes_estadistica[2]:
                    puntos += 1
        #print(puntos)
    elif carta == 'PI':
        partes_apuesta = carta_aux.split(' - ', 1)
        if len(partes_apuesta) != 2:
            return puntos, colo

        try:
            puntos_apostados = int(partes_apuesta[1])
        except ValueError:
            return puntos, colo

        aux_pi = any(partes_apuesta[0] == partido.split(', ')[0] for partido in p_i)
        puntos = puntos_apostados if aux_pi else -puntos_apostados

    elif carta == 'J':
        p = 0
        jug = carta_aux.split(" ")
        print(carta_aux.split(" "))
        print(jug_gol)
        for j in jug:
            if j in jug_gol:
                p += 1
        if p == 2:
            puntos = 3
        elif p == 1:
            puntos = 2
            #print(carta_aux)
            #print('Puntos por jugador que mete gol: ', puntos)
    elif carta == 'T':
        if carta_aux in tiempos and ':' in carta_aux:
            partes_auxiliar = carta_aux.split(":", 1)
            rango = partes_auxiliar[0].split("-", 1)
            if len(rango) != 2:
                return puntos, colo
            ti = int(rango[1]) - int(rango[0])
            if ti == 45:
                puntos = 1
            elif ti == 30:
                puntos = 2  
            elif ti == 15:
                puntos = 3
            elif ti == 5:
                puntos = 5 
            else:
                puntos = 0         
        #print('Puntos por jugador que mete gol: ', puntos)
    elif carta == 'M':
        #if correctos[int(carta_aux)] == pred[int(carta_aux)]:
        eq = [""]
        jornada = f'j{nj}'
        secuencia = []
        puntos = 0
        reg2 = Equipos.objects.all()
        for registro in reg2:
            secuencia = [item.strip() for item in getattr(registro, jornada).split(',')]
        for i in range(len(secuencia)):
            eq = secuencia[i].split(" vs ")
            #print(eq[0], eq[1])
            pal1 = quitar_mayusculas_y_acentos(str(eq[0]))
            pal2 = quitar_mayusculas_y_acentos(str(eq[1]))
            if str(carta_aux) == str(pal1) or str(carta_aux) == str(pal2):
                print("Juego: ", i+1)
                print("Color: ", colo[i])
                if colo[i] == "lightgreen":
                    colo[i] = "goldenrod"
                    puntos = 2
        #print("Secuencia: ", secuencia)
        #datos_procesados.append({
        #    'nombre': registro.eq,
        #})
        #print("AUX: ", carta_aux)
        #colo[0] = 'goldenrod'
        #print('Puntos por el Multiplicador: ', puntos)
    elif carta == 'MA':
        s1 = [item.strip() for item in pred_n.split(',')]
        s2 = [item.strip() for item in pred_j_n.split(',')]
        c = []
        for i in range(len(s1)):
            if s1[i] == s2[i]:
                puntos += 1
                c.append(i)
        for i in c:
            colo[i] = 'aquamarine'
        #print('Puntos por el Marcador: ', puntos)
    else:
        #print('No hay puntos extra')
        puntos = 0
    #print(puntos, colo)
    return puntos, colo

def get_pts_car(carta, nj):
    jornada = f'j{nj}'
    if carta == 'NC':
        pts = 9
    elif carta == 'OD':
        pts = 8
    elif carta == 'T':
        pts = 7
    elif carta == 'J':
        pts = 6
    elif carta == 'DQ':
        pts = 5
    elif carta == 'M':
        pts = 4
    elif carta == 'OT':
        pts = 3
    elif carta == 'MA':
        pts = 2
    else:
        pts = 1
    return pts

def actualizar_puntos_cartas(nombre, pts, nj):
    if nombre != 'Resultados':
        jornada = f'j{nj}'

        # Actualizar los puntos en la tabla Jornadas
        jornada_obj = Puntos_cartas.objects.get(nombre=nombre)
        setattr(jornada_obj, jornada, pts)
        jornada_obj.save()
        #print('SI')
def actualizar_puntos(nombre, nj, puntos, puntos_extra):
    if nombre != 'Resultados':
        jornada = f'j{nj}'
        #print("8")
        # Actualizar los puntos en la tabla Jornadas
        jornada_obj = Jornadas.objects.get(nombre=nombre)
        #print("9")
        setattr(jornada_obj, jornada, puntos)
        #print("10")
        jornada_obj.save()
        #print("11")
        #print('SI')
        # Actualizar los puntos extras en la tabla PuntosExtra
        #print("12")
        puntos_extra_obj = Puntos_extra.objects.get(nombre=nombre)
        #print("13")
        setattr(puntos_extra_obj, jornada, puntos_extra)
        #print("14")
        puntos_extra_obj.save()
        #print('NO')
def actualizar_suma_puntos(nombre):
    if nombre != 'Resultados':
        # Obtener el objeto de jornadas
        jornadas_obj = Jornadas.objects.filter(nombre=nombre).first()

        if jornadas_obj:
            # Sumar los valores de las jornadas
            suma = sum([getattr(jornadas_obj, f'j{i}') for i in range(1, 18)])

            # Actualizar el campo suma_j en el objeto de jornadas
            jornadas_obj.suma_j = suma
            jornadas_obj.save()
def actualizar_suma_puntos_cartas(nombre):
    if nombre != 'Resultados':
        # Obtener el objeto de jornadas
        jornadas_obj = Puntos_cartas.objects.filter(nombre=nombre).first()
        jornadas_obj2 = Jornadas.objects.filter(nombre=nombre).first()

        if jornadas_obj:
            # Sumar los valores de las jornadas
            suma = sum([getattr(jornadas_obj, f'j{i}') for i in range(1, 18)])

            # Actualizar el campo suma_j en el objeto de jornadas
            jornadas_obj2.suma_j_c = suma
            jornadas_obj2.save()
def actualizar_colores(nombre, sec_colores, nj):
    if nombre != 'Resultados':
        # Obtener el objeto de colores
        colores_obj = Colores.objects.filter(nombre=nombre).first()

        if colores_obj:
            # Asignar el valor de sec_colores al campo correspondiente (j1, j2, etc.)
            setattr(colores_obj, f'j{nj}', sec_colores)
            colores_obj.save()
def actualizar_DQ_MA(nj, carta, nombre):
    registros = Prediccion.objects.filter(nombre=nombre)
    nombre_campo = f'pJ{nj}'
    #print('Jugadores Disponibles')
    if carta == 'DQ':
        for r in registros:
            conteo_X = getattr(r, nombre_campo).split(', ').count('X')
            if conteo_X == 11:
                objeto = get_object_or_404(Prediccion, nombre=r.nombre)
                setattr(objeto, nombre_campo, 'XX, XX, XX, XX, XX, XX, XX, XX, XX, XX, XX')
                objeto.save()
    elif carta == 'T':
        for r in registros:
            conteo_X = getattr(r, nombre_campo).split(', ').count('X')
            if conteo_X == 11:
                objeto = get_object_or_404(Cartas_aux, nombre=nombre)
                nombre_campo = f'j{nj}'
                setattr(objeto, nombre_campo, "0-0:NA")
                objeto.save()
    
    elif carta == 'E':
        for r in registros:
            conteo_X = getattr(r, nombre_campo).split(', ').count('X')
            if conteo_X == 11:
                objeto = get_object_or_404(Cartas_aux, nombre=nombre)
                nombre_campo = f'j{nj}'
                setattr(objeto, nombre_campo, "- - - NA")
                objeto.save()
    
                
    """
    nombres = []
    if carta == 'DQ':
        print(nj, carta)
        for r in registros:
            if r.nombre != 'Resultados':
                #conteo_X = getattr(r, nombre_campo).split(', ').count('X')
                conteo_X = getattr(r, nombre_campo).split(', ').count('XX')
                print(conteo_X)
                if conteo_X == 11:

                    objeto = get_object_or_404(Prediccion, nombre=r.nombre)
                    print("SI")
                    setattr(objeto, nombre_campo, 'X, X, X, X, X, X, X, X, X, X, X')
                    objeto.save()
    """
    
def jornadas(request):

    if request.method == 'POST':
        jor = request.POST.get('opciones')
        jor = int(jor)
        #print(type(jor))
    else:
        jor = 1

    ############# ACTUALIZAR QUINIELAS #################
    Resultados = sec_resultados(jor)
    Resultados_s = marcador_a_secuencia(Resultados)
    Jugadores_con_gol = get_jugadores_gol(jor)
    Jugadores_con_gol = Jugadores_con_gol.split(', ')
    Estadisticas_juegos = get_estadisticas(jor)
    Estadisticas_juegos = Estadisticas_juegos.split(', ')
    tiempos = get_tiempo(jor)
    tiempos = tiempos.split(', ')
    partidos_I = get_PI(jor)
    partidos_I = partidos_I.split(', ')
    #print(Resultados)
    #print(Resultados_s)
    #print(Jugadores_con_gol)
    for n in range(len(Jugadores)):
        #print('XXXX', jor, Jugadores[n])
        carta = get_card(jor, Jugadores[n])
        #print("1")
        actualizar_DQ_MA(jor, carta, Jugadores[n])
        #print("2")
        carta_auxiliar = get_card_aux(jor, Jugadores[n])
        #print("3")
        prediccion = get_predict(jor, Jugadores[n])
        #pts_cartas = get_pts_car(carta, jor)
        #print("4")
        puntos, puntos_extra, sec_colores = get_points(Resultados, Resultados_s, carta, prediccion, carta_auxiliar, Jugadores_con_gol, tiempos, jor, Estadisticas_juegos, partidos_I)
        #print("5")
        actualizar_puntos_cartas(Jugadores[n], puntos_extra, jor)
        #print("6")
        actualizar_suma_puntos_cartas(Jugadores[n])
        #print(Jugadores[n], carta, carta_auxiliar, prediccion)
        #print(Jugadores[n], carta, carta_auxiliar, prediccion)
        #print("7")
        #print(puntos, puntos_extra, sec_colores)
        actualizar_puntos(Jugadores[n], jor, puntos, puntos_extra)
        #print("SI")
        actualizar_suma_puntos(Jugadores[n])
        actualizar_colores(Jugadores[n], sec_colores, jor)
        #print(puntos, puntos_extra)
        #print("*"*50)
        
    ####################################################




    # =========================
    # CONSULTAS
    # =========================
    registros = list(Prediccion.objects.all())
    registros2 = list(Equipos.objects.all())
    reg_puntos = list(Jornadas.objects.all())
    reg_car = list(Cartas.objects.all())
    reg_car_aux = list(Cartas_aux.objects.all())
    reg_extra = list(Puntos_extra.objects.all())
    reg_c = list(Colores.objects.all())

    print("REGISTROS: ", registros)

    def crear_diccionario_puntos(registro_puntos, jor):
        puntos_por_nombre = {}
        for r in registro_puntos:
            puntos_por_nombre[r.nombre] = getattr(r, f'j{jor}')
        return puntos_por_nombre


    def ordenar_nombres(registros, registro_puntos, jor):
        puntos = crear_diccionario_puntos(registro_puntos, jor)

        registros_ordenados = sorted(
            registros,
            key=lambda r: (
                r.nombre != "Resultados",   # False va primero
                -puntos.get(r.nombre, 0)    # mayor a menor
            )
        )

        return registros_ordenados

    
    registros = ordenar_nombres(registros, reg_puntos, jor)
    # =========================
    # ORDEN PERSONALIZADO
    # =========================
    def orden_personalizado(registro):
        if registro.nombre == "Resultados":
            return (0,)
        return (1, registro.nombre)
    
    #print("REGISTROS: ", registros)
    #registros = sorted(registros, key=orden_personalizado)
    #print("REGISTROS: ", registros)
    # =========================
    # MATCH POR NOMBRE
    # =========================
    def match_por_nombre(base, origen):
        salida = []
        for b in base:
            for o in origen:
                if b.nombre == o.nombre:
                    salida.append(o)
        return salida

    reg_pts = match_por_nombre(registros, reg_puntos)
    reg_cartas = match_por_nombre(registros, reg_car)
    reg_cartas_aux = match_por_nombre(registros, reg_car_aux)
    reg_ep = match_por_nombre(registros, reg_extra)
    reg_colores = match_por_nombre(registros, reg_c)

    # =========================
    # CAMPOS DINÁMICOS
    # =========================
    nombre_campo = f"pJ{jor}"
    nombre_campo2 = f"j{jor}"

    # =========================
    # PUNTOS EXTRA
    # =========================
    lis_exp = []
    for reg in reg_ep:
        valor = getattr(reg, nombre_campo2)
        if valor != 0:
            lis_exp.append({
                "nombre": reg.nombre,
                "puntos_extra": valor
            })

    # =========================
    # COLUMNAS
    # =========================
    datos_procesados = []

    # Equipos (columnas fijas)
    for eq in registros2:
        datos_procesados.append({"nombre": eq.eq})

    # Jugadores
    for r in registros:
        datos_procesados.append({"nombre": r.nombre})

    # =========================
    # FILAS (sec_pred)
    # =========================
    sec_pred = []

    # Longitud base segura
    base_seq = getattr(registros2[0], nombre_campo2).split(",")
    total_filas = len(base_seq)

    for i in range(total_filas):
        fila = []

        # Equipos
        for eq in registros2:
            seq = getattr(eq, nombre_campo2).split(",")
            fila.append([seq[i].strip(), "lightgreen"])

        # Jugadores
        for idx, r in enumerate(registros):
            seq = getattr(r, nombre_campo).split(",")

            if idx == 0:
                color = "thistle"
            elif idx - 1 < len(reg_colores):
                col_seq = getattr(reg_colores[idx - 1], nombre_campo2).split(",")
                color = col_seq[i]
            else:
                color = "white"

            fila.append([seq[i].strip(), color])

        sec_pred.append({"pred": fila})

    # =========================
    # FILAS EXTRA
    # =========================
    def fila_extra(registros_extra):
        fila = []

        # EQUIPOS (vacíos)
        for _ in registros2:
            fila.append(["", "lightgoldenrodyellow"])

        # RESULTADOS (vacío, MUY IMPORTANTE)
        fila.append(["", "lightgoldenrodyellow"])

        # JUGADORES
        for r in registros_extra:
            fila.append([getattr(r, nombre_campo2), "lightgoldenrodyellow"])

        return {"pred": fila}


    sec_pred.append(fila_extra(reg_pts))
    sec_pred.append(fila_extra(reg_cartas))
    sec_pred.append(fila_extra(reg_cartas_aux))

    # =========================
    # PARTICIONADO EN BLOQUES
    # =========================
    BLOQUE = 6

    columnas = datos_procesados

    num_equipos = len(registros2)
    num_fijas = num_equipos + 1  # EQUIPOS + RESULTADOS

    fijas = columnas[:num_fijas]
    jugadores = columnas[num_fijas:]

    bloques = []

    for i in range(0, len(jugadores), BLOQUE):
        bloque_cols = fijas + jugadores[i:i + BLOQUE]
        bloque_rows = []

        for fila in sec_pred:
            pred = fila["pred"]

            nueva_pred = (
                pred[:num_fijas] +
                pred[num_fijas + i : num_fijas + i + BLOQUE]
            )

            bloque_rows.append({"pred": nueva_pred})

        bloques.append({
            "columnas": bloque_cols,
            "filas": bloque_rows
        })

    fotos_jugadores = Fotos_jugadores.objects.first()
    cartas_por_nombre = {registro.nombre: getattr(registro, nombre_campo2) for registro in reg_car}
    auxiliares_por_nombre = {registro.nombre: getattr(registro, nombre_campo2) for registro in reg_car_aux}
    equipos_jornada = [equipo.strip() for equipo in getattr(registros2[0], nombre_campo2).split(',')] if registros2 else []
    resultados_jornada = [resultado.strip() for resultado in Resultados.split(',')]
    horarios_objeto = Horarios_Equipos.objects.first()
    horarios_jornada = [horario.strip() for horario in getattr(horarios_objeto, nombre_campo2, '').split(',')] if horarios_objeto else []
    registro_goles = jugadores_gol.objects.first()
    goleadores_jornada = {
        normalizar_nombre(goleador)
        for goleador in getattr(registro_goles, nombre_campo2, '').split(',')
        if goleador.strip() and goleador.strip().upper() != 'NA'
    } if registro_goles else set()
    registro_estadisticas = Estadisticas.objects.first()
    estadisticas_jornada = getattr(registro_estadisticas, nombre_campo2, '') if registro_estadisticas else ''
    registro_momios = Momios.objects.first()
    valores_momios = getattr(registro_momios, nombre_campo2, '').split() if registro_momios else []
    registro_tiempos = tiempo.objects.first()
    tiempos_jornada = getattr(registro_tiempos, nombre_campo2, '') if registro_tiempos else ''
    detalle_jugadores = []

    for registro in registros:
        if registro.nombre == 'Resultados':
            continue

        carta_jugador = cartas_por_nombre.get(registro.nombre, 'NC')
        valor_auxiliar = auxiliares_por_nombre.get(registro.nombre, 'NA')
        juegos_ot = obtener_juegos_ot(valor_auxiliar) if carta_jugador == 'OT' else set()
        equipo_m = obtener_equipo_m(valor_auxiliar) if carta_jugador == 'M' else ''
        equipo_j, jugadores_j = obtener_datos_jugador_gol(valor_auxiliar) if carta_jugador == 'J' else ('', [])
        equipo_e, momios_e = obtener_datos_estadistica(valor_auxiliar) if carta_jugador == 'E' else ('', {})
        equipo_t, rango_t = obtener_datos_tiempo(valor_auxiliar) if carta_jugador == 'T' else ('', None)
        apuesta_pi = obtener_apuesta_pi(valor_auxiliar) if carta_jugador == 'PI' else None
        equipo_carta = {
            'M': equipo_m,
            'J': equipo_j,
            'E': equipo_e,
            'T': equipo_t,
        }.get(carta_jugador, '')
        if equipo_carta:
            desactivar_equipo_gol(
                registro.nombre,
                equipo_carta,
                equipos_jornada,
                horarios_jornada,
            )
        predicciones = [prediccion.strip() for prediccion in getattr(registro, nombre_campo).split(',')]
        juegos = []
        puntos = 0
        puntos_extra = 0
        detalle_jugadores_gol = []
        detalle_momios = []
        detalle_tiempo = None
        detalle_pi = None
        for indice, prediccion in enumerate(predicciones[:11]):
            horario = horarios_jornada[indice] if indice < len(horarios_jornada) else '0'
            if not partido_ya_inicio(horario):
                continue

            numero_juego = indice + 1
            resultado = resultados_jornada[indice] if indice < len(resultados_jornada) else 'NA'
            tiene_ot = numero_juego in juegos_ot
            estado = estado_prediccion(prediccion, resultado)
            prediccion_corregida = carta_jugador == 'FM' and prediccion.upper() == 'C'
            prediccion_mostrar = prediccion
            if prediccion_corregida and resultado.upper() != 'NA':
                prediccion_mostrar = marcador_a_secuencia(resultado).strip()
                estado = 'corregido'
            marcador_exacto = (
                carta_jugador == 'MA'
                and resultado.upper() != 'NA'
                and prediccion.strip() == resultado.strip()
            )
            tiene_m = bool(equipo_m and normalizar_equipo(equipo_m) in normalizar_equipo(
                equipos_jornada[indice] if indice < len(equipos_jornada) else ''
            ))

            # OT garantiza el punto solo cuando el resultado final ya fue capturado.
            if tiene_ot and resultado.upper() != 'NA':
                estado = 'acertado'

            if carta_jugador == 'OT' and estado == 'acertado':
                puntos += 1

            if carta_jugador == 'M' and estado == 'acertado':
                puntos += 1
                if tiene_m:
                    puntos_extra += 2

            if carta_jugador == 'J' and estado == 'acertado':
                puntos += 1

            if carta_jugador == 'E' and estado == 'acertado':
                puntos += 1

            if carta_jugador == 'T' and estado == 'acertado':
                puntos += 1

            if carta_jugador == 'MA' and estado == 'acertado':
                puntos += 1
                if marcador_exacto:
                    puntos_extra += 1
                    estado = 'marcador-exacto'

            if carta_jugador == 'FM' and (estado == 'acertado' or estado == 'corregido'):
                puntos += 1

            if carta_jugador == 'PI' and estado == 'acertado':
                puntos += 1

            juegos.append({
                'numero': numero_juego,
                'encuentro': equipos_jornada[indice] if indice < len(equipos_jornada) else f'Juego {indice + 1}',
                'prediccion': prediccion_mostrar,
                'estado': estado,
                'tiene_ot': tiene_ot,
                'tiene_m': tiene_m and estado == 'acertado',
                'marcador_exacto': marcador_exacto,
                'prediccion_corregida': prediccion_corregida and resultado.upper() != 'NA',
            })

        if carta_jugador == 'J' and equipo_j:
            indice_equipo_j = next(
                (indice for indice, encuentro in enumerate(equipos_jornada)
                 if normalizar_equipo(equipo_j) in normalizar_equipo(encuentro)),
                None,
            )
            partido_j_iniciado = (
                indice_equipo_j is not None
                and indice_equipo_j < len(horarios_jornada)
                and partido_ya_inicio(horarios_jornada[indice_equipo_j])
            )

            for jugador in jugadores_j:
                estado_jugador = 'pendiente'
                if partido_j_iniciado:
                    estado_jugador = 'acertado' if normalizar_nombre(jugador) in goleadores_jornada else 'fallado'
                detalle_jugadores_gol.append({
                    'nombre': jugador,
                    'estado': estado_jugador,
                    'bono': 0,
                })

            aciertos_jugador = sum(jugador['estado'] == 'acertado' for jugador in detalle_jugadores_gol)
            if aciertos_jugador == 1:
                puntos_extra = 2
                for jugador in detalle_jugadores_gol:
                    if jugador['estado'] == 'acertado':
                        jugador['bono'] = 2
            elif aciertos_jugador == 2:
                puntos_extra = 3
                detalle_jugadores_gol[0]['bono'] = 2
                detalle_jugadores_gol[1]['bono'] = 1

        if carta_jugador == 'E' and equipo_e:
            indice_equipo_e = next(
                (indice for indice, encuentro in enumerate(equipos_jornada)
                 if normalizar_equipo(equipo_e) in normalizar_equipo(encuentro)),
                None,
            )
            partido_e_iniciado = (
                indice_equipo_e is not None
                and indice_equipo_e < len(horarios_jornada)
                and partido_ya_inicio(horarios_jornada[indice_equipo_e])
            )
            signos_reales = obtener_estadisticas_equipo(estadisticas_jornada, equipo_e) if partido_e_iniciado else []
            categorias = [('Goles', 'goles'), ('Tarjetas', 'tarjetas'), ('Tiros de esquina', 'tiros_esquina')]

            for indice, (etiqueta, campo) in enumerate(categorias):
                signo_elegido = signo_momio(momios_e.get(campo, ''))
                valor_momio = valores_momios[indice] if indice < len(valores_momios) else ''
                eleccion = f'{signo_elegido}{valor_momio}' if signo_elegido and valor_momio else valor_momio
                estado_momio = 'pendiente'
                if partido_e_iniciado:
                    estado_momio = 'acertado' if indice < len(signos_reales) and signo_elegido == signos_reales[indice] else 'fallado'
                detalle_momios.append({
                    'categoria': etiqueta,
                    'eleccion': eleccion,
                    'estado': estado_momio,
                    'bono': 1 if estado_momio == 'acertado' else 0,
                })
            puntos_extra = sum(momio['bono'] for momio in detalle_momios)

        if carta_jugador == 'T' and equipo_t and rango_t:
            indice_equipo_t = next(
                (indice for indice, encuentro in enumerate(equipos_jornada)
                 if normalizar_equipo(equipo_t) in normalizar_equipo(encuentro)),
                None,
            )
            partido_t_iniciado = (
                indice_equipo_t is not None
                and indice_equipo_t < len(horarios_jornada)
                and partido_ya_inicio(horarios_jornada[indice_equipo_t])
            )
            duracion = rango_t[1] - rango_t[0]
            bono_por_duracion = {45: 1, 30: 2, 15: 3, 5: 5}
            puntos_tiempo = bono_por_duracion.get(duracion, 0)
            atinado_tiempo = rango_tiempo_en_registro(tiempos_jornada, equipo_t, rango_t)
            estado_tiempo = 'pendiente'
            if partido_t_iniciado:
                estado_tiempo = 'acertado' if atinado_tiempo else 'fallado'
            if estado_tiempo == 'acertado':
                puntos_extra = puntos_tiempo
            detalle_tiempo = {
                'rango': f'{rango_t[0]}-{rango_t[1]} min',
                'estado': estado_tiempo,
                'bono': puntos_tiempo if estado_tiempo == 'acertado' else 0,
            }

        if carta_jugador == 'PI' and apuesta_pi:
            try:
                numero_partido_pi = int(apuesta_pi.get('partido'))
                puntos_apostados = int(apuesta_pi.get('puntos'))
            except (TypeError, ValueError):
                numero_partido_pi = 0
                puntos_apostados = 0

            indice_pi = numero_partido_pi - 1
            resultado_pi = resultados_jornada[indice_pi] if 0 <= indice_pi < len(resultados_jornada) else 'NA'
            prediccion_pi = predicciones[indice_pi] if 0 <= indice_pi < len(predicciones) else 'X'
            estado_pi = 'pendiente'
            puntos_pi = 0
            if resultado_pi.upper() != 'NA':
                if estado_prediccion(prediccion_pi, resultado_pi) == 'acertado':
                    estado_pi = 'acertado'
                    puntos_pi = puntos_apostados
                else:
                    estado_pi = 'fallado'
                    puntos_pi = -puntos_apostados
            puntos_extra = puntos_pi
            detalle_pi = {
                'partido': numero_partido_pi,
                'puntos_apostados': puntos_apostados,
                'estado': estado_pi,
                'resultado': puntos_pi,
            }

        if carta_jugador in {'OT', 'M', 'E', 'T', 'MA', 'FM', 'PI'}:
            Jornadas.objects.filter(nombre=registro.nombre).update(**{nombre_campo2: puntos})
        if carta_jugador in {'M', 'J', 'E', 'T', 'MA', 'PI'}:
            Puntos_extra.objects.filter(nombre=registro.nombre).update(**{nombre_campo2: puntos_extra})
        if carta_jugador == 'J':
            Jornadas.objects.filter(nombre=registro.nombre).update(**{nombre_campo2: puntos})

        foto_base64 = getattr(fotos_jugadores, nombre_a_campo(registro.nombre), '') if fotos_jugadores else ''
        detalle_jugadores.append({
            'nombre': registro.nombre,
            'iniciales': ''.join(parte[0] for parte in registro.nombre.split()),
            'foto': f'data:image/webp;base64,{foto_base64}' if foto_base64 else '',
            'carta': carta_jugador,
            'puntos': puntos + puntos_extra,
            'juegos': juegos,
            'apartado_especial': resumir_apartado_especial(valor_auxiliar),
            'equipo_j': equipo_j,
            'jugadores_gol': detalle_jugadores_gol,
            'equipo_e': equipo_e,
            'momios': detalle_momios,
            'equipo_t': equipo_t,
            'tiempo': detalle_tiempo,
            'pi': detalle_pi,
        })

    clasificacion_general = [jugador.copy() for jugador in detalle_jugadores]
    clasificacion_general.sort(key=lambda jugador: (-jugador['puntos'], jugador['nombre']))
    puntos_repetidos = {
        jugador['puntos'] for jugador in clasificacion_general
        if sum(otro_jugador['puntos'] == jugador['puntos'] for otro_jugador in clasificacion_general) > 1
    }
    puntos_anterior = None
    posicion = 0
    for indice, jugador in enumerate(clasificacion_general):
        if jugador['puntos'] != puntos_anterior:
            posicion = indice + 1
            puntos_anterior = jugador['puntos']
        jugador['posicion'] = posicion
        jugador['empate'] = jugador['puntos'] in puntos_repetidos

    niveles_puntos = sorted({jugador['puntos'] for jugador in clasificacion_general}, reverse=True)
    niveles_por_grupo, grupos_con_nivel_extra = divmod(len(niveles_puntos), 3)
    limites_niveles = []
    inicio_nivel = 0
    for indice_grupo in range(3):
        cantidad_niveles = niveles_por_grupo + (1 if indice_grupo < grupos_con_nivel_extra else 0)
        limites_niveles.append(set(niveles_puntos[inicio_nivel:inicio_nivel + cantidad_niveles]))
        inicio_nivel += cantidad_niveles

    grupos_general = [
        {
            'titulo': titulo,
            'jugadores': [
                jugador for jugador in clasificacion_general
                if jugador['puntos'] in limites_niveles[indice]
            ],
            'estilo': estilo,
        }
        for indice, (titulo, estilo) in enumerate([
            ('Tremendos cracks', 'mayores'),
            ('Ni pichan ni cachan ni dejan batear', 'medios'),
            ('Mediocres', 'bajos'),
        ])
    ]

    # =========================
    # RENDER
    # =========================
    return render(
        request,
        "jornadas/jornadas.html",
        {
            "bloques": bloques,
            "detalle_jugadores": detalle_jugadores,
            "grupos_general": grupos_general,
            "page": "jornadas",
            "jornada_actual": jor,
            "puntos_extra": lis_exp
        }
    )



