"""Service de communication avec la passerelle ESP32 + SIM800L.

Expose deux fonctions :
  - envoyer_sms_gateway(numero, message) → POST /sms
  - envoyer_appel_gateway(numero)        → POST /appel
"""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def _post(endpoint: str, payload: dict) -> bool:
    """Effectue un POST HTTP vers la gateway et retourne True en cas de succès."""
    url = f"{settings.GATEWAY_URL.rstrip('/')}{endpoint}"
    try:
        response = requests.post(
            url,
            json=payload,
            timeout=settings.GATEWAY_TIMEOUT,
        )
        if response.status_code == 200:
            logger.info("[GATEWAY] %s → succès (HTTP 200) | payload=%s", url, payload)
            return True
        else:
            logger.warning(
                "[GATEWAY] %s → échec (HTTP %d) | réponse: %s",
                url, response.status_code, response.text[:200],
            )
            return False
    except requests.exceptions.ConnectionError:
        logger.error(
            "[GATEWAY] Impossible de joindre la gateway (%s). "
            "Vérifier que l'ESP32 est connecté au réseau.",
            url,
        )
        return False
    except requests.exceptions.Timeout:
        logger.error("[GATEWAY] Timeout après %ds lors de l'appel à %s", settings.GATEWAY_TIMEOUT, url)
        return False
    except Exception as exc:  # noqa: BLE001
        logger.exception("[GATEWAY] Erreur inattendue lors de l'appel à %s : %s", url, exc)
        return False


def envoyer_sms_gateway(numero: str, message: str) -> bool:
    """Envoie un SMS via la passerelle ESP32.

    Args:
        numero:  Numéro de téléphone destinataire (ex: +243812345678).
        message: Texte du SMS (max ~160 caractères pour un SMS simple).

    Returns:
        True si la gateway a bien accusé réception, False sinon.
    """
    if not numero or not message:
        logger.warning("[GATEWAY] envoyer_sms_gateway appelé avec des paramètres vides.")
        return False
    return _post("/sms", {"numero": numero, "message": message})


def envoyer_appel_gateway(numero: str) -> bool:
    """Déclenche un appel vocal via la passerelle ESP32.

    Args:
        numero: Numéro de téléphone à appeler (ex: +243812345678).

    Returns:
        True si la gateway a bien accusé réception, False sinon.
    """
    if not numero:
        logger.warning("[GATEWAY] envoyer_appel_gateway appelé avec un numéro vide.")
        return False
    return _post("/appel", {"numero": numero})
