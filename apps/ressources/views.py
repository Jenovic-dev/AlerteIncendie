from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import RessourceHydraulique, RessourceMaterielle


@login_required
def liste(request):
    context = {
        'ressources_hydrauliques': RessourceHydraulique.objects.select_related('caserne').all(),
        'ressources_materielles': RessourceMaterielle.objects.select_related('caserne').all(),
    }
    return render(request, 'ressources/liste.html', context)
