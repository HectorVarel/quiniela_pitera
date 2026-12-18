"""
Captura automáticamente las pantallas necesarias para el manual de usuario de la
Quiniela Pitera, usando un participante de prueba (Diego) y la jornada 1.

A diferencia de la primera versión, aquí las capturas de "Llenar Quiniela" se
recortan por secciones (encabezado de carta, un partido de ejemplo, sección extra)
en vez de capturar la página completa, para que las imágenes queden compactas y
legibles dentro del manual de Word.

Requiere que el servidor de desarrollo esté corriendo en http://localhost:8000
y que ya se haya ejecutado demo_manual_setup.py.

Uso:
    python demo_manual_capturas.py
"""
import json
import os
import subprocess
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')

import django

django.setup()

from playwright.sync_api import sync_playwright

BASE_URL = 'http://localhost:8000'
CORREO_PRUEBA = 'prueba.manual.demo@example.com'
NOMBRE_PRUEBA = 'Diego'
CARPETA = 'manual_capturas'

os.makedirs(CARPETA, exist_ok=True)


def ruta(nombre):
    return os.path.join(CARPETA, nombre)


def set_carta(tipo):
    # Se ejecuta en un proceso aparte: Playwright (sync) marca el hilo actual como
    # async-unsafe para Django, así que el ORM no puede usarse en este mismo proceso.
    codigo = (
        "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings'); "
        "django.setup(); from tabla_general.models import Cartas, Cartas_aux; "
        f"Cartas.objects.filter(nombre='{NOMBRE_PRUEBA}').update(j1='{tipo}'); "
        f"Cartas_aux.objects.filter(nombre='{NOMBRE_PRUEBA}').update(j1='NA')"
    )
    subprocess.run([sys.executable, '-c', codigo], check=True)


def clip_de(page, locators, padding=14):
    """Calcula un recorte (clip) que envuelve uno o varios locators con un margen."""
    cajas = []
    for loc in locators:
        if loc.count() > 0:
            caja = loc.first.bounding_box()
            if caja:
                cajas.append(caja)
    if not cajas:
        return None
    x0 = max(min(c['x'] for c in cajas) - padding, 0)
    y0 = max(min(c['y'] for c in cajas) - padding, 0)
    x1 = max(c['x'] + c['width'] for c in cajas) + padding
    y1 = max(c['y'] + c['height'] for c in cajas) + padding
    return {'x': x0, 'y': y0, 'width': x1 - x0, 'height': y1 - y0}


def capturar_recorte(page, nombre_archivo, locators):
    # Nos aseguramos de que el último elemento (el más abajo en la página) esté
    # visible en el viewport antes de medir, para que las coordenadas del clip
    # coincidan con lo que realmente se va a capturar.
    if locators:
        locators[-1].first.scroll_into_view_if_needed()
    clip = clip_de(page, locators)
    if clip:
        page.screenshot(path=ruta(nombre_archivo), clip=clip)
    else:
        print(f'  (!) No se encontró el recorte para {nombre_archivo}')


def main():
    mensajes_confirmacion = {}

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        page = navegador.new_page(viewport={'width': 1280, 'height': 900})

        # --- 1. Inicio (solo lo visible, sin hacer scroll) ---
        page.goto(f'{BASE_URL}/', wait_until='networkidle')
        page.screenshot(path=ruta('01_inicio.png'))

        # --- 2. Tabla General ---
        page.goto(f'{BASE_URL}/tabla_general/', wait_until='networkidle')
        page.screenshot(path=ruta('02_tabla_general.png'), full_page=True)

        # --- 3. Jornadas (resultados generales) ---
        page.goto(f'{BASE_URL}/jornadas/', wait_until='networkidle')
        page.screenshot(path=ruta('03_jornadas_general.png'), full_page=True)

        # --- 4. Jornadas (resultado individual) ---
        try:
            enlace_jugador = page.locator('a').filter(has_text=NOMBRE_PRUEBA).first
            if enlace_jugador.count() > 0:
                enlace_jugador.click()
                page.wait_for_load_state('networkidle')
                page.screenshot(path=ruta('04_jornadas_individual.png'), full_page=True)
        except Exception as e:
            print('No se pudo capturar resultado individual:', e)

        # --- 5. Pantalla de login/registro ---
        page.goto(f'{BASE_URL}/llenar_quiniela/', wait_until='networkidle')
        page.screenshot(path=ruta('05_login_registro.png'), full_page=True)

        # --- 6. Registro con correo de prueba ---
        page.click('#register-tab')
        page.fill('#register-email', CORREO_PRUEBA)
        page.screenshot(path=ruta('06_registro_correo_capturado.png'), full_page=True)
        page.locator('#register form button[type="submit"]').click()
        page.wait_for_load_state('networkidle')

        page.screenshot(path=ruta('07_seleccionar_participante.png'), full_page=True)

        # --- 7. Seleccionar participante de prueba ---
        page.locator(f'label:has-text("{NOMBRE_PRUEBA}")').first.click()
        page.locator('button.btn-continue').click()
        page.wait_for_load_state('networkidle')
        page.screenshot(path=ruta('08_registro_exitoso.png'), full_page=True)

        # --- 8. Continuar a la quiniela ---
        continuar = page.locator('a', has_text='Ir a Quiniela')
        if continuar.count() > 0:
            continuar.first.click()
            page.wait_for_load_state('networkidle')

        # --- 9. Logout y login de nuevo, para capturar el flujo de inicio de sesión ---
        page.goto(f'{BASE_URL}/llenar_quiniela/logout/', wait_until='networkidle')
        page.goto(f'{BASE_URL}/llenar_quiniela/', wait_until='networkidle')
        page.fill('#login-email', CORREO_PRUEBA)
        page.screenshot(path=ruta('09_login_correo_capturado.png'), full_page=True)
        page.locator('#login form button[type="submit"]').click()
        page.wait_for_load_state('networkidle')
        page.screenshot(path=ruta('10_quiniela_principal_sesion.png'), full_page=True)

        # --- 10. Capturas recortadas por cada tipo de carta ---
        # Para cada carta: encabezado "Tu Carta", un partido de ejemplo y,
        # si aplica, la sección extra específica de esa carta.
        secciones_extra = {
            'M': ['.equipos-gol-section'],
            'J': ['.equipos-gol-section', '.jugadores-section'],
            'T': ['.tiempo-section'],
            'E': ['.momios-section'],
        }

        cartas_a_mostrar = ['FM', 'MA', 'OT', 'M', 'J', 'T', 'E', 'PI']
        for tipo in cartas_a_mostrar:
            set_carta(tipo)
            page.goto(f'{BASE_URL}/llenar_quiniela/quiniela/', wait_until='networkidle')

            # Encabezado con el nombre y la descripción de la carta
            capturar_recorte(page, f'11_{tipo}_a_carta.png', [page.locator('.carta-section')])

            # Partido de ejemplo: para PI se usa el partido 10 (tiene el combo de apuesta)
            indice_partido = 9 if tipo == 'PI' else 0
            capturar_recorte(
                page, f'11_{tipo}_b_partido.png',
                [page.locator('.partido-card').nth(indice_partido)]
            )

            # Sección extra propia de la carta (si aplica)
            if tipo in secciones_extra:
                selectores = [page.locator(sel) for sel in secciones_extra[tipo]]
                capturar_recorte(page, f'11_{tipo}_c_extra.png', selectores)

        # --- 11. Ejemplo de llenado completo (carta FM, normal) ---
        set_carta('FM')
        page.goto(f'{BASE_URL}/llenar_quiniela/quiniela/', wait_until='networkidle')
        opciones = ['local', 'empate', 'visita']
        for i in range(1, 10):
            valor = opciones[i % 3]
            page.locator(f'label[for="{valor}_{i}"]').click()

        # Recorte de los primeros 4 partidos ya seleccionados (2 filas x 2 columnas)
        capturar_recorte(page, '12_carta_FM_llenada.png', [
            page.locator('.partido-card').nth(0),
            page.locator('.partido-card').nth(3),
        ])

        # Capturar el mensaje de confirmación (es un alert() nativo del navegador)
        def on_dialog(dialog):
            mensajes_confirmacion['fm'] = dialog.message
            dialog.accept()

        page.on('dialog', on_dialog)
        boton_guardar = page.locator('button.btn-enviar-prediccion')
        if boton_guardar.count() > 0:
            boton_guardar.first.click()
            page.wait_for_timeout(1500)

        navegador.close()

    with open(ruta('mensajes_confirmacion.json'), 'w', encoding='utf-8') as f:
        json.dump(mensajes_confirmacion, f, ensure_ascii=False, indent=2)

    print('Capturas guardadas en la carpeta', CARPETA)


if __name__ == '__main__':
    main()
