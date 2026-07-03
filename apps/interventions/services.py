"""Moteur de décision : sélection automatique de la caserne la mieux adaptée
pour intervenir sur une alerte incendie."""

import math

from apps.casernes.models import Caserne

VITESSE_MOYENNE_KMH = 40

# Pondérations du score décisionnel
POIDS_DISTANCE = 50
POIDS_CAMIONS = 20
POIDS_POMPIERS = 15
POIDS_RESSOURCES_HYDRAULIQUES = 15

# Distance (km) au-delà de laquelle le critère de proximité ne rapporte plus de points
DISTANCE_MAX_KM = 30

# Nombre de camions/pompiers/ressources hydrauliques au-delà duquel le critère est saturé
CAMIONS_REFERENCE = 3
POMPIERS_REFERENCE = 6
RESSOURCES_REFERENCE = 2

GRAVITE_CAMIONS_MIN = {
    'faible': 1,
    'moyen': 1,
    'eleve': 2,
    'critique': 3,
}


def distance_km(lat1, lon1, lat2, lon2):
    """Distance à vol d'oiseau (formule de Haversine), en kilomètres."""
    rayon_terre = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return rayon_terre * c


def selectionner_caserne(alerte):
    """Évalue toutes les casernes actives et retourne la mieux adaptée.

    Retourne un dict contenant la caserne sélectionnée, son score, le temps
    estimé d'intervention (en minutes) et le détail de la justification, ou
    ``None`` si aucune caserne active n'existe.
    """
    casernes = Caserne.objects.filter(statut=Caserne.Statut.ACTIVE)
    camions_min = GRAVITE_CAMIONS_MIN.get(alerte.gravite, 1)

    resultats = []
    for caserne in casernes:
        dist = distance_km(caserne.latitude, caserne.longitude, alerte.latitude, alerte.longitude)
        camions_dispo = caserne.nombre_camions_disponibles
        pompiers_dispo = caserne.nombre_pompiers_disponibles
        ressources_dispo = caserne.ressources_hydrauliques.filter(disponible=True).count()

        score_distance = max(0, (1 - min(dist, DISTANCE_MAX_KM) / DISTANCE_MAX_KM)) * POIDS_DISTANCE
        score_camions = min(camions_dispo / CAMIONS_REFERENCE, 1) * POIDS_CAMIONS
        score_pompiers = min(pompiers_dispo / POMPIERS_REFERENCE, 1) * POIDS_POMPIERS
        score_ressources = min(ressources_dispo / RESSOURCES_REFERENCE, 1) * POIDS_RESSOURCES_HYDRAULIQUES

        score_total = round(score_distance + score_camions + score_pompiers + score_ressources, 2)
        temps_estime = round((dist / VITESSE_MOYENNE_KMH) * 60) + 5  # + 5 min de préparation

        eligible = camions_dispo >= camions_min

        resultats.append({
            'caserne': caserne,
            'distance_km': round(dist, 2),
            'camions_disponibles': camions_dispo,
            'pompiers_disponibles': pompiers_dispo,
            'ressources_hydrauliques_disponibles': ressources_dispo,
            'score': score_total,
            'score_distance': round(score_distance, 2),
            'score_camions': round(score_camions, 2),
            'score_pompiers': round(score_pompiers, 2),
            'score_ressources': round(score_ressources, 2),
            'temps_estime_minutes': temps_estime,
            'eligible': eligible,
        })

    if not resultats:
        return None

    candidats = [r for r in resultats if r['eligible']] or resultats
    meilleur = max(candidats, key=lambda r: r['score'])

    meilleur['justification'] = (
        f"Caserne sélectionnée : {meilleur['caserne'].nom} "
        f"(score {meilleur['score']}/100). "
        f"Distance : {meilleur['distance_km']} km "
        f"(+{meilleur['score_distance']} pts). "
        f"Camions disponibles : {meilleur['camions_disponibles']} "
        f"(+{meilleur['score_camions']} pts). "
        f"Pompiers disponibles : {meilleur['pompiers_disponibles']} "
        f"(+{meilleur['score_pompiers']} pts). "
        f"Ressources hydrauliques disponibles : {meilleur['ressources_hydrauliques_disponibles']} "
        f"(+{meilleur['score_ressources']} pts). "
        f"Temps estimé d'intervention : {meilleur['temps_estime_minutes']} min."
    )
    meilleur['classement'] = sorted(resultats, key=lambda r: r['score'], reverse=True)
    return meilleur
