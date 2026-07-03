"""Déclenchement des notifications locales (alarmes du centre de supervision)
et distantes (SMS / appels automatiques via la passerelle ESP32)."""

import logging

from django.utils import timezone
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .gateway_service import envoyer_sms_gateway, envoyer_appel_gateway
from .models import Notification

logger = logging.getLogger(__name__)


def _broadcast(event_type, data):
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return
    async_to_sync(channel_layer.group_send)(
        'dashboard_supervision',
        {'type': 'dashboard_event', 'data': {'event': event_type, **data}},
    )


def declencher_alarmes_locales(intervention):
    """Active gyrophare, buzzer et message vocal au centre de supervision."""
    alerte = intervention.alerte
    notifications = []
    for type_notif, message in [
        (Notification.Type.GYROPHARE, "Gyrophare activé"),
        (Notification.Type.BUZZER, "Buzzer activé"),
        (Notification.Type.VOCAL, f"Alerte {alerte.get_gravite_display()} : {alerte.get_type_incendie_display()} à {alerte.adresse}"),
    ]:
        notifications.append(Notification.objects.create(
            intervention=intervention,
            type_notification=type_notif,
            destinataire="Centre de supervision",
            message=message,
            statut=Notification.Statut.ENVOYE,
            date_envoi=timezone.now(),
        ))

    _broadcast('alarme_locale', {
        'intervention_id': intervention.pk,
        'alerte_id': alerte.pk,
        'gravite': alerte.gravite,
        'message': f"Nouvelle alerte {alerte.get_gravite_display()} - {alerte.adresse}",
    })
    return notifications


def envoyer_notifications_distantes(intervention):
    """Envoie un SMS + appel vocal à la caserne affectée via la passerelle ESP32.

    - SMS réel envoyé via gateway → caserne affectée
    - Appel vocal réel déclenché via gateway → caserne affectée
    - Résultat (succès/échec) enregistré en base de données
    - Broadcast WebSocket pour le dashboard en temps réel
    """
    alerte = intervention.alerte
    caserne = intervention.caserne
    notifications = []

    # ── 1. SMS au responsable de la caserne affectée ─────────────────────────
    message_sms = (
        f"[FireWatch] ALERTE INCENDIE #{alerte.pk}\n"
        f"Type : {alerte.get_type_incendie_display()}\n"
        f"Gravité : {alerte.get_gravite_display()}\n"
        f"Adresse : {alerte.adresse}\n"
        f"Votre caserne ({caserne.nom}) a été mobilisée. Intervenez immédiatement."
    )
    succes_sms = envoyer_sms_gateway(caserne.telephone, message_sms)
    notifications.append(Notification.objects.create(
        intervention=intervention,
        type_notification=Notification.Type.SMS,
        destinataire=f"{caserne.nom} – {caserne.responsable} ({caserne.telephone})",
        message=message_sms,
        statut=Notification.Statut.ENVOYE if succes_sms else Notification.Statut.ECHEC,
        date_envoi=timezone.now(),
    ))
    if succes_sms:
        logger.info("[NOTIFICATIONS] SMS envoyé à la caserne %s (%s)", caserne.nom, caserne.telephone)
    else:
        logger.warning("[NOTIFICATIONS] Échec SMS vers caserne %s (%s)", caserne.nom, caserne.telephone)

    # ── 2. Appel vocal vers la caserne affectée ───────────────────────────────
    succes_appel = envoyer_appel_gateway(caserne.telephone)
    notifications.append(Notification.objects.create(
        intervention=intervention,
        type_notification=Notification.Type.APPEL,
        destinataire=f"{caserne.nom} – {caserne.telephone}",
        message=f"Appel automatique : intervention requise à {alerte.adresse}.",
        statut=Notification.Statut.ENVOYE if succes_appel else Notification.Statut.ECHEC,
        date_envoi=timezone.now(),
    ))
    if succes_appel:
        logger.info("[NOTIFICATIONS] Appel lancé vers la caserne %s (%s)", caserne.nom, caserne.telephone)
    else:
        logger.warning("[NOTIFICATIONS] Échec appel vers caserne %s (%s)", caserne.nom, caserne.telephone)

    # ── 3. Broadcast WebSocket pour le dashboard ──────────────────────────────
    _broadcast('notification_distante', {
        'intervention_id': intervention.pk,
        'caserne': caserne.nom,
        'telephone': caserne.telephone,
        'sms_ok': succes_sms,
        'appel_ok': succes_appel,
    })
    return notifications


def alerter_casernes_support(intervention, casernes_support):
    """Envoie un SMS d'information aux casernes sélectionnées en support.

    Args:
        intervention:    L'objet Intervention principal.
        casernes_support: QuerySet ou liste d'objets Caserne à alerter.

    Returns:
        Liste de Notification créées.
    """
    alerte = intervention.alerte
    caserne_principale = intervention.caserne
    notifications = []

    message_support = (
        f"[FireWatch] ALERTE SUPPORT #{alerte.pk}\n"
        f"Type : {alerte.get_type_incendie_display()} – {alerte.get_gravite_display()}\n"
        f"Adresse : {alerte.adresse}\n"
        f"Caserne principale : {caserne_principale.nom}\n"
        f"Votre caserne est identifiée comme support. Restez en alerte."
    )

    for caserne in casernes_support:
        if caserne.pk == caserne_principale.pk:
            continue  # Ne pas alerter la caserne déjà mobilisée
        succes = envoyer_sms_gateway(caserne.telephone, message_support)
        notif = Notification.objects.create(
            intervention=intervention,
            type_notification=Notification.Type.SMS,
            destinataire=f"[SUPPORT] {caserne.nom} – {caserne.responsable} ({caserne.telephone})",
            message=message_support,
            statut=Notification.Statut.ENVOYE if succes else Notification.Statut.ECHEC,
            date_envoi=timezone.now(),
        )
        notifications.append(notif)
        if succes:
            logger.info("[NOTIFICATIONS] SMS support envoyé à %s (%s)", caserne.nom, caserne.telephone)
        else:
            logger.warning("[NOTIFICATIONS] Échec SMS support vers %s (%s)", caserne.nom, caserne.telephone)

    if notifications:
        _broadcast('notification_support', {
            'intervention_id': intervention.pk,
            'nb_casernes_support': len(notifications),
        })
    return notifications
