from django.db import models

from apps.core.models import TimeStampedModel


class Caserne(TimeStampedModel):
    class Statut(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'

    nom = models.CharField(max_length=150)
    adresse = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=30, decimal_places=6)
    longitude = models.DecimalField(max_digits=30, decimal_places=6)
    responsable = models.CharField(max_length=150)
    telephone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.ACTIVE)

    class Meta:
        ordering = ['nom']
        verbose_name = 'Caserne'
        verbose_name_plural = 'Casernes'

    def __str__(self):
        return self.nom

    @property
    def nombre_camions(self):
        return self.camions.count()

    @property
    def nombre_camions_disponibles(self):
        return self.camions.filter(etat='disponible').count()

    @property
    def nombre_pompiers(self):
        return self.pompiers.count()

    @property
    def nombre_pompiers_disponibles(self):
        return self.pompiers.filter(disponible=True).count()
