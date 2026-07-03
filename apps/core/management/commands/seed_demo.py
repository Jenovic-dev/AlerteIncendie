from django.core.management.base import BaseCommand

from apps.casernes.models import Caserne
from apps.camions.models import Camion
from apps.pompiers.models import Pompier
from apps.ressources.models import RessourceHydraulique, RessourceMaterielle


class Command(BaseCommand):
    help = "Initialise des donnees de demonstration (casernes, camions, pompiers, ressources) autour de Kinshasa."

    def handle(self, *args, **options):
        casernes_data = [
            {'nom': 'Caserne Centrale Gombe', 'adresse': 'Avenue Tombalbaye, Gombe, Kinshasa',
             'latitude': -4.3119, 'longitude': 15.3120, 'responsable': 'Cdt. Mbala Jean',
             'telephone': '+243810000001', 'email': 'gombe@firewatch.cd'},
            {'nom': 'Caserne Limete', 'adresse': 'Boulevard Lumumba, Limete, Kinshasa',
             'latitude': -4.3450, 'longitude': 15.3450, 'responsable': 'Cdt. Tshibangu Paul',
             'telephone': '+243810000002', 'email': 'limete@firewatch.cd'},
            {'nom': 'Caserne Ngaliema', 'adresse': 'Route de Matadi, Ngaliema, Kinshasa',
             'latitude': -4.3550, 'longitude': 15.2400, 'responsable': 'Cdt. Kalala Sarah',
             'telephone': '+243810000003', 'email': 'ngaliema@firewatch.cd'},
        ]

        casernes = []
        for data in casernes_data:
            caserne, _ = Caserne.objects.get_or_create(nom=data['nom'], defaults=data)
            casernes.append(caserne)

        grades = [Pompier.Grade.SAPEUR, Pompier.Grade.CAPORAL, Pompier.Grade.SERGENT, Pompier.Grade.LIEUTENANT]
        for i, caserne in enumerate(casernes):
            for j in range(5):
                Pompier.objects.get_or_create(
                    nom=f"Pompier{i}{j}", prenom=f"Agent{j}", caserne=caserne,
                    defaults={'grade': grades[j % len(grades)], 'telephone': f"+24381100{i}{j}0",
                              'disponible': j != 4}
                )

        types_camion = [Camion.Type.FOURGON_POMPE_TONNE, Camion.Type.CITERNE, Camion.Type.ECHELLE]
        for i, caserne in enumerate(casernes):
            for j in range(3):
                Camion.objects.get_or_create(
                    numero=f"CAM-{i+1}-{j+1}",
                    defaults={
                        'caserne': caserne,
                        'type_camion': types_camion[j % len(types_camion)],
                        'etat': Camion.Etat.MAINTENANCE if j == 2 else Camion.Etat.DISPONIBLE,
                        'latitude': float(caserne.latitude) + 0.002 * j,
                        'longitude': float(caserne.longitude) + 0.002 * j,
                        'niveau_carburant': 90 - j * 15,
                        'capacite_eau_litres': 3000,
                    }
                )

        for i, caserne in enumerate(casernes):
            RessourceHydraulique.objects.get_or_create(
                nom=f"Citerne {caserne.nom}",
                defaults={
                    'type_ressource': RessourceHydraulique.Type.CITERNE,
                    'caserne': caserne,
                    'latitude': float(caserne.latitude) + 0.001,
                    'longitude': float(caserne.longitude) - 0.001,
                    'capacite_litres': 10000,
                    'disponible': True,
                }
            )
            RessourceMaterielle.objects.get_or_create(
                nom=f"Motopompes {caserne.nom}", caserne=caserne,
                defaults={'type_ressource': RessourceMaterielle.Type.MOTOPOMPE, 'quantite_totale': 4, 'quantite_disponible': 3}
            )
            RessourceMaterielle.objects.get_or_create(
                nom=f"Equipements de protection {caserne.nom}", caserne=caserne,
                defaults={'type_ressource': RessourceMaterielle.Type.EQUIPEMENT_PROTECTION, 'quantite_totale': 20, 'quantite_disponible': 15}
            )

        # Riviere du fleuve Congo comme point d'eau independant
        RessourceHydraulique.objects.get_or_create(
            nom="Fleuve Congo - Quai de Gombe",
            defaults={
                'type_ressource': RessourceHydraulique.Type.RIVIERE,
                'latitude': -4.2980, 'longitude': 15.3000,
                'disponible': True,
            }
        )

        self.stdout.write(self.style.SUCCESS("Donnees de demonstration creees avec succes."))
