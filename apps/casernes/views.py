from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Caserne


@login_required
def liste(request):
    casernes = Caserne.objects.all()
    return render(request, 'casernes/liste.html', {'casernes': casernes})


@login_required
def detail(request, pk):
    caserne = get_object_or_404(Caserne, pk=pk)
    context = {
        'caserne': caserne,
        'camions': caserne.camions.all(),
        'pompiers': caserne.pompiers.all(),
        'ressources_hydrauliques': caserne.ressources_hydrauliques.all(),
        'ressources_materielles': caserne.ressources_materielles.all(),
    }
    return render(request, 'casernes/detail.html', context)
