from django.db import models

from apps.core.models import TimeStampedModel
from apps.casernes.models import Caserne
from apps.pompiers.models import Pompier


class Camion(TimeStampedModel):
    class Type(models.TextChoices):
        FOURGON_POMPE_TONNE = 'fpt', 'Fourgon Pompe-Tonne (FPT)'
        CITERNE = 'ccgc', 'Camion-Citerne (CCGC)'
        ECHELLE = 'eppl', 'Échelle Pivotante (EPPL)'
        SECOURS = 'vsav', 'Véhicule de Secours (VSAV)'
        AUTRE = 'autre', 'Autre'

    class Etat(models.TextChoices):
        DISPONIBLE = 'disponible', 'Disponible'
        EN_MISSION = 'en_mission', 'En mission'
        MAINTENANCE = 'maintenance', 'Maintenance'

    numero = models.CharField(max_length=50, unique=True)
    caserne = models.ForeignKey(Caserne, on_delete=models.CASCADE, related_name='camions')
    type_camion = models.CharField(max_length=10, choices=Type.choices, default=Type.FOURGON_POMPE_TONNE)
    conducteur = models.ForeignKey(Pompier, null=True, blank=True, on_delete=models.SET_NULL, related_name='camions_conduits')
    etat = models.CharField(max_length=15, choices=Etat.choices, default=Etat.DISPONIBLE)
    latitude = models.DecimalField(max_digits=30, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=30, decimal_places=6, null=True, blank=True)
    niveau_carburant = models.PositiveSmallIntegerField(default=100, help_text="Niveau de carburant en %")
    capacite_eau_litres = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    mqtt_active = models.BooleanField(default=False, help_text="Autorise la reception des donnees MQTT")
    mqtt_topic = models.CharField(
        max_length=100,
        blank=True,
        help_text="Topic MQTT du camion. Laisse vide pour utiliser truck/<numero>/data.",
    )

    class Meta:
        ordering = ['caserne', 'numero']
        verbose_name = 'Camion'
        verbose_name_plural = 'Camions'

    def __str__(self):
        return f"{self.numero} ({self.caserne.nom})"

    @property
    def mqtt_topic_effectif(self):
        return self.mqtt_topic or f"truck/{self.numero}/data"
