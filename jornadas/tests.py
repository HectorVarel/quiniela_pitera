from django.test import TestCase

from llenar_quiniela.models import Prediccion
from .views import actualizar_DQ_MA, get_points


class QuinielaMarcadorOmitidaTests(TestCase):
	def test_quiniela_omitida_conserva_blancos_y_no_gana_puntos(self):
		prediccion = Prediccion.objects.create(nombre='Prueba MA')
		originales = prediccion.pJ1

		actualizar_DQ_MA(1, 'MA', prediccion.nombre)

		prediccion.refresh_from_db()
		self.assertEqual(prediccion.pJ1, originales)
		puntos, extras, _ = get_points(
			', '.join(['0-0'] * 11), ', '.join(['E'] * 11), 'MA',
			prediccion.pJ1, '{}', [], [], 1, [], [],
		)
		self.assertEqual((puntos, extras), (0, 0))

	def test_marcador_cero_capturado_se_conserva(self):
		capturados = ', '.join(['0-0'] + ['X'] * 10)
		prediccion = Prediccion.objects.create(nombre='Prueba MA', pJ1=capturados)

		actualizar_DQ_MA(1, 'MA', prediccion.nombre)

		prediccion.refresh_from_db()
		self.assertEqual(prediccion.pJ1, capturados)
