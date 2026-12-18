# Quiniela Editable

Aplicación web en Django para gestionar una quiniela de fútbol (Liga MX + partidos extra) entre un grupo cerrado de participantes: predicciones por jornada, cartas/comodines, tabla general de puntos, horarios de partidos y estadísticas/gráficas.

## Stack técnico

- **Backend:** Python 3 + Django 3.2.10
- **Servidor WSGI (producción):** Gunicorn 21.2.0
- **Archivos estáticos:** WhiteNoise 6.6.0
- **Base de datos:** SQLite (`db.sqlite3`)
- **Imágenes:** Pillow 10.2.0
- **Despliegue:** Heroku-style (`Procfile`)

Dependencias completas en [requirements.txt](requirements.txt):
`asgiref`, `Django`, `gunicorn`, `packaging`, `pillow`, `pytz`, `sqlparse`, `typing_extensions`, `whitenoise`.

## Estructura del proyecto

```
quiniela/           # Configuración del proyecto Django (settings, urls, wsgi/asgi, middleware)
principal/          # Página principal: títulos/históricos de campeones, tabla de posiciones
jornadas/           # Resultados por jornada, secuencias de aciertos, resumen de jugadores
llenar_quiniela/    # Login/registro de participantes, llenado de predicciones, cartas
tabla_general/      # Modelos centrales: equipos, horarios, cartas, puntos, colores, fotos
static/ staticfiles/# CSS y assets recolectados (collectstatic)
media/              # Imágenes subidas (fotos de equipos/quiniela)
```

### Apps instaladas (`INSTALLED_APPS`)
`principal`, `tabla_general`, `jornadas`, `llenar_quiniela` (además de las apps base de Django).

### Modelos principales (`tabla_general/models.py`)
- `Jornadas`, `Puntos_extra`, `Puntos_cartas`: puntajes por jornada (j1..j17) por jugador.
- `Equipos`: partidos de cada jornada (11 por jornada, formato `"Equipo A vs Equipo B"` separados por coma).
- `Horarios_Equipos`: fecha/hora de cada uno de los 11 partidos por jornada (formato `"DD/MM - HH:MM"`, o `NA`).
- `Cartas` / `Cartas_aux` / `Descripcion_Cartas`: cartas (comodines) asignadas a cada jugador por jornada.
- `Colores`, `jugadores_gol`, `PI`, `Fotos_jugadores`, `Num_quiniela`: datos auxiliares de visualización y jornada activa.

### Modelos de participantes y predicciones (`llenar_quiniela/models.py`)
- `Participante`: jugadores registrados (correo, nombre, estado de registro).
- `Prediccion`: predicciones guardadas por jornada (`pJ1`..`pJ17`).
- `Equipos_fotos`, `Equipos_gol`, `Equipos_tiempo`, `Momios`, `Estadisticas`: datos de apoyo para mostrar partidos (fotos, marcadores, tiempos, momios).

## Flujo de uso

1. **Registro/login** (`llenar_quiniela`, vista `index`): un usuario se registra con su correo; si no tiene un `Participante` asignado (`registrado=1`), elige su nombre de una lista disponible (`select_participante`).
2. **Llenado de quiniela** (`quiniela_principal`): según la carta asignada, se muestran los partidos de la jornada activa (`Num_quiniela`) con sus horarios, y se guardan las predicciones; no se permite modificar predicciones de partidos que ya iniciaron.
3. **Jornadas y resultados** (`jornadas`): cálculo de aciertos, secuencias de resultados y resúmenes por jugador.
4. **Tabla general** (`tabla_general`): consulta y administración (Django admin) de los datos base de cada jornada.
5. **Principal**: tabla de posiciones histórica y títulos por jugador/temporada.

## Scripts auxiliares (raíz del proyecto)

| Script | Propósito |
|---|---|
| `scrape_jornadas_ligamx.py` | Scraper con Playwright de [ligamx.net](https://ligamx.net/cancha/partidos) para obtener el calendario de las 17 jornadas. |
| `actualizar_tablas_jornadas.py` | Lee `partidos_todas_jornadas.txt` y actualiza `tabla_general_equipos` y `tabla_general_horarios_equipos` (completa con `X vs X` / `NA` los partidos faltantes o extra). |
| `actualizar_predicciones.py` | Actualiza predicciones de jugadores. |
| `simular_temporada.py` | Simula una temporada completa (resultados, cartas, puntos) para pruebas. |
| `sortear_cartas.py` | Sorteo de cartas/comodines entre jugadores. |
| `llenar_equipos_fotos.py` / `llenar_fotos_jugadores.py` / `convertir_imagen.py` | Carga de imágenes (equipos/jugadores) codificadas en base64 a la base de datos. |
| `graficar_resumen_jugadores.py` / `graficar_extras_por_carta.py` / `graficas_finales.py` | Generación de gráficas de desempeño (se guardan en `graficas/`). |

## Configuración y ejecución local

```powershell
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Para producción se usa Gunicorn vía [Procfile](Procfile):
```
web: gunicorn quiniela.wsgi --log-file -
```

**Nota de seguridad:** `settings.py` actualmente tiene `DEBUG = True` y `ALLOWED_HOSTS = ["*"]`, además de una `SECRET_KEY` hardcodeada en el código. Antes de desplegar a producción se recomienda mover estos valores a variables de entorno y desactivar `DEBUG`.
