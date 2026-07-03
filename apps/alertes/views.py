from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.models import HistoriqueAction
from apps.interventions.models import Intervention
from apps.interventions.services import selectionner_caserne
from apps.notifications.services import declencher_alarmes_locales, envoyer_notifications_distantes

from .forms import AlerteIncendieForm
from .models import AlerteIncendie


@login_required
def liste(request):
    alertes = AlerteIncendie.objects.all()

    gravite = request.GET.get('gravite')
    if gravite:
        alertes = alertes.filter(gravite=gravite)

    statut = request.GET.get('statut')
    if statut:
        alertes = alertes.filter(statut=statut)

    context = {
        'alertes': alertes,
        'gravites': AlerteIncendie.Gravite.choices,
        'statuts': AlerteIncendie.Statut.choices,
        'gravite_selectionnee': gravite,
        'statut_selectionne': statut,
    }
    return render(request, 'alertes/liste.html', context)


@login_required
def creer(request):
    if request.method == 'POST':
        form = AlerteIncendieForm(request.POST)
        if form.is_valid():
            alerte = form.save()

            resultat = selectionner_caserne(alerte)
            if resultat:
                intervention = Intervention.objects.create(
                    alerte=alerte,
                    caserne=resultat['caserne'],
                    score_decisionnel=resultat['score'],
                    justification=resultat['justification'],
                    temps_estime_minutes=resultat['temps_estime_minutes'],
                    statut=Intervention.Statut.AFFECTEE,
                )
                alerte.statut = AlerteIncendie.Statut.AFFECTEE
                alerte.save(update_fields=['statut'])

                declencher_alarmes_locales(intervention)
                envoyer_notifications_distantes(intervention)

                HistoriqueAction.objects.create(
                    utilisateur=request.user,
                    action="Nouvelle alerte traitée",
                    details=f"Alerte #{alerte.pk} -> Caserne {resultat['caserne'].nom} (score {resultat['score']}/100)",
                )
                messages.success(
                    request,
                    f"Alerte enregistrée. Caserne sélectionnée : {resultat['caserne'].nom} "
                    f"(score {resultat['score']}/100, intervention estimée à {resultat['temps_estime_minutes']} min)."
                )
            else:
                messages.warning(request, "Alerte enregistrée mais aucune caserne active n'est configurée pour la coordination.")

            return redirect('alertes:detail', pk=alerte.pk)
    else:
        form = AlerteIncendieForm()

    return render(request, 'alertes/creer.html', {'form': form})


@login_required
def detail(request, pk):
    alerte = get_object_or_404(AlerteIncendie, pk=pk)
    intervention = getattr(alerte, 'intervention', None)
    classement = None
    if intervention is None:
        resultat = selectionner_caserne(alerte)
        classement = resultat['classement'] if resultat else None

    context = {
        'alerte': alerte,
        'intervention': intervention,
        'classement': classement,
    }
    return render(request, 'alertes/detail.html', context)
