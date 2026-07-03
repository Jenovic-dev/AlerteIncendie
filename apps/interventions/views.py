from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.casernes.models import Caserne
from apps.notifications.services import alerter_casernes_support
from apps.notifications.models import Notification
from .models import Intervention


@login_required
def liste(request):
    interventions = Intervention.objects.select_related('alerte', 'caserne').all()

    statut = request.GET.get('statut')
    if statut:
        interventions = interventions.filter(statut=statut)

    context = {
        'interventions': interventions,
        'statuts': Intervention.Statut.choices,
        'statut_selectionne': statut,
    }
    return render(request, 'interventions/liste.html', context)


@login_required
def detail(request, pk):
    intervention = get_object_or_404(Intervention, pk=pk)

    if request.method == 'POST':
        action = request.POST.get('action', 'statut')

        if action == 'alerter_support':
            # Envoi SMS aux casernes support sélectionnées manuellement
            caserne_ids = request.POST.getlist('caserne_ids')
            caserne_ids = [int(cid) for cid in caserne_ids if cid.isdigit()]
            if not caserne_ids:
                messages.warning(request, "Veuillez sélectionner au moins une caserne en support.")
            else:
                casernes = Caserne.objects.filter(pk__in=caserne_ids, statut=Caserne.Statut.ACTIVE)
                notifications = alerter_casernes_support(intervention, casernes)
                nb_succes = sum(1 for n in notifications if n.statut == Notification.Statut.ENVOYE)
                nb_echec = len(notifications) - nb_succes
                if nb_succes:
                    messages.success(
                        request,
                        f"{nb_succes} SMS d'alerte support envoyé(s) avec succès."
                        + (f" {nb_echec} échec(s)." if nb_echec else "")
                    )
                else:
                    messages.error(request, f"Échec de l'envoi : {nb_echec} SMS non envoyé(s). Vérifier la passerelle.")

        else:
            # Mise à jour du statut de l'intervention
            nouveau_statut = request.POST.get('statut')
            if nouveau_statut in Intervention.Statut.values:
                intervention.statut = nouveau_statut
                now = timezone.now()
                if nouveau_statut == Intervention.Statut.EN_ROUTE and not intervention.heure_depart:
                    intervention.heure_depart = now
                elif nouveau_statut == Intervention.Statut.EN_COURS and not intervention.heure_arrivee:
                    intervention.heure_arrivee = now
                elif nouveau_statut == Intervention.Statut.TERMINEE and not intervention.heure_fin:
                    intervention.heure_fin = now
                    intervention.alerte.statut = 'resolue'
                    intervention.alerte.save(update_fields=['statut'])
                intervention.save()
                messages.success(request, "Statut de l'intervention mis à jour.")

        return redirect('interventions:detail', pk=pk)

    # Toutes les casernes actives sauf celle déjà affectée
    autres_casernes = Caserne.objects.filter(statut=Caserne.Statut.ACTIVE).exclude(pk=intervention.caserne_id)

    return render(request, 'interventions/detail.html', {
        'intervention': intervention,
        'statuts': Intervention.Statut.choices,
        'autres_casernes': autres_casernes,
    })
