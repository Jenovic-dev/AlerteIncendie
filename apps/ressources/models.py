from django.db import models

from apps.core.models import TimeStampedModel
from apps.casernes.models import Caserne


class RessourceHydraulique(TimeStampedModel):
    class Type(models.TextChoices):
        CITERNE = 'citerne', 'Citerne'
        RESERVOIR = 'reservoir', 'Réservoir'
        RIVIERE = 'riviere', 'Rivière'
        BORNE_INCENDIE = 'borne', 'Borne incendie'

    nom = models.CharField(max_length=150)
    type_ressource = models.CharField(max_length=15, choices=Type.choices)
    caserne = models.ForeignKey(Caserne, null=True, blank=True, on_delete=models.SET_NULL, related_name='ressources_hydrauliques')
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    capacite_litres = models.PositiveIntegerField(null=True, blank=True)
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ['nom']
        verbose_name = 'Ressource hydraulique'
        verbose_name_plural = 'Ressources hydrauliques'

    def __str__(self):
        return f"{self.nom} ({self.get_type_ressource_display()})"


class RessourceMaterielle(TimeStampedModel):
    class Type(models.TextChoices):
        MOTOPOMPE = 'motopompe', 'Motopompe'
        TUYAU = 'tuyau', 'Tuyau'
        GENERATEUR = 'generateur', 'Générateur'
        EQUIPEMENT_PROTECTION = 'epi', 'Équipement de protection (EPI)'
        AUTRE = 'autre', 'Autre'

    caserne = models.ForeignKey(Caserne, on_delete=models.CASCADE, related_name='ressources_materielles')
    type_ressource = models.CharField(max_length=15, choices=Type.choices)
    nom = models.CharField(max_length=150)
    quantite_totale = models.PositiveIntegerField(default=0)
    quantite_disponible = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['caserne', 'type_ressource']
        verbose_name = 'Ressource matérielle'
        verbose_name_plural = 'Ressources matérielles'

    def __str__(self):
        return f"{self.nom} - {self.caserne.nom}"
