from django.urls import path
from llenar_quiniela.views import index, select_participante, logout_view, quiniela_principal, guardar_prediccion
from django.conf import settings
from django.conf.urls.static import static

app_name = 'llenar_quiniela'

urlpatterns = [
    path('', index, name='index'),
    path('select-participante/', select_participante, name='select_participante'),
    path('logout/', logout_view, name='logout'),
    path('quiniela/', quiniela_principal, name='quiniela_principal'),
    path('guardar-prediccion/', guardar_prediccion, name='guardar_prediccion'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)