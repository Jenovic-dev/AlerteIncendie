"""Vues API pour la passerelle ESP32 et les notifications de casernes en support."""

import logging

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.casernes.models import Caserne
from apps.interventions.models import Intervention
from apps.notifications.services import alerter_casernes_support
from .models import Notification

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────────────────────
# Webhooks reçus depuis la passerelle ESP32
# ──────────────────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def webhook_sms_recu(request):
    """Reçoit la notification d'un SMS entrant depuis l'ESP32.

    Payload attendu :
        { "numero": "+243xxx", "message": "Texte du SMS" }
    """
    numero = request.data.get('numero', '').strip()
    message = request.data.get('message', '').strip()

    if not numero:
        return Response({'erreur': 'Le champ "numero" est requis.'}, status=status.HTTP_400_BAD_REQUEST)

    logger.info("[WEBHOOK] SMS reçu de %s : %s", numero, message[:80])

    # Enregistrement en base (sans lien à une intervention spécifique)
    Notification.objects.create(
        type_notification=Notification.Type.SMS,
        destinataire=f"[ENTRANT] {numero}",
        message=f"SMS reçu de {numero} : {message}",
        statut=Notification.Statut.ENVOYE,
        date_envoi=timezone.now(),
    )

    return Response({'statut': 'reçu'}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def webhook_appel_entrant(request):
    """Reçoit la notification d'un appel entrant depuis l'ESP32.

    Payload attendu :
        { "numero": "+243xxx", "type": "appel_entrant" }
    """
    numero = request.data.get('numero', '').strip()

    if not numero:
        return Response({'erreur': 'Le champ "numero" est requis.'}, status=status.HTTP_400_BAD_REQUEST)

    logger.info("[WEBHOOK] Appel entrant de %s", numero)

    Notification.objects.create(
        type_notification=Notification.Type.APPEL,
        destinataire=f"[ENTRANT] {numero}",
        message=f"Appel entrant de {numero}",
        statut=Notification.Statut.ENVOYE,
        date_envoi=timezone.now(),
    )

    return Response({'statut': 'reçu'}, status=status.HTTP_200_OK)


# ──────────────────────────────────────────────────────────────────────────────
# Endpoint : alerter des casernes en support (sélection manuelle)
# ──────────────────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_alerter_casernes_support(request, intervention_pk):
    """Envoie un SMS d'alerte support aux casernes sélectionnées manuellement.

    URL : POST /api/interventions/<intervention_pk>/alerter-support/

    Payload attendu :
        { "caserne_ids": [1, 2, 3] }

    Returns:
        Liste des notifications créées avec leur statut.
    """
    intervention = get_object_or_404(Intervention, pk=intervention_pk)

    caserne_ids = request.data.get('caserne_ids', [])
    if not caserne_ids or not isinstance(caserne_ids, list):
        return Response(
            {'erreur': 'Le champ "caserne_ids" doit être une liste non vide d\'identifiants.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    casernes = Caserne.objects.filter(pk__in=caserne_ids, statut=Caserne.Statut.ACTIVE)
    if not casernes.exists():
        return Response(
            {'erreur': 'Aucune caserne active trouvée parmi les identifiants fournis.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    notifications = alerter_casernes_support(intervention, casernes)

    resultats = [
        {
            'caserne': notif.destinataire,
            'statut': notif.get_statut_display(),
            'date_envoi': notif.date_envoi.strftime('%d/%m/%Y %H:%M') if notif.date_envoi else None,
        }
        for notif in notifications
    ]

    nb_succes = sum(1 for n in notifications if n.statut == Notification.Statut.ENVOYE)
    nb_echec = len(notifications) - nb_succes

    return Response({
        'message': f"{nb_succes} SMS envoyé(s) avec succès, {nb_echec} échec(s).",
        'notifications': resultats,
    }, status=status.HTTP_200_OK)
