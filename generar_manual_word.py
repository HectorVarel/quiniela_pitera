"""
Genera el manual de usuario (Word) de la Quiniela Pitera a partir de las capturas
guardadas en manual_capturas/.

Uso:
    python generar_manual_word.py
"""
import json
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

CARPETA_IMG = 'manual_capturas'
SALIDA = 'Manual_de_Usuario_Quiniela_Pitera.docx'

VERDE = RGBColor(0x0B, 0x3D, 0x2E)

with open(os.path.join(CARPETA_IMG, 'mensajes_confirmacion.json'), encoding='utf-8') as f:
    MENSAJES_CONFIRMACION = json.load(f)


def img(nombre):
    return os.path.join(CARPETA_IMG, nombre)


def dimensiones(nombre, max_ancho_cm, max_alto_cm):
    """Calcula ancho/alto en cm que preservan el aspecto real de la imagen."""
    ruta = img(nombre)
    if not os.path.exists(ruta):
        return None
    with Image.open(ruta) as im:
        w_px, h_px = im.size
    aspecto = h_px / w_px
    ancho = max_ancho_cm
    alto = ancho * aspecto
    if alto > max_alto_cm:
        alto = max_alto_cm
        ancho = alto / aspecto
    return ancho, alto


def titulo(doc, texto, nivel=1):
    h = doc.add_heading(texto, level=nivel)
    for run in h.runs:
        run.font.color.rgb = VERDE
    h.paragraph_format.keep_with_next = True
    h.paragraph_format.space_before = Pt(14)
    return h


def parrafo(doc, texto, negrita=False, tamano=11):
    p = doc.add_paragraph()
    run = p.add_run(texto)
    run.bold = negrita
    run.font.size = Pt(tamano)
    return p


def lista(doc, items):
    for item in items:
        doc.add_paragraph(item, style='List Bullet')


def numerada(doc, items):
    for item in items:
        doc.add_paragraph(item, style='List Number')


def pie_imagen(doc_o_celda, texto):
    p = doc_o_celda.add_paragraph()
    run = p.add_run(texto)
    run.italic = True
    run.font.size = Pt(9)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def imagen(doc, nombre, max_ancho_cm=13, max_alto_cm=13, pie=None):
    dims = dimensiones(nombre, max_ancho_cm, max_alto_cm)
    if not dims:
        return
    ancho, _ = dims
    doc.add_picture(img(nombre), width=Cm(ancho))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if pie:
        pie_imagen(doc, pie)


def quitar_bordes_tabla(tabla):
    tbl_pr = tabla._tbl.tblPr
    borders = tbl_pr.makeelement(qn('w:tblBorders'), {})
    for borde in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = borders.makeelement(qn(f'w:{borde}'), {qn('w:val'): 'none'})
        borders.append(el)
    tbl_pr.append(borders)


def imagenes_lado_a_lado(doc, items):
    """items: lista de (nombre_archivo, pie, max_ancho_cm, max_alto_cm)."""
    items = [it for it in items if os.path.exists(img(it[0]))]
    if not items:
        return
    tabla = doc.add_table(rows=1, cols=len(items))
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    quitar_bordes_tabla(tabla)
    for celda, (nombre, pie, max_ancho, max_alto) in zip(tabla.rows[0].cells, items):
        dims = dimensiones(nombre, max_ancho, max_alto)
        if not dims:
            continue
        ancho, _ = dims
        p = celda.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(img(nombre), width=Cm(ancho))
        if pie:
            pie_imagen(celda, pie)


def main():
    doc = Document()

    # Estilo base
    estilo = doc.styles['Normal']
    estilo.font.name = 'Calibri'
    estilo.font.size = Pt(11)

    # ---------- Portada ----------
    t = doc.add_heading('Manual de Usuario', level=0)
    for run in t.runs:
        run.font.color.rgb = VERDE
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Quiniela Pitera 13.0')
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = VERDE
    doc.add_paragraph()
    parrafo(doc, 'Este manual explica cómo usar la aplicación web de la Quiniela Pitera: sus cuatro '
                 'secciones principales (Inicio, Jornadas, Llenar Quiniela y Tabla General) y, en especial, '
                 'el proceso completo de registro, inicio de sesión y llenado de predicciones según el tipo '
                 'de carta asignada a cada jornada.')
    doc.add_page_break()

    # ---------- Índice simple ----------
    titulo(doc, 'Contenido', 1)
    lista(doc, [
        '1. Pestaña Inicio',
        '2. Pestaña Tabla General',
        '3. Pestaña Jornadas',
        '4. Pestaña Llenar Quiniela',
        '   4.1 Registro de un nuevo participante',
        '   4.2 Inicio de sesión',
        '   4.3 Cómo llenar la quiniela según cada tipo de carta',
        '   4.4 Guardar la predicción',
        '5. Reglamento general de la quiniela',
        '   5.1 Cantidad de cartas por temporada',
        '   5.2 Regla de equipos',
        '   5.3 Criterio de desempate',
        '   5.4 Reparto de premios',
    ])
    doc.add_page_break()

    # ======================================================================
    # 1. INICIO
    # ======================================================================
    titulo(doc, '1. Pestaña Inicio', 1)
    parrafo(doc, 'Es la página principal de la aplicación. Aquí se muestra, sin necesidad de iniciar '
                 'sesión, un resumen general de la quiniela:')
    lista(doc, [
        'El histórico de títulos: cuántas temporadas ha ganado cada jugador a lo largo de la historia '
        'de la quiniela.',
        'El ranking general de la temporada actual, con la posición de cada participante.',
        'Un control de paginación (flechas) para navegar entre distintas quinielas/temporadas anteriores.',
    ])
    imagen(doc, '01_inicio.png', max_ancho_cm=13, max_alto_cm=16, pie='Pantalla de Inicio con el histórico de títulos y el ranking general.')

    # ======================================================================
    # 2. TABLA GENERAL
    # ======================================================================
    titulo(doc, '2. Pestaña Tabla General', 1)
    parrafo(doc, 'Muestra la tabla de posiciones acumulada de la temporada actual: los puntos totales '
                 'de cada participante jornada a jornada. Es una vista de solo consulta, no requiere ninguna '
                 'acción del usuario, simplemente se navega a la pestaña para revisar el standing general.')
    imagen(doc, '02_tabla_general.png', max_ancho_cm=14, max_alto_cm=16, pie='Pantalla de Tabla General.')

    # ======================================================================
    # 3. JORNADAS
    # ======================================================================
    titulo(doc, '3. Pestaña Jornadas', 1)
    parrafo(doc, 'En esta sección se consultan los resultados de cada jornada ya jugada. En la parte '
                 'superior hay un selector para elegir el número de jornada (1 a 17) y dos botones de '
                 'vista: "General" y "Detalle".')

    titulo(doc, '3.1 Vista General', 2)
    parrafo(doc, 'Muestra, para la jornada seleccionada, a todos los participantes agrupados en '
                 'categorías (por ejemplo "Tremendos cracks", "Mediocres", etc. según su desempeño), junto '
                 'con la carta que tenían asignada esa jornada y los puntos obtenidos.')
    imagen(doc, '03_jornadas_general.png', max_ancho_cm=14, max_alto_cm=17, pie='Vista General de resultados por jornada.')

    titulo(doc, '3.2 Vista Detalle (individual)', 2)
    parrafo(doc, 'Permite revisar, participante por participante (usando las flechas "‹" y "›" para '
                 'avanzar o retroceder), su carta asignada, los puntos obtenidos y el detalle de sus '
                 'predicciones para esa jornada.')
    imagen(doc, '04_jornadas_individual.png', max_ancho_cm=13, max_alto_cm=16, pie='Vista Detalle: resultado individual de un participante.')

    # ======================================================================
    # 4. LLENAR QUINIELA
    # ======================================================================
    doc.add_page_break()
    titulo(doc, '4. Pestaña Llenar Quiniela', 1)
    parrafo(doc, 'Esta es la sección con la que más interactúan los participantes: aquí se registran, '
                 'inician sesión y llenan sus predicciones de cada jornada. A continuación se muestra el '
                 'proceso completo paso a paso, usando un participante de prueba llamado "Diego".')

    # ---------------- 4.1 Registro ----------------
    titulo(doc, '4.1 Registro de un nuevo participante', 2)
    numerada(doc, [
        'Entra a la pestaña "Llenar Quiniela". Se muestra una pantalla con dos pestañas: '
        '"Iniciar Sesión" y "Registrarse".',
    ])
    imagen(doc, '05_login_registro.png', max_ancho_cm=13, max_alto_cm=15, pie='Pantalla inicial de Login / Registro.')

    numerada(doc, [
        'Haz clic en la pestaña "Registrarse" y escribe tu correo electrónico. Este correo será tu '
        'usuario para entrar en jornadas futuras.',
    ])
    imagen(doc, '06_registro_correo_capturado.png', max_ancho_cm=13, max_alto_cm=15, pie='Formulario de registro con el correo capturado.')

    numerada(doc, [
        'Al enviar el formulario, el sistema te muestra la lista de participantes aún disponibles '
        '(los que no han sido tomados por otra persona en esta jornada). Selecciona tu nombre y presiona '
        '"Continuar".',
    ])
    imagen(doc, '07_seleccionar_participante.png', max_ancho_cm=13, max_alto_cm=16, pie='Selección del nombre de participante.')

    numerada(doc, [
        'Si tu correo ya estaba registrado previamente con un nombre asignado, el sistema te lo indicará '
        'directamente en lugar de pedirte elegir uno nuevo (pantalla "Correo ya registrado").',
        'Una vez seleccionado el nombre, se confirma el registro exitoso y puedes ir directo a la '
        'quiniela con el botón "Ir a Quiniela".',
    ])
    imagen(doc, '08_registro_exitoso.png', max_ancho_cm=13, max_alto_cm=15, pie='Confirmación de registro exitoso.')

    # ---------------- 4.2 Login ----------------
    titulo(doc, '4.2 Inicio de sesión', 2)
    parrafo(doc, 'Si ya te registraste anteriormente, solo necesitas volver a la pestaña "Llenar Quiniela" '
                 'y usar la pestaña "Iniciar Sesión" (es la que aparece activa por defecto), escribiendo el '
                 'mismo correo con el que te registraste.')
    imagen(doc, '09_login_correo_capturado.png', max_ancho_cm=13, max_alto_cm=15, pie='Formulario de inicio de sesión con el correo capturado.')
    parrafo(doc, 'Al iniciar sesión correctamente, se te lleva directo a la pantalla de tu quiniela de la '
                 'jornada activa, mostrando tu nombre, tu carta asignada y los partidos a predecir.')
    imagen(doc, '10_quiniela_principal_sesion.png', max_ancho_cm=13, max_alto_cm=15, pie='Pantalla principal de la quiniela tras iniciar sesión.')
    parrafo(doc, 'Al final de la página siempre hay un botón rojo "Cambiar usuario", que cierra la sesión '
                 'actual para que otra persona pueda iniciar sesión con su propio correo desde el mismo '
                 'dispositivo.')

    # ---------------- 4.3 Cartas ----------------
    doc.add_page_break()
    titulo(doc, '4.3 Cómo llenar la quiniela según cada tipo de carta', 2)
    parrafo(doc, 'Cada jornada, a cada participante se le asigna una "carta" (comodín) que cambia la '
                 'forma de llenar la quiniela. El nombre de la carta y su descripción siempre aparecen en '
                 'la parte superior de la pantalla, en el recuadro "Tu Carta":')
    imagen(doc, '11_FM_a_carta.png', max_ancho_cm=11, max_alto_cm=6,
           pie='Recuadro "Tu Carta": aquí se muestra el nombre y la explicación de la carta asignada.')
    parrafo(doc, 'A continuación se explica cada una de las cartas que modifican la forma de llenado, '
                 'junto con una captura de su formulario correspondiente.')

    cartas_info = [
        ('FM — Falla Masiva', 'FM',
         'Llena tu quiniela normal (una sola opción Local, Empate o Visita por partido). En el transcurso '
         'de la jornada, todos los partidos que sean atinados por 2 o menos participantes serán corregidos '
         'a tu favor para hacer más puntos, con un límite de 3 juegos corregidos por semana.'),
        ('MA — Marcador', 'MA',
         'En lugar de botones L/E/V, para cada partido se capturan los goles exactos de cada equipo '
         'usando los botones "+" y "-". Si aciertas el resultado (quién gana) obtienes el punto normal, '
         'y si además aciertas el marcador exacto, obtienes un punto extra por ese partido. No hay límite '
         'de puntos extra, por lo que se puede llegar hasta un +11 si se aciertan los 11 marcadores.'),
        ('OT — Opción Triple', 'OT',
         'Se llena igual que la carta normal (L/E/V en cada partido), pero adicionalmente se puede marcar '
         'la casilla "OT" en los partidos "asegurados" de los 11. En esos partidos se considera acierto '
         'sin importar cuál de las 3 opciones resulte ganadora. Según el reglamento, no se pueden usar más '
         'casillas OT de las permitidas en la jornada.'),
        ('M — Multiplicador', 'M',
         'Se llena la quiniela de forma normal y, además, se elige un equipo de una lista desplegable '
         '("Selecciona equipo"). Si tu predicción de ese equipo resulta acertada, ganas 2 puntos extra. '
         'Para esta carta aplica la Regla de equipos (ver sección 5.2).'),
        ('J — Jugador Gol', 'J',
         'Se llena la quiniela de forma normal. Adicionalmente, se elige un equipo disponible en el '
         'combo y se escriben los nombres de 2 jugadores de ese equipo, apostando a que ellos anotarán '
         'gol: si atinas a 1 jugador son +2 puntos, si atinas a los 2 jugadores son +3 puntos. Para esta '
         'carta aplica la Regla de equipos (ver sección 5.2).'),
        ('T — Tiempo', 'T',
         'Se llena la quiniela de forma normal. Además, se capturan dos valores numéricos, "Inicio" y '
         '"Fin", que definen un rango de minutos (5, 15, 30 o 45 minutos) en el que se apuesta a que un '
         'equipo elegido anotará un gol; el rango se mide con una tolerancia de más/menos 30 segundos. '
         'Para esta carta aplica la Regla de equipos (ver sección 5.2).'),
        ('E — Estadística', 'E',
         'Se llena la quiniela de forma normal. En la sección "Momios" se elige, para Goles, Tarjetas y '
         'Tiros de esquina, si el partido terminará por arriba o por abajo del momio mostrado (los momios '
         'de cada jornada están predefinidos desde el inicio de temporada). Cada acierto en estas '
         'categorías suma un punto extra. Para esta carta aplica la Regla de equipos (ver sección 5.2).'),
        ('PI — Partido Internacional', 'PI',
         'Se llena la quiniela de forma normal en los primeros 9 partidos (Liga MX). En los 2 partidos '
         'internacionales (10 y 11) aparece además un combo "Apostar puntos", donde se elige cuántos '
         'puntos (1 a 5) se arriesgan a esa predicción: si se acierta se ganan esos puntos, si se falla '
         'se pierden. Estos partidos se eligen buscando que no sea tan fácil saber el resultado.'),
    ]

    for encabezado, codigo, descripcion in cartas_info:
        titulo(doc, encabezado, 3)
        parrafo(doc, descripcion)

        imagenes = [(f'11_{codigo}_b_partido.png', 'Partido de ejemplo', 6.5, 7)]
        extra_existe = os.path.exists(img(f'11_{codigo}_c_extra.png'))
        if extra_existe:
            imagenes.append((f'11_{codigo}_c_extra.png', 'Sección propia de esta carta', 8, 7))
        imagenes_lado_a_lado(doc, imagenes)
        doc.add_paragraph()

    parrafo(doc, 'Existen otras cartas que no cambian el formulario visual y se gestionan de forma manual '
                 'con el administrador de la quiniela (por ejemplo DQ - Doble Quiniela, IQ - Robo de Puntos, '
                 'OD - Opción Doble, RC - Ruleta, CM - Cambio de Marcador, NC - Sin carta asignada). En esos '
                 'casos, la quiniela se llena de manera normal, seleccionando Local, Empate o Visita en cada '
                 'uno de los 11 partidos.')

    # ---------------- Guardar y enviar ----------------
    titulo(doc, '4.4 Guardar la predicción', 2)
    parrafo(doc, 'Sin importar la carta que tengas, una vez llenados todos los campos requeridos, se '
                 'presiona el botón verde "Actualizar Predicción" al final del formulario para enviar los '
                 'datos al servidor.')
    imagen(doc, '12_carta_FM_llenada.png', max_ancho_cm=12, max_alto_cm=10,
           pie='Ejemplo de quiniela (carta FM) ya llenada, antes de guardar.')
    parrafo(doc, 'Al presionar el botón, la aplicación guarda la predicción y muestra un mensaje de '
                 'confirmación como el siguiente:')
    cita = doc.add_paragraph()
    cita.paragraph_format.left_indent = Cm(1)
    run_cita = cita.add_run(MENSAJES_CONFIRMACION.get('fm', 'Predicción guardada correctamente.'))
    run_cita.italic = True
    run_cita.font.color.rgb = VERDE
    parrafo(doc, 'Las predicciones pueden actualizarse las veces que sea necesario mientras el partido '
                 'correspondiente no haya comenzado; una vez iniciado el partido, esa predicción queda '
                 'bloqueada y ya no se puede modificar.')

    # ======================================================================
    # 5. REGLAMENTO GENERAL
    # ======================================================================
    doc.add_page_break()
    titulo(doc, '5. Reglamento general de la quiniela', 1)
    parrafo(doc, 'Este reglamento aplica a partir del 27 de octubre de 2026, es decir, desde la Quiniela '
                 'Pitera 14.0. Complementa lo explicado en la sección 4.3 sobre cada carta.')

    titulo(doc, '5.1 Cantidad de cartas por temporada', 2)
    parrafo(doc, 'Todos los participantes cuentan con las mismas 17 cartas repartidas a lo largo de la '
                 'temporada (una por jornada):')
    lista(doc, [
        '2 Falla Masiva (FM)',
        '2 Opción Triple (OT)',
        '3 Marcador (MA)',
        '2 Multiplicador (M)',
        '2 Partido Internacional (PI)',
        '2 Jugador (J)',
        '2 Tiempo (T)',
        '2 Estadísticas (E)',
    ])

    titulo(doc, '5.2 Regla de equipos', 2)
    parrafo(doc, 'Las cartas Multiplicador (M), Tiempo (T), Jugador (J) y Estadística (E) requieren elegir '
                 'un equipo de los 18 disponibles en la liga. La Regla de equipos indica que, una vez que '
                 'usaste un equipo en cualquiera de estas 4 cartas, ya no podrás volver a elegir ese mismo '
                 'equipo en ninguna de esas 4 cartas durante el resto de la temporada. Esto evita que '
                 'siempre se elijan los mismos equipos "seguros".')

    titulo(doc, '5.3 Criterio de desempate', 2)
    parrafo(doc, 'Si al final de la temporada dos o más personas quedan empatadas en puntos, gana quien '
                 'tenga menos puntos extra acumulados por las cartas MA, M, J, T, E y PI. El máximo de '
                 'puntos extra posibles por persona en la temporada es:')
    lista(doc, [
        '33 puntos extra por las 3 cartas de MA (Marcador)',
        '4 puntos extra por las 2 cartas de M (Multiplicador)',
        '6 puntos extra por las 2 cartas de J (Jugador)',
        '10 puntos extra por las 2 cartas de T (Tiempo)',
        '6 puntos extra por las 2 cartas de E (Estadística)',
        '10 puntos extra por las 2 cartas de PI (Partido Internacional)',
    ])
    parrafo(doc, 'En total, cada jugador puede acumular entre 0 y 69 puntos extra por estas cartas. Si '
                 'después de aplicar este criterio sigue habiendo empate, ambos jugadores comparten el '
                 'lugar.')

    titulo(doc, '5.4 Reparto de premios', 2)
    parrafo(doc, 'Entre los 20 participantes se junta un total de $4,000 pesos, que se reparten entre los '
                 '5 primeros lugares de la tabla general:')
    lista(doc, [
        '1er lugar: $1,700',
        '2do lugar: $1,000',
        '3er lugar: $600',
        '4to lugar: $450',
        '5to lugar: $250',
    ])
    parrafo(doc, 'La premiación está sujeta a cambios si hay participantes morosos que no cubran su '
                 'cuota de la quiniela.')

    doc.save(SALIDA)
    print(f'Manual generado: {SALIDA}')


if __name__ == '__main__':
    main()
