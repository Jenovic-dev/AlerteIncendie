from django.test import TestCase, Client
from django.urls import reverse

class APITestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_create_alert_api(self):
        url = reverse('api_creer_alerte')
        data = {
            'type_alerte': 'incendie',
            'latitude': 48.8566,
            'longitude': 2.3522,
            'description': 'Test alert',
            'telephone': '0800000000'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertIn('alerte_id', response.json())
