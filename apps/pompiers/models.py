from django.db import models

from apps.core.models import TimeStampedModel
from apps.casernes.models import Caserne


class Pompier(TimeStampedModel):
    class Grade(models.TextChoices):
        SAPEUR = 'sapeur', 'Sapeur'
        CAPORAL = 'caporal', 'Caporal'
        SERGENT = 'sergent', 'Sergent'
        LIEUTENANT = 'lieutenant', 'Lieutenant'
        CAPITAINE = 'capitaine', 'Capitaine'
        COMMANDANT = 'commandant', 'Commandant'

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    caserne = models.ForeignKey(Caserne, on_delete=models.CASCADE, related_name='pompiers')
    grade = models.CharField(max_length=20, choices=Grade.choices, default=Grade.SAPEUR)
    telephone = models.CharField(max_length=30, blank=True)
    disponible = models.BooleanField(default=True)

    class Meta:
        ordering = ['caserne', 'nom']
        verbose_name = 'Pompier'
        verbose_name_plural = 'Pompiers'

    def __str__(self):
        return f"{self.grade.title()} {self.nom} {self.prenom}"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"
