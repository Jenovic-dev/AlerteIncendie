from django.db import models

from apps.core.models import TimeStampedModel
from apps.alertes.models import AlerteIncendie
from apps.casernes.models import Caserne
from apps.camions.models import Camion
from apps.pompiers.models import Pompier


class Intervention(TimeStampedModel):
    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        AFFECTEE = 'affectee', 'Affectée'
        EN_ROUTE = 'en_route', 'En route'
        EN_COURS = 'en_cours', 'Intervention en cours'
        TERMINEE = 'terminee', 'Terminée'

    alerte = models.OneToOneField(AlerteIncendie, on_delete=models.CASCADE, related_name='intervention')
    caserne = models.ForeignKey(Caserne, on_delete=models.PROTECT, related_name='interventions')
    camions = models.ManyToManyField(Camion, blank=True, related_name='interventions')
    pompiers = models.ManyToManyField(Pompier, blank=True, related_name='interventions')

    score_decisionnel = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    justification = models.TextField(blank=True)
    temps_estime_minutes = models.PositiveIntegerField(null=True, blank=True)

    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    heure_depart = models.DateTimeField(null=True, blank=True)
    heure_arrivee = models.DateTimeField(null=True, blank=True)
    heure_fin = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-cree_le']
        verbose_name = 'Intervention'
        verbose_name_plural = 'Interventions'

    def __str__(self):
        return f"Intervention #{self.pk} - {self.caserne.nom}"

    @property
    def temps_intervention(self):
        if self.heure_depart and self.heure_fin:
            return self.heure_fin - self.heure_depart
        return None
