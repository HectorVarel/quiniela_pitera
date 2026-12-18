import os
import base64
import sqlite3
from pathlib import Path

# Ruta de la carpeta con las imágenes
FOTOS_FOLDER = r"C:\Users\varel\Documents\ProjectDjango\fotos equipos\fotos"

# Ruta de la base de datos
DB_PATH = r"C:\Users\varel\Documents\ProjectDjango\Quiniela_editable\db.sqlite3"

# Mapeo de campos en la tabla (nombres de equipos)
CAMPOS_EQUIPOS = [
    'atlas', 'america', 'chivas', 'cruz_azul', 'tijuana', 'puebla',
    'queretaro', 'pumas', 'toluca', 'santos', 'monterrey', 'tigres',
    'necaxa', 'san_luis', 'leon', 'juarez', 'pachuca',
    'inter', 'atlante'
]

def image_to_base64(image_path):
    """Convierte una imagen a base64"""
    with open(image_path, "rb") as image_file:
        image_content = image_file.read()
        base64_image = base64.b64encode(image_content).decode("utf-8")
        return base64_image

def get_filename_without_extension(filename):
    """Obtiene el nombre del archivo sin extensión y lo normaliza"""
    name = Path(filename).stem
    # Normalizar el nombre: convertir a minúsculas y reemplazar espacios con guiones bajos
    name = name.lower().replace(" ", "_")
    return name

def llenar_equipos_fotos():
    """Lee las imágenes y las inserta en la base de datos"""
    
    # Verificar que la carpeta existe
    if not os.path.exists(FOTOS_FOLDER):
        print(f"❌ Error: La carpeta {FOTOS_FOLDER} no existe")
        return
    
    # Conectar a la base de datos
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
    except Exception as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        return
    
    # Extensiones de imagen soportadas
    extensiones_validas = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}
    
    # Obtener lista de archivos en la carpeta
    archivos = os.listdir(FOTOS_FOLDER)
    
    actualizados = 0
    errores = []
    
    print(f"🔍 Buscando imágenes en: {FOTOS_FOLDER}")
    print(f"📊 Archivos encontrados: {len(archivos)}\n")
    
    for archivo in archivos:
        ruta_completa = os.path.join(FOTOS_FOLDER, archivo)
        
        # Saltar directorios
        if not os.path.isfile(ruta_completa):
            continue
        
        # Verificar que es una imagen
        extension = Path(archivo).suffix.lower()
        if extension not in extensiones_validas:
            continue
        
        # Obtener nombre del equipo
        nombre_equipo = get_filename_without_extension(archivo)
        
        # Verificar que el nombre corresponde a un campo en la tabla
        if nombre_equipo not in CAMPOS_EQUIPOS:
            errores.append(f"⚠️  '{nombre_equipo}' no existe en los campos de equipos")
            continue
        
        try:
            # Convertir imagen a base64
            print(f"🖼️  Procesando: {archivo}...", end=" ")
            base64_image = image_to_base64(ruta_completa)
            
            # Actualizar la base de datos
            query = f"UPDATE llenar_quiniela_equipos_fotos SET {nombre_equipo} = ?"
            cursor.execute(query, (base64_image,))
            conn.commit()
            
            # Información del archivo
            tamaño_kb = os.path.getsize(ruta_completa) / 1024
            tamaño_base64 = len(base64_image) / 1024
            
            print(f"✅ ({tamaño_kb:.1f} KB → {tamaño_base64:.1f} KB base64)")
            actualizados += 1
            
        except Exception as e:
            errores.append(f"❌ Error procesando {archivo}: {str(e)}")
            print(f"❌ Error")
    
    # Cerrar conexión
    conn.close()
    
    # Resumen
    print("\n" + "="*60)
    print("📋 RESUMEN")
    print("="*60)
    print(f"✅ Imágenes actualizadas: {actualizados}")
    
    if errores:
        print(f"\n⚠️  Advertencias y errores ({len(errores)}):")
        for error in errores:
            print(f"   {error}")
    
    print("="*60)
    
    if actualizados > 0:
        print(f"\n🎉 ¡Completado! Se actualizaron {actualizados} imagen(s) en la base de datos.")
    else:
        print("\n❌ No se actualizó ninguna imagen. Verifica los nombres de los archivos.")

if __name__ == "__main__":
    print("🚀 Iniciando carga de imágenes de equipos...\n")
    llenar_equipos_fotos()
