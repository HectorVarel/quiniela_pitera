"""
Scrapea el calendario completo (17 jornadas) de LIGA MX desde ligamx.net
y lo guarda en un archivo de texto, marcando las jornadas que no tengan
9 partidos para completarlas manualmente.

Requiere Playwright:
    pip install playwright
    playwright install chromium

Uso:
    python scrape_jornadas_ligamx.py
"""
import re
from playwright.sync_api import sync_playwright

URL = "https://ligamx.net/cancha/partidos"
TOTAL_JORNADAS = 17
PARTIDOS_ESPERADOS = 9
ARCHIVO_SALIDA = "partidos_todas_jornadas.txt"


def extraer_partidos_jornada(page):
    """Lee las tarjetas de partidos visibles y devuelve una lista de (fecha, hora, local, visita)."""
    partidos = []
    tarjetas = page.locator("li:has(h5:text-is('Jornada 1'))").all()
    # El selector exacto de tarjeta varia; usamos un enfoque más general:
    tarjetas = page.locator("xpath=//li[.//h5[contains(text(),'Jornada')]]").all()
    for tarjeta in tarjetas:
        texto = tarjeta.inner_text()
        # Fecha tipo DD/MM
        fecha_match = re.search(r"\b(\d{2}/\d{2})\b", texto)
        hora_match = re.search(r"(\d{2}:\d{2})\s*hr", texto)
        equipos_match = re.findall(r"^[A-Za-zÁÉÍÓÚÑáéíóúñ.\s]+$", texto, re.MULTILINE)
        if not (fecha_match and hora_match):
            continue
        fecha = fecha_match.group(1)
        hora = hora_match.group(1)
        # El nombre del partido viene en el enlace "Local Visita" (une ambos nombres sin separador claro)
        enlace = tarjeta.locator("a").first
        equipos_texto = enlace.inner_text().strip()
        partidos.append((fecha, hora, equipos_texto))
    return partidos


def main():
    resultados = {}
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        pagina.goto(URL, wait_until="networkidle")

        for jornada in range(1, TOTAL_JORNADAS + 1):
            tab = pagina.locator(f"li:text-is('J-{jornada}')")
            tab.click()
            pagina.wait_for_timeout(1500)  # esperar a que cargue el contenido de la jornada

            partidos = extraer_partidos_jornada(pagina)
            resultados[jornada] = partidos
            print(f"Jornada {jornada}: {len(partidos)} partidos encontrados")

        navegador.close()

    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
        f.write("LIGA MX - APERTURA 2026\n")
        f.write("Calendario completo (17 jornadas) - extraido de ligamx.net/cancha/partidos\n\n")

        incompletas = []
        for jornada, partidos in resultados.items():
            f.write(f"JORNADA {jornada} ({len(partidos)} partidos)\n")
            for fecha, hora, equipos in partidos:
                f.write(f"{fecha} - {hora} hr | {equipos}\n")
            if len(partidos) < PARTIDOS_ESPERADOS:
                faltan = PARTIDOS_ESPERADOS - len(partidos)
                f.write(f">>> FALTAN {faltan} PARTIDO(S), agregar manualmente <<<\n")
                incompletas.append((jornada, faltan))
            f.write("\n")

        if incompletas:
            f.write("=" * 50 + "\n")
            f.write("RESUMEN DE JORNADAS INCOMPLETAS (agregar manualmente):\n")
            for jornada, faltan in incompletas:
                f.write(f"- JORNADA {jornada}: faltan {faltan} partido(s)\n")
            f.write("=" * 50 + "\n")

    print(f"\nListo. Resultado guardado en {ARCHIVO_SALIDA}")


if __name__ == "__main__":
    main()
