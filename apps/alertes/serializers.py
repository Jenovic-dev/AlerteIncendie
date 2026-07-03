from rest_framework import serializers
from .models import AlerteIncendie

class AlerteIncendieSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlerteIncendie
        fields = [
            'id', 'type_incendie', 'gravite', 'adresse',
            'latitude', 'longitude', 'description',
            'declarant_nom', 'declarant_telephone',
            'statut', 'date_heure'
        ]
        read_only_fields = ['id', 'statut', 'date_heure']
