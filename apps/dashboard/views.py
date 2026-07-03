from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from apps.alertes.models import AlerteIncendie
from apps.casernes.models import Caserne
from apps.camions.models import Camion
from apps.pompiers.models import Pompier
from apps.ressources.models import RessourceHydraulique
from apps.interventions.models import Intervention


@login_required
def index(request):
    aujourd_hui = timezone.now().date()

    stats = {
        'alertes_aujourdhui': AlerteIncendie.objects.filter(date_heure__date=aujourd_hui).count(),
        'alertes_en_cours': AlerteIncendie.objects.filter(
            statut__in=[AlerteIncendie.Statut.NOUVELLE, AlerteIncendie.Statut.EN_COURS, AlerteIncendie.Statut.AFFECTEE]
        ).count(),
        'alertes_resolues': AlerteIncendie.objects.filter(statut=AlerteIncendie.Statut.RESOLUE).count(),
        'casernes_disponibles': Caserne.objects.filter(statut=Caserne.Statut.ACTIVE).count(),
        'camions_disponibles': Camion.objects.filter(etat=Camion.Etat.DISPONIBLE).count(),
        'pompiers_disponibles': Pompier.objects.filter(disponible=True).count(),
        'ressources_hydrauliques_disponibles': RessourceHydraulique.objects.filter(disponible=True).count(),
    }

    alertes_recentes = AlerteIncendie.objects.all()[:8]
    interventions_recentes = Intervention.objects.select_related('alerte', 'caserne')[:6]

    semaine_derniere = aujourd_hui - timedelta(days=6)
    alertes_par_jour = []
    for i in range(7):
        jour = semaine_derniere + timedelta(days=i)
        alertes_par_jour.append({
            'jour': jour.strftime('%d/%m'),
            'total': AlerteIncendie.objects.filter(date_heure__date=jour).count(),
        })

    casernes = Caserne.objects.filter(statut=Caserne.Statut.ACTIVE)
    map_data = {
        'casernes': [
            {
                'nom': c.nom, 'lat': float(c.latitude), 'lng': float(c.longitude),
                'adresse': c.adresse, 'camions': c.nombre_camions_disponibles,
                'pompiers': c.nombre_pompiers_disponibles,
            } for c in casernes
        ],
        'camions': [
            {
                'numero': c.numero, 'lat': float(c.latitude), 'lng': float(c.longitude),
                'etat': c.etat, 'caserne': c.caserne.nom,
            } for c in Camion.objects.exclude(latitude__isnull=True).select_related('caserne')
        ],
        'alertes': [
            {
                'id': a.pk, 'lat': float(a.latitude), 'lng': float(a.longitude),
                'adresse': a.adresse, 'gravite': a.gravite, 'type': a.get_type_incendie_display(),
            } for a in AlerteIncendie.objects.exclude(
                statut__in=[AlerteIncendie.Statut.RESOLUE, AlerteIncendie.Statut.ANNULEE]
            )
        ],
        'points_eau': [
            {
                'nom': p.nom, 'lat': float(p.latitude), 'lng': float(p.longitude),
                'type': p.get_type_ressource_display(), 'disponible': p.disponible,
            } for p in RessourceHydraulique.objects.all()
        ],
    }

    context = {
        'stats': stats,
        'alertes_recentes': alertes_recentes,
        'interventions_recentes': interventions_recentes,
        'alertes_par_jour': alertes_par_jour,
        'casernes': casernes,
        'map_data': map_data,
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def carte(request):
    casernes = Caserne.objects.filter(statut=Caserne.Statut.ACTIVE)
    map_data = {
        'casernes': [
            {
                'nom': c.nom, 'lat': float(c.latitude), 'lng': float(c.longitude),
                'adresse': c.adresse, 'camions': c.nombre_camions_disponibles,
                'pompiers': c.nombre_pompiers_disponibles,
            } for c in casernes
        ],
        'camions': [
            {
                'numero': c.numero, 'lat': float(c.latitude), 'lng': float(c.longitude),
                'etat': c.etat, 'caserne': c.caserne.nom,
            } for c in Camion.objects.exclude(latitude__isnull=True).select_related('caserne')
        ],
        'alertes': [
            {
                'id': a.pk, 'lat': float(a.latitude), 'lng': float(a.longitude),
                'adresse': a.adresse, 'gravite': a.gravite, 'type': a.get_type_incendie_display(),
            } for a in AlerteIncendie.objects.exclude(
                statut__in=[AlerteIncendie.Statut.RESOLUE, AlerteIncendie.Statut.ANNULEE]
            )
        ],
        'points_eau': [
            {
                'nom': p.nom, 'lat': float(p.latitude), 'lng': float(p.longitude),
                'type': p.get_type_ressource_display(), 'disponible': p.disponible,
            } for p in RessourceHydraulique.objects.all()
        ],
    }
    return render(request, 'dashboard/carte.html', {'map_data': map_data})


@login_required
def parametres(request):
    return render(request, 'dashboard/parametres.html')
