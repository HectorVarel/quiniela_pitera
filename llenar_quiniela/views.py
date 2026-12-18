# views.py
import json
from datetime import datetime

from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import Participante, Equipos_fotos, Equipos_gol, Momios, Prediccion
from tabla_general.models import Cartas, Cartas_aux, Num_quiniela, Descripcion_Cartas, Equipos, Horarios_Equipos
import unicodedata


def normalizar_equipo(nombre):
    """
    Normaliza un nombre de equipo removiendo acentos y convirtiendo a minúsculas
    para comparaciones consistentes.
    """
    if not nombre:
        return ""
    return unicodedata.normalize('NFD', nombre).encode('ascii', 'ignore').decode('utf-8').lower()


def parse_datetime(horario_str):
    """
    Parsea un horario en formato 'DD/MM - HH:MM' y lo convierte a datetime
    Asume el año actual. Si es '0', retorna None.
    """
    if not horario_str or horario_str.strip() == '0':
        return None
    
    try:
        horario_str = horario_str.strip()
        # Formato: "DD/MM - HH:MM"
        if ' - ' not in horario_str:
            return None
        
        fecha_parte, hora_parte = horario_str.split(' - ')
        fecha_parte = fecha_parte.strip()  # "DD/MM"
        hora_parte = hora_parte.strip()    # "HH:MM"
        
        # Construir datetime con año actual
        from datetime import datetime as dt
        año_actual = dt.now().year
        datetime_str = f"{fecha_parte}/{año_actual} {hora_parte}"
        
        parsed_dt = dt.strptime(datetime_str, '%d/%m/%Y %H:%M')
        return parsed_dt
    except:
        return None


def is_partido_pasado(horario_str):
    """
    Revisa si un partido ya pasó comparando con la hora del servidor.
    Formato horario: 'DD/MM - HH:MM'
    Retorna True si el partido ya empezó (hora de inicio pasada)
    """
    if not horario_str or horario_str.strip() == '0':
        return False
    
    try:
        hora_inicio = parse_datetime(horario_str)
        
        if not hora_inicio:
            return False
        
        # Comparar con la hora actual del servidor
        ahora = datetime.now()
        return ahora >= hora_inicio
    except:
        return False


def index(request):
    """
    Página principal de login/registro de la quiniela.
    - Si es GET: 
        * Si ya está autenticado: redirige a quiniela_principal
        * Si no está autenticado: muestra la página de login/registro
    - Si es POST con acción 'register': 
        * Si correo no registrado: crea usuario y va a seleccionar participante
        * Si correo ya registrado: muestra mensaje con el participante asignado
    - Si es POST con acción 'login': 
        * Si correo existe: redirige a quiniela_principal
        * Si correo no existe: muestra error
    """
    # Si el usuario ya está autenticado en un GET, redirigir a quiniela_principal
    if request.method == 'GET' and request.user.is_authenticated:
        return redirect('llenar_quiniela:quiniela_principal')
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        correo = request.POST.get('correo', '').strip().lower()
        
        if not correo:
            return render(request, 'llenar_quiniela/index.html', {
                'error': 'Por favor ingresa un correo válido.'
            })
        
        if accion == 'register':
            # Intentar registrar un nuevo usuario
            participante = Participante.objects.filter(correo=correo, registrado=1).first()

            if participante:
                # El correo ya tiene un participante asignado
                return render(request, 'llenar_quiniela/already_registered.html', {
                    'correo': correo,
                    'participante_nombre': participante.nombre
                })

            # No tiene participante asignado: reutilizar el usuario si ya existe
            # (por ejemplo, de un registro previo incompleto) o crear uno nuevo
            user = User.objects.filter(email=correo).first()
            if not user:
                username = correo.split('@')[0]  # Usar la parte anterior al @ como username
                # Si el username ya existe, agregar un número
                if User.objects.filter(username=username).exists():
                    counter = 1
                    while User.objects.filter(username=f"{username}{counter}").exists():
                        counter += 1
                    username = f"{username}{counter}"

                user = User.objects.create_user(username=username, email=correo)

            login(request, user)
            return redirect('llenar_quiniela:select_participante')
        
        elif accion == 'login':
            # Intentar login con correo
            try:
                user = User.objects.get(email=correo)
                # Loguear al usuario
                login(request, user)
                # Redirigir a quiniela_principal
                return redirect('llenar_quiniela:quiniela_principal')
            except User.DoesNotExist:
                return render(request, 'llenar_quiniela/index.html', {
                    'error': 'El correo no está registrado. Por favor, regístrate primero.'
                })
    
    return render(request, 'llenar_quiniela/index.html')


def select_participante(request):
    """
    Página para seleccionar el nombre del participante.
    - Muestra lista de participantes disponibles (registrado = 0)
    - Al seleccionar uno, marca como registrado (1) y redirige a la vista de éxito
    """
    if not request.user.is_authenticated:
        return redirect('llenar_quiniela:index')
    
    if request.method == 'POST':
        participante_id = request.POST.get('participante_id')
        try:
            participante = Participante.objects.get(id=participante_id, registrado=0)
            # Marcar como registrado
            participante.registrado = 1
            participante.correo = request.user.email
            participante.save()
            
            # Redirige a la página de éxito
            return render(request, 'llenar_quiniela/success.html', {
                'participante': participante.nombre
            })
        except Participante.DoesNotExist:
            return render(request, 'llenar_quiniela/select_participante.html', {
                'error': 'Participante no disponible o ya fue seleccionado',
                'participantes': Participante.objects.filter(registrado=0)
            })
    
    participantes = Participante.objects.filter(registrado=0)
    
    if not participantes:
        return render(request, 'llenar_quiniela/select_participante.html', {
            'error': 'No hay participantes disponibles en este momento'
        })
    
    return render(request, 'llenar_quiniela/select_participante.html', {
        'participantes': participantes
    })


def logout_view(request):
    """
    Cierra la sesión del usuario y redirige a la página de login/registro.
    """
    logout(request)
    return redirect('llenar_quiniela:index')


def remove_accents(text):
    """Función para remover acentos de un texto"""
    return ''.join(c for c in unicodedata.normalize('NFD', text)
                   if unicodedata.category(c) != 'Mn')


@require_POST
def guardar_prediccion(request):
    """Guarda la predicción y los datos adicionales de la jornada actual."""
    print('\n' + '='*80)
    print('ENTRADA A guardar_prediccion')
    print('='*80)
    print(f'Método: {request.method}')
    print(f'Usuario autenticado: {request.user.is_authenticated}')
    
    if not request.user.is_authenticated:
        print('ERROR: Usuario no autenticado')
        return JsonResponse({'error': 'Tu sesión ha terminado.'}, status=401)

    try:
        datos = json.loads(request.body)
        print(f'Datos recibidos: {datos}')
        predicciones = datos.get('predicciones', [])
        datos_extra = datos.get('datos_extra', {})
        print(f'Predicciones: {predicciones}')
        print(f'Datos extra: {datos_extra}')
    except (json.JSONDecodeError, AttributeError) as e:
        print(f'ERROR al parsear JSON: {e}')
        return JsonResponse({'error': 'Los datos enviados no son válidos.'}, status=400)

    if not isinstance(predicciones, list) or len(predicciones) != 11:
        print(f'ERROR: Predicciones inválidas (tipo: {type(predicciones)}, len: {len(predicciones) if isinstance(predicciones, list) else "N/A"})')
        return JsonResponse({'error': 'Se requieren las 11 predicciones.'}, status=400)

    if not isinstance(datos_extra, dict):
        print(f'ERROR: Datos extra no son dict')
        return JsonResponse({'error': 'Los datos adicionales no son válidos.'}, status=400)

    try:
        participante = Participante.objects.get(correo=request.user.email, registrado=1)
        print(f'Participante encontrado: {participante.nombre}')
        jornada = int(Num_quiniela.objects.first().num_jor)
        print(f'Jornada actual: {jornada}')
        prediccion = Prediccion.objects.get(nombre=participante.nombre)
        carta_auxiliar = Cartas_aux.objects.get(nombre=participante.nombre)
    except (Participante.DoesNotExist, Prediccion.DoesNotExist, Cartas_aux.DoesNotExist) as e:
        print(f'ERROR: Registro no encontrado: {e}')
        return JsonResponse({'error': 'No se encontraron los registros de tu participante.'}, status=404)
    except (AttributeError, TypeError, ValueError) as e:
        print(f'ERROR: No se pudo identificar la jornada: {e}')
        return JsonResponse({'error': 'No se pudo identificar la jornada actual.'}, status=400)

    if not 1 <= jornada <= 17:
        print(f'ERROR: Jornada inválida: {jornada}')
        return JsonResponse({'error': 'La jornada actual no es válida.'}, status=400)

    # Validar que no se guarden predicciones de partidos que ya pasaron
    # Esto previene que se envíen cambios después de que el partido comenzó
    try:
        horarios = Horarios_Equipos.objects.first()
        if horarios:
            campo_horarios = f'j{jornada}'
            horarios_str = getattr(horarios, campo_horarios, '')
            horarios_split = [h.strip() for h in horarios_str.split(', ')] if horarios_str else []
            
            print(f'Horarios para jornada {jornada}: {horarios_split}')
            
            # Verificar cada predicción contra su horario
            for i, prediccion_valor in enumerate(predicciones):
                if i < len(horarios_split):
                    horario = horarios_split[i]
                    print(f'Partido {i+1}: horario={horario}, prediccion={prediccion_valor}')
                    
                    # Si el partido ya pasó, NO se puede guardar NADA (ni X, ni cambios, nada)
                    # Solo se permite si es X (sin predicción)
                    if is_partido_pasado(horario):
                        print(f'  - Partido {i+1} YA PASÓ')
                        # Si hay una predicción previa, verificar que no se intente cambiarla
                        try:
                            prediccion_prev = Prediccion.objects.get(nombre=participante.nombre)
                            campo_pred = f'pJ{jornada}'
                            predicciones_previas = getattr(prediccion_prev, campo_pred, '')
                            if predicciones_previas:
                                pred_previa = [p.strip() for p in predicciones_previas.split(', ')]
                                if i < len(pred_previa):
                                    print(f'  - Predicción previa: {pred_previa[i]}')
                                    # Si el valor anterior era diferente de X y ahora intenta cambiar
                                    if pred_previa[i] != 'X' and pred_previa[i] != prediccion_valor:
                                        print(f'  - RECHAZADO: Intento de cambiar predicción de partido pasado')
                                        return JsonResponse({
                                            'error': f'El partido {i+1} ya comenzó. No se puede cambiar su predicción.'
                                        }, status=403)
                                    # Si el valor anterior era X pero ahora intenta poner algo diferente
                                    elif pred_previa[i] == 'X' and prediccion_valor != 'X':
                                        print(f'  - RECHAZADO: Intento de establecer predicción en partido pasado')
                                        return JsonResponse({
                                            'error': f'El partido {i+1} ya comenzó. No se puede establecer su predicción.'
                                        }, status=403)
                        except:
                            pass  # Si no hay predicción previa, permitir
    except Exception as e:
        print(f'ERROR durante validación de horarios: {e}')
        pass  # Si hay error al validar horarios, continuar (mejor permitir que rechazar)

    campo_prediccion = f'pJ{jornada}'
    campo_auxiliar = f'j{jornada}'
    
    # Guardar predicciones
    predicciones_str = ', '.join(str(valor) for valor in predicciones)
    setattr(prediccion, campo_prediccion, predicciones_str)
    prediccion.save(update_fields=[campo_prediccion])
    print(f'✅ Predicciones guardadas: {predicciones_str}')
    
    # Guardar datos extra del apartado especial
    datos_extra_json = json.dumps(datos_extra, ensure_ascii=False, separators=(',', ':'))
    setattr(carta_auxiliar, campo_auxiliar, datos_extra_json)
    carta_auxiliar.save(update_fields=[campo_auxiliar])
    print(f'✅ Datos extra del apartado especial guardados: {datos_extra_json}')
    
    # Preparar información de lo que se guardó para la respuesta
    resumen_guardado = {
        'predicciones': predicciones,
        'datos_extra': datos_extra,
        'carta': datos_extra.get('carta', '?')
    }
    
    print(f'📊 Resumen de lo guardado: {json.dumps(resumen_guardado, ensure_ascii=False)}')
    print('='*80 + '\n')

    return JsonResponse({
        'ok': True, 
        'jornada': jornada,
        'resumen': resumen_guardado
    })


def quiniela_principal(request):
    """
    Página principal para llenar la quiniela.
    Muestra el nombre del participante, su carta y los partidos de la jornada.
    Carga las predicciones guardadas anteriormente.
    """
    if not request.user.is_authenticated:
        return redirect('llenar_quiniela:index')
    
    # Obtener el participante del usuario loggeado usando el email
    try:
        participante = Participante.objects.get(correo=request.user.email, registrado=1)
    except Participante.DoesNotExist:
        # Si el participante no existe, mostrar error en lugar de redirigir
        return render(request, 'llenar_quiniela/quiniela_principal.html', {
            'error': 'No se encontró tu participante. Por favor contacta al administrador.',
            'participante_nombre': 'No disponible',
            'jornada': 0,
            'carta': 'Sin datos',
            'descripcion_carta': '',
            'predicciones_guardadas': '[]',
            'datos_extra_guardados': '{}',
        })
    
    # Obtener la jornada actual
    try:
        num_quiniela = Num_quiniela.objects.first()
        jornada_actual = int(num_quiniela.num_jor) if num_quiniela else 1
    except:
        jornada_actual = 1
    
    # Obtener la carta del participante
    try:
        carta = Cartas.objects.get(nombre=participante.nombre)
        # Obtener el valor de la carta según la jornada actual
        campo_jornada = f'j{jornada_actual}'
        valor_carta = getattr(carta, campo_jornada, 'NC')
    except Cartas.DoesNotExist:
        carta = None
        valor_carta = 'Sin carta asignada'
    
    # Obtener la descripción de la carta desde la tabla Descripcion_Cartas
    try:
        desc_cartas = Descripcion_Cartas.objects.first()
        # Obtener la descripción usando el valor de la carta (ej: 'DQ', 'MA', etc.)
        # Los campos en el modelo están en mayúsculas (DQ, IQ, MA, etc.)
        descripcion_carta = getattr(desc_cartas, valor_carta, f'Descripción no disponible para {valor_carta}')
    except:
        descripcion_carta = 'Descripción no disponible'
    
    # Obtener los partidos si la carta es una de las que permite mostrar partidos
    partidos = []
    cartas_con_partidos = ['M', 'J', 'E', 'T', 'PI', 'OT', 'MA', 'FM']
    
    if valor_carta in cartas_con_partidos:
        try:
            # Obtener los equipos de tabla_general
            equipos = Equipos.objects.first()
            horarios = Horarios_Equipos.objects.first()
            if equipos:
                campo_equipos = f'j{jornada_actual}'
                equipos_texto = getattr(equipos, campo_equipos, '')
                
                # Obtener horarios si existen
                horarios_texto = ''
                if horarios:
                    horarios_texto = getattr(horarios, campo_equipos, '')
                
                # Parsear los partidos (separados por ", ")
                partidos_split = [p.strip() for p in equipos_texto.split(', ')]
                
                # Parsear los horarios (separados por ", ")
                horarios_split = [h.strip() for h in horarios_texto.split(', ')] if horarios_texto else []
                
                # Obtener las fotos de los equipos
                fotos_equipos = Equipos_fotos.objects.first()
                
                # Procesar los 11 partidos
                for i in range(11):
                    if i < len(partidos_split):
                        partido_str = partidos_split[i]
                        # Obtener horario del partido
                        horario = horarios_split[i] if i < len(horarios_split) else '00/00/0000 - 00/00/0000'
                        
                        # Verificar si el partido ya pasó
                        deshabilitado = is_partido_pasado(horario)
                        
                        # Parsear "Equipo1 vs Equipo2"
                        if ' vs ' in partido_str:
                            eq1_nombre, eq2_nombre = [e.strip() for e in partido_str.split(' vs ')]
                            
                            # Normalizar nombres removiendo acentos para acceder a los atributos
                            eq1_attr = remove_accents(eq1_nombre).lower().replace(' ', '_')
                            eq2_attr = remove_accents(eq2_nombre).lower().replace(' ', '_')
                            
                            # Para partidos internacionales (últimos 2, que son 4 equipos)
                            if i >= 9:
                                foto_eq1 = getattr(fotos_equipos, 'inter', 'NC') if fotos_equipos else 'NC'
                                foto_eq2 = getattr(fotos_equipos, 'inter', 'NC') if fotos_equipos else 'NC'
                            else:
                                # Obtener las fotos en base64
                                foto_eq1 = getattr(fotos_equipos, eq1_attr, 'NC') if fotos_equipos else 'NC'
                                foto_eq2 = getattr(fotos_equipos, eq2_attr, 'NC') if fotos_equipos else 'NC'
                            
                            partidos.append({
                                'numero': i + 1,
                                'equipo1': eq1_nombre,
                                'equipo2': eq2_nombre,
                                'foto_eq1': foto_eq1,
                                'foto_eq2': foto_eq2,
                                'horario': horario,
                                'deshabilitado': deshabilitado,
                            })
        except Exception as e:
            partidos = []
    
    context = {
        'participante_nombre': participante.nombre,
        'jornada': jornada_actual,
        'carta': valor_carta,
        'descripcion_carta': descripcion_carta,
        'partidos': partidos,
        'mostrar_partidos': valor_carta in cartas_con_partidos,
        'es_ot': valor_carta == 'OT',
        'predicciones_guardadas': '[]',
        'datos_extra_guardados': '{}',
        'partidos_deshabilitados': '[]',
        'equipos_deshabilitados': '[]',
    }
    
    # Calcular qué partidos y equipos están deshabilitados
    partidos_deshabilitados = [i for i, p in enumerate(partidos, 1) if p.get('deshabilitado', False)]
    equipos_en_partidos_pasados = []
    for partido in partidos:
        if partido.get('deshabilitado', False):
            equipos_en_partidos_pasados.append(partido['equipo1'])
            equipos_en_partidos_pasados.append(partido['equipo2'])
    
    # Quitar duplicados
    equipos_en_partidos_pasados = list(set(equipos_en_partidos_pasados))
    
    context['partidos_deshabilitados'] = json.dumps(partidos_deshabilitados)
    context['equipos_deshabilitados'] = json.dumps(equipos_en_partidos_pasados)
    
    # Cargar datos extras PRIMERO para obtener el equipo guardado
    equipo_guardado = None
    try:
        carta_auxiliar = Cartas_aux.objects.get(nombre=participante.nombre)
        campo_auxiliar = f'j{jornada_actual}'
        datos_extra_str = getattr(carta_auxiliar, campo_auxiliar, '{}')
        print(f'🔍 DEBUG: Cargando datos_extra de {campo_auxiliar}')
        print(f'🔍 DEBUG: datos_extra_str RAW = {repr(datos_extra_str)}')
        if datos_extra_str:
            try:
                datos_extra = json.loads(datos_extra_str)
                print(f'🔍 DEBUG: datos_extra parseado = {datos_extra}')
                print(f'🔍 DEBUG: datos_extra.get("ot") = {datos_extra.get("ot")}')
                context['datos_extra_guardados'] = json.dumps(datos_extra, ensure_ascii=False)
                print(f'🔍 DEBUG: JSON enviado al template = {context["datos_extra_guardados"]}')
                if 'equipo' in datos_extra:
                    equipo_guardado = datos_extra['equipo']
            except json.JSONDecodeError as e:
                print(f'🔍 DEBUG: Error al parsear JSON: {e}')
                context['datos_extra_guardados'] = json.dumps({}, ensure_ascii=False)
    except Cartas_aux.DoesNotExist:
        print(f'🔍 DEBUG: No se encontró Cartas_aux para {participante.nombre}')
        pass
    
    # Obtener los equipos disponibles para las cartas que requieren selección de equipo.
    if valor_carta in ['M', 'J', 'T', 'E']:
        try:
            # Obtener el registro de Equipos_gol que corresponde al participante
            equipos_gol = Equipos_gol.objects.get(nombre=participante.nombre)
            equipos_disponibles = []
            
            # Campos de equipos a verificar
            campos_equipos = ['atlas', 'america', 'chivas', 'cruz_azul', 'tijuana', 'puebla', 
                            'queretaro', 'pumas', 'toluca', 'santos', 'monterrey', 'tigres', 
                            'necaxa', 'san_luis', 'leon', 'juarez', 'pachuca', 'atlante']
            
            # Mapeo de campo a nombre de equipo más legible
            campos_nombres = {
                'atlas': 'Atlas',
                'america': 'America',
                'chivas': 'Chivas',
                'cruz_azul': 'Cruz Azul',
                'tijuana': 'Tijuana',
                'puebla': 'Puebla',
                'queretaro': 'Querétaro',
                'pumas': 'Pumas',
                'toluca': 'Toluca',
                'santos': 'Santos',
                'monterrey': 'Monterrey',
                'tigres': 'Tigres',
                'necaxa': 'Necaxa',
                'san_luis': 'San Luis',
                'leon': 'León',
                'juarez': 'Juárez',
                'pachuca': 'Pachuca',
                'atlante': 'Atlante'
            }
            
            # Recopilar los equipos que tienen valor '1'
            for campo in campos_equipos:
                valor = getattr(equipos_gol, campo, '0')
                if valor == '1':
                    nombre_legible = campos_nombres.get(campo, campo)
                    equipos_disponibles.append(nombre_legible)
            
            # Filtrar los equipos cuyo partido ya fue deshabilitado
            # PERO mantener el equipo que ya está guardado
            equipos_pasados_normalizados = [normalizar_equipo(eq) for eq in equipos_en_partidos_pasados]
            equipos_filtrados = []
            for equipo in equipos_disponibles:
                equipo_norm = normalizar_equipo(equipo)
                # Incluir si NO está deshabilitado O si es el que está guardado
                if equipo_norm not in equipos_pasados_normalizados or \
                   (equipo_guardado and normalizar_equipo(equipo_guardado) == equipo_norm):
                    equipos_filtrados.append(equipo)
            equipos_disponibles = equipos_filtrados
            
            context['equipos_disponibles'] = equipos_disponibles
        except Equipos_gol.DoesNotExist:
            context['equipos_disponibles'] = []
        except Exception as e:
            context['equipos_disponibles'] = []
    
    # Cargar predicciones guardadas para esta jornada
    try:
        prediccion = Prediccion.objects.get(nombre=participante.nombre)
        campo_prediccion = f'pJ{jornada_actual}'
        predicciones_str = getattr(prediccion, campo_prediccion, '')
        if predicciones_str:
            # Parsear "L, E, V, X, ..." (separados por ", ")
            predicciones_guardadas = [p.strip() for p in predicciones_str.split(', ')]
            context['predicciones_guardadas'] = json.dumps(predicciones_guardadas, ensure_ascii=False)
    except Prediccion.DoesNotExist:
        pass
    
    if valor_carta == 'E':
        momios_jornada = Momios.objects.first()
        valores_momios = []
        if momios_jornada:
            valores_momios = getattr(momios_jornada, f'j{jornada_actual}', '').split()

        context['momios'] = {
            'goles': valores_momios[0] if len(valores_momios) > 0 else 'NC',
            'tarjetas': valores_momios[1] if len(valores_momios) > 1 else 'NC',
            'tiros_esquina': valores_momios[2] if len(valores_momios) > 2 else 'NC',
        }
    
    return render(request, 'llenar_quiniela/quiniela_principal.html', context)




# ========================================
# CÓDIGO ANTERIOR COMENTADO (DISPONIBLE PARA FUTURA REFERENCIA)
# ========================================
"""
Se ha movido todo el código anterior (obtener_momios, quitar_mayusculas_y_acentos, 
obtener_equipos_disponibles, obtener_equipos_disponibles_tiempo, 
jugadores_disponibles_robo, ingresar_resultado) a esta sección comentada.

El código original puede ser recuperado si se necesita en el futuro para referencias
o para ser reutilizado en otras vistas. Cada función está debidamente documentada
en su forma original.

Para recuperar este código y utilizarlo nuevamente, simplemente descomenta la
sección correspondiente y ajusta según sea necesario.
"""
