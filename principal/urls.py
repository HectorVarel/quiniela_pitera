from django.urls import path
from principal.views import principal, ranking_ajax
from django.conf import settings
from django.conf.urls.static import static

app_name = 'principal'

urlpatterns = [
path('',  principal, name='principal'),
path('api/ranking/', ranking_ajax, name='ranking_ajax'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)