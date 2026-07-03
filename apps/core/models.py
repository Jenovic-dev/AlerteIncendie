from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    cree_le = models.DateTimeField(auto_now_add=True)
    modifie_le = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Profile(models.Model):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        SUPERVISEUR = 'superviseur', 'Superviseur'
        OPERATEUR = 'operateur', 'Opérateur'
        CASERNE = 'caserne', 'Responsable de caserne'

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.OPERATEUR)
    telephone = models.CharField(max_length=30, blank=True)
    caserne = models.ForeignKey('casernes.Caserne', null=True, blank=True, on_delete=models.SET_NULL, related_name='utilisateurs')

    def __str__(self):
        return f"{self.user.get_username()} ({self.get_role_display()})"


class HistoriqueAction(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='actions')
    action = models.CharField(max_length=255)
    details = models.TextField(blank=True)
    date_action = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_action']
        verbose_name = "Historique d'action"
        verbose_name_plural = "Historique des actions"

    def __str__(self):
        return f"{self.action} - {self.date_action:%Y-%m-%d %H:%M}"
