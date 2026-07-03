from django.db import models

from apps.core.models import TimeStampedModel


class AlerteIncendie(TimeStampedModel):
    class TypeIncendie(models.TextChoices):
        BOIS = 'bois', 'Feu de bois'
        FORET = 'foret', 'Feu de forêt'
        ESSENCE = 'essence', "Feu d'essence / hydrocarbures"
        PAPIERS = 'papiers', 'Feu de papiers / matières solides'
        ELECTRIQUE = 'electrique', 'Feu électrique'
        CHIMIQUE = 'chimique', 'Feu chimique'
        HABITATION = 'habitation', 'Feu de bâtiment / habitation'
        AUTRE = 'autre', 'Autre'

    class Gravite(models.TextChoices):
        FAIBLE = 'faible', 'Faible'
        MOYEN = 'moyen', 'Moyen'
        ELEVE = 'eleve', 'Élevé'
        CRITIQUE = 'critique', 'Critique'

    class Statut(models.TextChoices):
        NOUVELLE = 'nouvelle', 'Nouvelle'
        EN_COURS = 'en_cours', 'En cours de traitement'
        AFFECTEE = 'affectee', 'Affectée'
        RESOLUE = 'resolue', 'Résolue'
        ANNULEE = 'annulee', 'Annulée'

    type_incendie = models.CharField(max_length=15, choices=TypeIncendie.choices, default=TypeIncendie.AUTRE)
    gravite = models.CharField(max_length=10, choices=Gravite.choices, default=Gravite.MOYEN)
    adresse = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=30, decimal_places=6)
    longitude = models.DecimalField(max_digits=30, decimal_places=6)
    description = models.TextField(blank=True)
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.NOUVELLE)
    date_heure = models.DateTimeField(auto_now_add=True)
    declarant_nom = models.CharField(max_length=150, blank=True)
    declarant_telephone = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ['-date_heure']
        verbose_name = 'Alerte incendie'
        verbose_name_plural = 'Alertes incendie'

    def __str__(self):
        return f"#{self.pk} - {self.get_type_incendie_display()} ({self.get_gravite_display()})"

    @property
    def couleur_gravite(self):
        return {
            self.Gravite.FAIBLE: '#22C55E',
            self.Gravite.MOYEN: '#EAB308',
            self.Gravite.ELEVE: '#F97316',
            self.Gravite.CRITIQUE: '#DC2626',
        }.get(self.gravite, '#2563EB')
