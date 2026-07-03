import logging
from decimal import Decimal, InvalidOperation

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Camion

logger = logging.getLogger(__name__)

DEFAULT_TRUCK_TOPIC_TEMPLATE = "truck/{numero}/data"


def _to_decimal(value, field_name):
    try:
        return Decimal(str(value))
    except (TypeError, InvalidOperation) as exc:
        raise ValueError(f"Valeur invalide pour {field_name}: {value!r}") from exc


def _serialize_camion(camion):
    return {
        'numero': camion.numero,
        'latitude': float(camion.latitude) if camion.latitude is not None else None,
        'longitude': float(camion.longitude) if camion.longitude is not None else None,
        'capacite_eau_litres': float(camion.capacite_eau_litres),
        'etat': camion.etat,
        'caserne': camion.caserne.nom,
        'mqtt_active': camion.mqtt_active,
        'mqtt_topic': camion.mqtt_topic or get_camion_mqtt_topic(camion),
    }


def get_camion_mqtt_topic(camion):
    if camion.mqtt_topic:
        return camion.mqtt_topic
    return DEFAULT_TRUCK_TOPIC_TEMPLATE.format(numero=camion.numero)


def resolve_camion_for_topic(topic):
    for camion in Camion.objects.select_related('caserne').filter(mqtt_active=True):
        if get_camion_mqtt_topic(camion) == topic:
            return camion
    return None


def _broadcast_camion_update(camion):
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return

    async_to_sync(channel_layer.group_send)(
        'dashboard_supervision',
        {
            'type': 'dashboard_event',
            'data': {
                'event': 'truck_updated',
                'truck': _serialize_camion(camion),
            },
        },
    )


def update_camion_from_mqtt(topic, payload):
    if isinstance(payload, (bytes, bytearray)):
        raise ValueError("Le payload MQTT doit deja etre decode en JSON")

    try:
        lat = _to_decimal(payload['lat'], 'lat')
        lng = _to_decimal(payload['lng'], 'lng')
        water_dist = _to_decimal(payload['water_dist'], 'water_dist')
    except KeyError as exc:
        raise ValueError(f"Cle manquante dans le payload MQTT: {exc.args[0]}") from exc

    camion = resolve_camion_for_topic(topic)
    if camion is None:
        logger.warning("Aucun camion trouve pour le topic MQTT %s", topic)
        return None

    camion.latitude = lat
    camion.longitude = lng
    camion.capacite_eau_litres = water_dist
    camion.save()

    logger.info(
        "Camion %s mis a jour via MQTT: lat=%s lng=%s capacite_eau_litres=%s",
        camion.numero,
        camion.latitude,
        camion.longitude,
        camion.capacite_eau_litres,
    )
    _broadcast_camion_update(camion)
    return camion
