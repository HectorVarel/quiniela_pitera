from django.db import models

# Create your models here.

class Jornadas(models.Model):
    nombre = models.CharField(max_length=25)
    j1 = models.IntegerField(default = 0)
    j2 = models.IntegerField(default = 0)
    j3 = models.IntegerField(default = 0)
    j4 = models.IntegerField(default = 0)
    j5 = models.IntegerField(default = 0)
    j6 = models.IntegerField(default = 0)
    j7 = models.IntegerField(default = 0)
    j8 = models.IntegerField(default = 0)
    j9 = models.IntegerField(default = 0)
    j10 = models.IntegerField(default = 0)
    j11 = models.IntegerField(default = 0)
    j12 = models.IntegerField(default = 0)
    j13 = models.IntegerField(default = 0)
    j14 = models.IntegerField(default = 0)
    j15 = models.IntegerField(default = 0)
    j16 = models.IntegerField(default = 0)
    j17 = models.IntegerField(default = 0)

    suma_j = models.IntegerField(blank=True, null=True)
    suma_j_c = models.IntegerField(blank=True, null=True)

    class Meta:
        verbose_name = 'Jornada'
        verbose_name_plural = 'Jornadas'
    def __str__(self):
        return self.nombre

class Equipos(models.Model):
    eq = models.CharField(max_length = 1000, default = 'EQUIPOS')
    j1 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j2 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j3 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j4 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j5 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j6 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j7 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j8 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j9 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j10 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j11 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j12 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j13 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j14 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j15 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j16 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')
    j17 = models.CharField(max_length = 1000, default = 'X, X, X, X, X, X, X, X, X, X, X')

class Cartas(models.Model):
    nombre = models.CharField(max_length = 50)
    j1 = models.CharField(max_length = 10, default = 'NC')
    j2 = models.CharField(max_length = 10, default = 'NC')
    j3 = models.CharField(max_length = 10, default = 'NC')
    j4 = models.CharField(max_length = 10, default = 'NC')
    j5 = models.CharField(max_length = 10, default = 'NC')
    j6 = models.CharField(max_length = 10, default = 'NC')
    j7 = models.CharField(max_length = 10, default = 'NC')
    j8 = models.CharField(max_length = 10, default = 'NC')
    j9 = models.CharField(max_length = 10, default = 'NC')
    j10 = models.CharField(max_length = 10, default = 'NC')
    j11 = models.CharField(max_length = 10, default = 'NC')
    j12 = models.CharField(max_length = 10, default = 'NC')
    j13 = models.CharField(max_length = 10, default = 'NC')
    j14 = models.CharField(max_length = 10, default = 'NC')
    j15 = models.CharField(max_length = 10, default = 'NC')
    j16 = models.CharField(max_length = 10, default = 'NC')
    j17 = models.CharField(max_length = 10, default = 'NC')

    def __str__(self):
        return self.nombre

class Puntos_extra(models.Model):
    nombre = models.CharField(max_length=25)
    j1 = models.IntegerField(default = 0)
    j2 = models.IntegerField(default = 0)
    j3 = models.IntegerField(default = 0)
    j4 = models.IntegerField(default = 0)
    j5 = models.IntegerField(default = 0)
    j6 = models.IntegerField(default = 0)
    j7 = models.IntegerField(default = 0)
    j8 = models.IntegerField(default = 0)
    j9 = models.IntegerField(default = 0)
    j10 = models.IntegerField(default = 0)
    j11 = models.IntegerField(default = 0)
    j12 = models.IntegerField(default = 0)
    j13 = models.IntegerField(default = 0)
    j14 = models.IntegerField(default = 0)
    j15 = models.IntegerField(default = 0)
    j16 = models.IntegerField(default = 0)
    j17 = models.IntegerField(default = 0)
    def __str__(self):
        return self.nombre

class Colores(models.Model):
    nombre = models.CharField(max_length = 50)
    j1 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j2 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j3 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j4 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j5 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j6 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j7 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j8 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j9 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j10 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j11 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j12 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j13 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j14 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j15 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j16 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    j17 = models.CharField(max_length = 500, default = 'lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon, lightsalmon')
    def __str__(self):
        return self.nombre
class Cartas_aux(models.Model):
    nombre = models.CharField(max_length = 50)
    j1 = models.CharField(max_length = 100, default = 'NA')
    j2 = models.CharField(max_length = 100, default = 'NA')
    j3 = models.CharField(max_length = 100, default = 'NA')
    j4 = models.CharField(max_length = 100, default = 'NA')
    j5 = models.CharField(max_length = 100, default = 'NA')
    j6 = models.CharField(max_length = 100, default = 'NA')
    j7 = models.CharField(max_length = 100, default = 'NA')
    j8 = models.CharField(max_length = 100, default = 'NA')
    j9 = models.CharField(max_length = 100, default = 'NA')
    j10 = models.CharField(max_length = 100, default = 'NA')
    j11 = models.CharField(max_length = 100, default = 'NA')
    j12 = models.CharField(max_length = 100, default = 'NA')
    j13 = models.CharField(max_length = 100, default = 'NA')
    j14 = models.CharField(max_length = 100, default = 'NA')
    j15 = models.CharField(max_length = 100, default = 'NA')
    j16 = models.CharField(max_length = 100, default = 'NA')
    j17 = models.CharField(max_length = 100, default = 'NA')
    def __str__(self):
        return self.nombre
    
class jugadores_gol(models.Model):
    j1 = models.CharField(max_length = 1000, default = 'NA')
    j2 = models.CharField(max_length = 1000, default = 'NA')
    j3 = models.CharField(max_length = 1000, default = 'NA')
    j4 = models.CharField(max_length = 1000, default = 'NA')
    j5 = models.CharField(max_length = 1000, default = 'NA')
    j6 = models.CharField(max_length = 1000, default = 'NA')
    j7 = models.CharField(max_length = 1000, default = 'NA')
    j8 = models.CharField(max_length = 1000, default = 'NA')
    j9 = models.CharField(max_length = 1000, default = 'NA')
    j10 = models.CharField(max_length = 1000, default = 'NA')
    j11 = models.CharField(max_length = 1000, default = 'NA')
    j12 = models.CharField(max_length = 1000, default = 'NA')
    j13 = models.CharField(max_length = 1000, default = 'NA')
    j14 = models.CharField(max_length = 1000, default = 'NA')
    j15 = models.CharField(max_length = 1000, default = 'NA')
    j16 = models.CharField(max_length = 1000, default = 'NA')
    j17 = models.CharField(max_length = 1000, default = 'NA')

class PI(models.Model):
    j1 = models.CharField(max_length = 1000, default = 'NA')
    j2 = models.CharField(max_length = 1000, default = 'NA')
    j3 = models.CharField(max_length = 1000, default = 'NA')
    j4 = models.CharField(max_length = 1000, default = 'NA')
    j5 = models.CharField(max_length = 1000, default = 'NA')
    j6 = models.CharField(max_length = 1000, default = 'NA')
    j7 = models.CharField(max_length = 1000, default = 'NA')
    j8 = models.CharField(max_length = 1000, default = 'NA')
    j9 = models.CharField(max_length = 1000, default = 'NA')
    j10 = models.CharField(max_length = 1000, default = 'NA')
    j11 = models.CharField(max_length = 1000, default = 'NA')
    j12 = models.CharField(max_length = 1000, default = 'NA')
    j13 = models.CharField(max_length = 1000, default = 'NA')
    j14 = models.CharField(max_length = 1000, default = 'NA')
    j15 = models.CharField(max_length = 1000, default = 'NA')
    j16 = models.CharField(max_length = 1000, default = 'NA')
    j17 = models.CharField(max_length = 1000, default = 'NA')

class Num_quiniela(models.Model):
    num_jor = models.CharField(max_length = 10)

class Puntos_cartas(models.Model):
    nombre = models.CharField(max_length=25)
    j1 = models.IntegerField(default = 0)
    j2 = models.IntegerField(default = 0)
    j3 = models.IntegerField(default = 0)
    j4 = models.IntegerField(default = 0)
    j5 = models.IntegerField(default = 0)
    j6 = models.IntegerField(default = 0)
    j7 = models.IntegerField(default = 0)
    j8 = models.IntegerField(default = 0)
    j9 = models.IntegerField(default = 0)
    j10 = models.IntegerField(default = 0)
    j11 = models.IntegerField(default = 0)
    j12 = models.IntegerField(default = 0)
    j13 = models.IntegerField(default = 0)
    j14 = models.IntegerField(default = 0)
    j15 = models.IntegerField(default = 0)
    j16 = models.IntegerField(default = 0)
    j17 = models.IntegerField(default = 0)
    def __str__(self):
        return self.nombre

class tiempo(models.Model):
    j1 = models.CharField(max_length = 1000, default = 'NA')
    j2 = models.CharField(max_length = 1000, default = 'NA')
    j3 = models.CharField(max_length = 1000, default = 'NA')
    j4 = models.CharField(max_length = 1000, default = 'NA')
    j5 = models.CharField(max_length = 1000, default = 'NA')
    j6 = models.CharField(max_length = 1000, default = 'NA')
    j7 = models.CharField(max_length = 1000, default = 'NA')
    j8 = models.CharField(max_length = 1000, default = 'NA')
    j9 = models.CharField(max_length = 1000, default = 'NA')
    j10 = models.CharField(max_length = 1000, default = 'NA')
    j11 = models.CharField(max_length = 1000, default = 'NA')
    j12 = models.CharField(max_length = 1000, default = 'NA')
    j13 = models.CharField(max_length = 1000, default = 'NA')
    j14 = models.CharField(max_length = 1000, default = 'NA')
    j15 = models.CharField(max_length = 1000, default = 'NA')
    j16 = models.CharField(max_length = 1000, default = 'NA')
    j17 = models.CharField(max_length = 1000, default = 'NA')

class Descripcion_Cartas(models.Model):
    """Modelo para almacenar las descripciones de cada tipo de carta"""
    DQ = models.TextField(default='DOBLE QUINIELA (DQ): Puedes llenar la quiniela como si fueran 2 (derecha e izquierda). Puedes repetir las predicciones que creas necesarias o puedes hacerlas completamente diferentes, tu eliges. La quiniela con mas puntos, es la que se queda.')
    IQ = models.TextField(default='ROBO DE PUNTOS (RP): Rellena tu quiniela de forma normal. Solo recuerda que al final de la jornada, puedes robarle los puntos a quien tu quieras (siempre y cuando no le hayan robado ya a esa persona) debes avisar a Choco a quien le quieres robar (tienes 3 dias para hacer el robo). Los puntos que tu haces, se los queda la otra persona')
    J = models.TextField(default='JUGADOR GOL (J): Rellena tu quiniela de forma normal. Selecciona el equipo donde están tus jugadores para echar gol (si el equipo no está disponible, entonces busca otros jugadores de otro equipo disponible). Por último, escribe el nombre de tus 2 jugadores.')
    M = models.TextField(default='MULTIPLICADOR (M): Rellena tu quiniela de manera normal y al final escoge al equipo que crees muy seguro que vas a atinar, ya que si lo atinas, tienes +2 puntos extra.')
    MA = models.TextField(default='MARCADOR (MA): Rellena la quiniela con los marcadores con los que crees que va a terminar el juego, si atinas el resultado, tienes +1 como normalmente sucede, pero si además atinas el marcador, tienes un +1 adicional.')
    NC = models.TextField(default='NO CARTA (NC): Si por alguna razón no tienes carta, llena tu quiniela de manera normal')
    OD = models.TextField(default='OPCION DOBLE (OD): Rellena tu quiniela como se muestra en la imagen. Tienes la posibilidad de seleccionar 3 juegos en los que puedes poner 2 opciones (Local y Empate, Local y Visita o Empate y Visita). Selecciona 3 juegos que tengas algo de dudas sobre quien va a ganar')
    OT = models.TextField(default='OPCION TRIPLE (OT): Rellena tu quiniela como se muestra en la imagen. Tienes la posibilidad de seleccionar 2 juegos en los que puedes poner las 3 opciones (Local, Empate y Visita). Selecciona 2 juegos que tengas algo de dudas sobre quien va a ganar y asegura esos resultados')
    RC = models.TextField(default='RULETA (RC): Gira una ruleta y deja que la suerte decida tu carta (dile a choco que te pase el link)')
    T = models.TextField(default='TIEMPO (T): Escribe un rango de tiempo (45 min, 30 min, 15 min o 5 min) en el que creas que un equipo (de tu elección) va a meter un gol. Dependiendo del rango que decidas, son los puntos extras que puedes acumular.')
    E = models.TextField(default='ESTADISTICA (E): Escoge un equipo, luego, selecciona si crees que ese equipo quedará por arriba o por abajo de los momios. Cada acierto que hagas, tendrás +1 punto.')
    PI = models.TextField(default='PARTIDO INTERNACIONAL (PI): Escoge uno de los 3 partidos internacionales y apuesta puntos. Si atinas el partido, ganas los puntos que apostaste, si no, los pierdes.')
    CM = models.TextField(default='CAMBIO DE MARCADOR (CM): Llena tu quiniela normal, pero te va a tocar ver futbol el fin. Durante los partidos tienes la posibilidad de cambiar hasta 2 resultados. La única limitante, es que debes avisar antes del minuto 60')
    FM = models.TextField(default='FUTBOL MANAGER (FM): Llena tu quiniela de manera normal seleccionando Local, Empate o Visita en los 11 partidos.')
    
    class Meta:
        verbose_name = 'Descripcion Carta'
        verbose_name_plural = 'Descripciones Cartas'
    
    def __str__(self):
        return 'Descripciones de Cartas'

class Horarios_Equipos(models.Model):
    """Modelo para almacenar los horarios y fechas de los 11 partidos de cada jornada
    Formato: DD/MM - HH:MM (ej: "15/08 - 19:00") separados por comas
    11 horarios por jornada (uno por cada partido)"""
    j1 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j2 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j3 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j4 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j5 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j6 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j7 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j8 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j9 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j10 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j11 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j12 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j13 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j14 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j15 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j16 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    j17 = models.TextField(default='0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0')
    
    class Meta:
        verbose_name = 'Horario Equipos'
        verbose_name_plural = 'Horarios Equipos'
    
    def __str__(self):
        return 'Horarios de Equipos'


class Fotos_jugadores(models.Model):
    """Fotos de los jugadores codificadas en base64."""
    felix = models.TextField(blank=True, default='')
    victor = models.TextField(blank=True, default='')
    manuel = models.TextField(blank=True, default='')
    leo = models.TextField(blank=True, default='')
    juan_luis = models.TextField(blank=True, default='')
    omar = models.TextField(blank=True, default='')
    hector = models.TextField(blank=True, default='')
    horacio = models.TextField(blank=True, default='')
    fernando = models.TextField(blank=True, default='')
    bryan = models.TextField(blank=True, default='')
    jorge = models.TextField(blank=True, default='')
    rafa = models.TextField(blank=True, default='')
    erick = models.TextField(blank=True, default='')
    miguel = models.TextField(blank=True, default='')
    alfonso = models.TextField(blank=True, default='')
    saem = models.TextField(blank=True, default='')
    brian = models.TextField(blank=True, default='')
    diego = models.TextField(blank=True, default='')
    josue = models.TextField(blank=True, default='')
    angel = models.TextField(blank=True, default='')
    jose = models.TextField(blank=True, default='')
    arturo = models.TextField(blank=True, default='')

    class Meta:
        verbose_name = 'Foto de jugadores'
        verbose_name_plural = 'Fotos de jugadores'

    def __str__(self):
        return 'Fotos de jugadores'