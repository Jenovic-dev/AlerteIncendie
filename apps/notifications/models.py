from django.db import models

from apps.core.models import TimeStampedModel
from apps.interventions.models import Intervention


class Notification(TimeStampedModel):
    class Type(models.TextChoices):
        SMS = 'sms', 'SMS'
        APPEL = 'appel', 'Appel automatique'
        BUZZER = 'buzzer', 'Buzzer'
        GYROPHARE = 'gyrophare', 'Gyrophare'
        VOCAL = 'vocal', 'Message vocal'
        SYSTEME = 'systeme', 'Notification système'

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        ENVOYE = 'envoye', 'Envoyé'
        ECHEC = 'echec', 'Échec'

    intervention = models.ForeignKey(Intervention, null=True, blank=True, on_delete=models.CASCADE, related_name='notifications')
    type_notification = models.CharField(max_length=15, choices=Type.choices)
    destinataire = models.CharField(max_length=150, blank=True)
    message = models.TextField(blank=True)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    date_envoi = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-cree_le']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"{self.get_type_notification_display()} -> {self.destinataire or 'N/A'} ({self.get_statut_display()})"
