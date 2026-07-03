import json
import logging

from decouple import config
from django.core.management.base import BaseCommand, CommandError

from apps.camions.services import update_camion_from_mqtt

try:
    import paho.mqtt.client as mqtt
except ImportError as exc:  # pragma: no cover - dep manquante au runtime
    mqtt = None
    mqtt_import_error = exc
else:
    mqtt_import_error = None

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Ecoute MQTT et met a jour les camions depuis les messages recu(s)."

    def add_arguments(self, parser):
        parser.add_argument(
            '--broker-host',
            default=config('MQTT_BROKER_HOST', default='localhost'),
            help='Adresse du broker MQTT.',
        )
        parser.add_argument(
            '--broker-port',
            type=int,
            default=config('MQTT_BROKER_PORT', default=1883, cast=int),
            help='Port du broker MQTT.',
        )
        parser.add_argument(
            '--topic',
            default=config('MQTT_TRUCK_TOPIC', default='truck/CAMION01/data'),
            help='Topic MQTT a ecouter.',
        )
        parser.add_argument(
            '--keepalive',
            type=int,
            default=config('MQTT_KEEPALIVE', default=60, cast=int),
            help='Intervalle keepalive MQTT en secondes.',
        )

    def handle(self, *args, **options):
        if mqtt is None:
            raise CommandError(
                "paho-mqtt n'est pas installe. Lancez `pip install -r requirements.txt` "
                "ou ajoutez la dependance avant de demarrer le listener."
            ) from mqtt_import_error

        broker_host = options['broker_host']
        broker_port = options['broker_port']
        topic = options['topic']
        keepalive = options['keepalive']

        client = mqtt.Client(client_id='firewatch-camions-listener')

        def on_connect(client, userdata, flags, rc, properties=None):
            if rc != 0:
                raise ConnectionError(f"Connexion MQTT echouee avec le code {rc}")
            client.subscribe(topic)
            self.stdout.write(self.style.SUCCESS(f"Connecte a {broker_host}:{broker_port} sur {topic}"))

        def on_message(client, userdata, msg):
            try:
                payload = json.loads(msg.payload.decode('utf-8'))
                camion = update_camion_from_mqtt(msg.topic, payload)
                if camion is not None:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f"[MQTT] {camion.numero} -> lat={camion.latitude}, lng={camion.longitude}, "
                            f"capacite_eau_litres={camion.capacite_eau_litres}"
                        )
                    )
            except Exception as exc:  # pragma: no cover - log runtime
                logger.exception("Erreur lors du traitement MQTT pour %s", msg.topic)
                self.stderr.write(self.style.ERROR(f"[MQTT] {msg.topic}: {exc}"))

        def on_disconnect(client, userdata, rc, properties=None):
            if rc != 0:
                logger.warning("Deconnexion MQTT inattendue (code=%s)", rc)

        client.on_connect = on_connect
        client.on_message = on_message
        client.on_disconnect = on_disconnect

        self.stdout.write(self.style.WARNING("Demarrage du listener MQTT..."))
        client.connect(broker_host, broker_port, keepalive)
        client.loop_forever()
