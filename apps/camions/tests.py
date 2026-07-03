from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase

from apps.casernes.models import Caserne
from apps.camions.models import Camion
from apps.camions.services import update_camion_from_mqtt


class CamionMqttUpdateTest(TestCase):
    def setUp(self):
        self.caserne = Caserne.objects.create(
            nom='Caserne Centrale',
            adresse='Avenue du Port',
            latitude=Decimal('-4.321000'),
            longitude=Decimal('15.321000'),
            responsable='Chef de caserne',
            telephone='0800000000',
            email='',
        )
        self.camion = Camion.objects.create(
            numero='CAMION01',
            caserne=self.caserne,
            mqtt_active=True,
        )
        self.camion_personnalise = Camion.objects.create(
            numero='CAMION02',
            caserne=self.caserne,
            mqtt_active=True,
            mqtt_topic='fleet/vehicles/CAMION02/location',
        )

    @patch('apps.camions.services._broadcast_camion_update')
    def test_update_from_mqtt_message_uses_default_topic(self, mock_broadcast):
        payload = {
            'lat': -11.719494,
            'lng': 27.468574,
            'alt': 1211.0,
            'speed': 0.5,
            'sats': 12,
            'fix': 1,
            'water_dist': 4.8,
            'water_percent': 80,
        }

        camion = update_camion_from_mqtt('truck/CAMION01/data', payload)

        self.camion.refresh_from_db()
        self.assertEqual(camion.pk, self.camion.pk)
        self.assertEqual(self.camion.latitude, Decimal('-11.719494'))
        self.assertEqual(self.camion.longitude, Decimal('27.468574'))
        self.assertEqual(self.camion.capacite_eau_litres, Decimal('4.80'))
        mock_broadcast.assert_called_once()

    @patch('apps.camions.services._broadcast_camion_update')
    def test_update_from_mqtt_message_uses_custom_topic(self, mock_broadcast):
        payload = {
            'lat': -11.700001,
            'lng': 27.410001,
            'water_dist': 6.25,
        }

        camion = update_camion_from_mqtt('fleet/vehicles/CAMION02/location', payload)

        self.camion_personnalise.refresh_from_db()
        self.assertEqual(camion.pk, self.camion_personnalise.pk)
        self.assertEqual(self.camion_personnalise.latitude, Decimal('-11.700001'))
        self.assertEqual(self.camion_personnalise.longitude, Decimal('27.410001'))
        self.assertEqual(self.camion_personnalise.capacite_eau_litres, Decimal('6.25'))
        mock_broadcast.assert_called_once()
