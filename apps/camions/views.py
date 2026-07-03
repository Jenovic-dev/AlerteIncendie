from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Camion


@login_required
def liste(request):
    camions = Camion.objects.select_related('caserne', 'conducteur').all()

    etat = request.GET.get('etat')
    if etat:
        camions = camions.filter(etat=etat)

    caserne_id = request.GET.get('caserne')
    if caserne_id:
        camions = camions.filter(caserne_id=caserne_id)

    context = {
        'camions': camions,
        'etats': Camion.Etat.choices,
        'etat_selectionne': etat,
    }
    return render(request, 'camions/liste.html', context)
