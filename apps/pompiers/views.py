from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Pompier


@login_required
def liste(request):
    pompiers = Pompier.objects.select_related('caserne').all()
    return render(request, 'pompiers/liste.html', {'pompiers': pompiers})
