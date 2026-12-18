from django.shortcuts import render
from django.http import JsonResponse
from django.template.loader import render_to_string
from .models import Titulos, Historico

def get_max_q():
    """Calcula el máximo Q que tiene datos disponibles"""
    max_q = 0
    
    # Recorrer todas las jornadas desde Q1 hasta Q30
    for q_num in range(1, 31):
        campo_q = f'Q{q_num}'
        
        # Contar cuántos registros tienen un valor > 0 en este Q
        count = Historico.objects.filter(**{f"{campo_q}__gt": 0}).count()
        
        # Si hay al menos un registro, actualizar max_q
        if count > 0:
            max_q = q_num
    
    return max_q if max_q > 0 else 1  # Al menos retornar 1


def principal(request):

    titulos = Titulos.objects.all().order_by('-titulos')

    # Q actual (?q=1, ?q=2, etc.)
    q_actual = int(request.GET.get('q', 1))

    # Obtener el máximo Q con datos
    max_q = get_max_q()

    # Limitar entre Q1 y el máximo Q con datos
    if q_actual < 1:
        q_actual = 1
    if q_actual > max_q:
        q_actual = max_q

    campo_q = f'Q{q_actual}'

    # 👇 Filtro dinámico:
    # - Excluye los que tienen 0
    # - Ordena ascendente por la Q actual
    filtro = {
        f"{campo_q}__gt": 0
    }

    historico = Historico.objects.filter(**filtro).order_by(campo_q)

    context = {
        'titulos': titulos,
        'historico': historico,
        'campo_q': campo_q,
        'q_actual': q_actual,
        'max_q': max_q
    }

    return render(request, 'principal/principal copy.html', context)


def ranking_ajax(request):
    """Vista AJAX para cargar el ranking de una jornada específica sin refrescar la página"""
    
    # Q actual (?q=1, ?q=2, etc.)
    q_actual = int(request.GET.get('q', 1))

    # Obtener el máximo Q con datos
    max_q = get_max_q()

    # Limitar entre Q1 y el máximo Q con datos
    if q_actual < 1:
        q_actual = 1
    if q_actual > max_q:
        q_actual = max_q

    campo_q = f'Q{q_actual}'

    # 👇 Filtro dinámico
    filtro = {
        f"{campo_q}__gt": 0
    }

    historico = Historico.objects.filter(**filtro).order_by(campo_q)

    # Construir la respuesta JSON con HTML del ranking
    ranking_html = ""
    for idx, h in enumerate(historico, 1):
        position_class = ''
        if idx == 1:
            position_class = 'first'
        elif idx == 2:
            position_class = 'second'
        elif idx == 3:
            position_class = 'third'
        else:
            position_class = 'other'
        
        ranking_html += f'''
        <div class="ranking-item">
            <div class="ranking-position {position_class}">
                {idx}
            </div>
            <div class="ranking-name">{h.nombre}</div>
        </div>
        '''

    return JsonResponse({
        'q_actual': q_actual,
        'campo_q': campo_q,
        'ranking_html': ranking_html,
        'total_jornadas': max_q
    })

