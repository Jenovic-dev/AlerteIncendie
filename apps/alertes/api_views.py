from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.core.models import HistoriqueAction
from apps.interventions.models import Intervention
from apps.interventions.services import selectionner_caserne
from apps.notifications.services import declencher_alarmes_locales, envoyer_notifications_distantes

from .models import AlerteIncendie
from .serializers import AlerteIncendieSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def api_creer_alerte(request):
    serializer = AlerteIncendieSerializer(data=request.data)
    if serializer.is_valid():
        alerte = serializer.save()

        resultat = selectionner_caserne(alerte)
        if resultat:
            intervention = Intervention.objects.create(
                alerte=alerte,
                caserne=resultat['caserne'],
                score_decisionnel=resultat['score'],
                justification=resultat['justification'],
                temps_estime_minutes=resultat['temps_estime_minutes'],
                statut=Intervention.Statut.AFFECTEE,
            )
            alerte.statut = AlerteIncendie.Statut.AFFECTEE
            alerte.save(update_fields=['statut'])

            declencher_alarmes_locales(intervention)
            envoyer_notifications_distantes(intervention)

            HistoriqueAction.objects.create(
                utilisateur=None,
                action="Nouvelle alerte traitée via API Publique",
                details=f"Alerte #{alerte.pk} -> Caserne {resultat['caserne'].nom} (score {resultat['score']}/100)",
            )

            return Response({
                'message': "Alerte reçue et traitée avec succès.",
                'alerte': serializer.data,
                'caserne_affectee': resultat['caserne'].nom,
                'temps_estime': resultat['temps_estime_minutes']
            }, status=status.HTTP_201_CREATED)
        else:
            HistoriqueAction.objects.create(
                utilisateur=None,
                action="Alerte API enregistrée sans caserne",
                details=f"Alerte #{alerte.pk} mais aucune caserne disponible.",
            )
            return Response({
                'message': "Alerte enregistrée, mais aucune caserne n'a pu être affectée automatiquement.",
                'alerte': serializer.data
            }, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
