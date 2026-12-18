import base64
from io import BytesIO
import os
import unicodedata
from pathlib import Path

import django
from PIL import Image, ImageOps

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'quiniela.settings')
django.setup()

from tabla_general.models import Fotos_jugadores


FOTOS_FOLDER = Path(r'C:\Users\varel\Pictures\Lugares_quinielas\Q10_0\jugadores')
EXTENSIONES_VALIDAS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
CAMPOS_JUGADORES = {
    'felix', 'victor', 'manuel', 'leo', 'juan_luis', 'omar', 'hector',
    'horacio', 'fernando', 'bryan', 'jorge', 'rafa', 'erick', 'miguel',
    'alfonso', 'saem', 'brian', 'diego', 'josue', 'angel', 'jose', 'arturo',
}
ALIAS_ARCHIVOS = {
    'hora': 'horacio',
}
MAXIMO_LADO_IMAGEN = 320
CALIDAD_WEBP = 82


def normalizar_nombre(nombre):
    """Normaliza mayusculas, acentos, espacios y guiones bajos."""
    sin_acentos = unicodedata.normalize('NFD', nombre)
    sin_acentos = ''.join(caracter for caracter in sin_acentos if unicodedata.category(caracter) != 'Mn')
    return sin_acentos.lower().replace('-', '_').replace(' ', '_')


def imagen_a_base64(ruta_imagen):
    with Image.open(ruta_imagen) as imagen:
        imagen = ImageOps.exif_transpose(imagen)
        imagen = imagen.convert('RGB')
        imagen.thumbnail((MAXIMO_LADO_IMAGEN, MAXIMO_LADO_IMAGEN), Image.Resampling.LANCZOS)

        contenido = BytesIO()
        imagen.save(contenido, format='WEBP', quality=CALIDAD_WEBP, method=6)
        return base64.b64encode(contenido.getvalue()).decode('ascii'), imagen.size


def cargar_fotos_jugadores():
    if not FOTOS_FOLDER.is_dir():
        raise FileNotFoundError(f'No existe la carpeta de fotos: {FOTOS_FOLDER}')

    registro, creado = Fotos_jugadores.objects.get_or_create(pk=1)
    encontrados = set()
    ignorados = []

    for ruta_imagen in FOTOS_FOLDER.iterdir():
        if not ruta_imagen.is_file() or ruta_imagen.suffix.lower() not in EXTENSIONES_VALIDAS:
            continue

        campo = normalizar_nombre(ruta_imagen.stem)
        campo = ALIAS_ARCHIVOS.get(campo, campo)

        if campo not in CAMPOS_JUGADORES:
            ignorados.append(ruta_imagen.name)
            continue

        imagen_base64, dimensiones = imagen_a_base64(ruta_imagen)
        setattr(registro, campo, imagen_base64)
        encontrados.add(campo)
        print(f'Cargada: {ruta_imagen.name} -> {campo} ({dimensiones[0]}x{dimensiones[1]} px, WebP)')

    registro.save()

    faltantes = sorted(CAMPOS_JUGADORES - encontrados)
    print(f'Registro {"creado" if creado else "actualizado"}: {registro.pk}')
    print(f'Fotos cargadas: {len(encontrados)}')
    if faltantes:
        print(f'Campos sin foto: {", ".join(faltantes)}')
    if ignorados:
        print(f'Archivos ignorados: {", ".join(ignorados)}')


if __name__ == '__main__':
    cargar_fotos_jugadores()