# FireWatch — Dashboard Intelligent de Gestion des Alertes Incendies

FireWatch est une application Django de supervision des alertes incendies pour la ville de Kinshasa. Elle reçoit les alertes, calcule automatiquement la caserne la plus adaptée pour intervenir (moteur de décision), déclenche des notifications (locales et distantes), et fournit un tableau de bord de supervision en temps réel.

## Stack technique

- **Backend** : Django 6.0.6 (Python 3.14)
- **Temps réel** : Django Channels + Daphne (ASGI, WebSocket)
- **Frontend** : Django Templates, Bootstrap 5, Bootstrap Icons, Leaflet (carte), Chart.js (graphiques)
- **Base de données** : SQLite (développement) / PostgreSQL (production)
- **Rapports** : export CSV et PDF (reportlab)

## Structure du projet

```
firewatch/          # Configuration du projet (settings, urls, asgi)
apps/
  core/             # Modèles communs (Profile, HistoriqueAction), commande seed_demo
  dashboard/        # Tableau de bord, carte temps réel, paramètres, WebSocket
  alertes/          # Gestion des alertes incendies (création, liste, détail)
  casernes/         # Casernes de pompiers
  camions/          # Camions et véhicules d'intervention
  pompiers/         # Personnel pompier
  ressources/       # Ressources hydrauliques et matérielles
  interventions/    # Interventions + moteur de décision (selectionner_caserne)
  notifications/    # Alarmes locales et notifications distantes (SMS/appel)
  rapports/         # Rapports, export CSV/PDF
templates/          # Templates globaux (base.html, login.html)
static/             # CSS (thème sombre) et JS
```

## Installation

```powershell
cd c:\wamp64\www\Jenovick
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Configuration (`.env`)

Le fichier `.env` à la racine contient :

```
DEBUG=True
SECRET_KEY=...
ALLOWED_HOSTS=localhost,127.0.0.1

# DB_ENGINE=sqlite3 pour le développement local sans PostgreSQL.
# Mettre DB_ENGINE=postgresql et renseigner DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT pour la production.
DB_ENGINE=sqlite3
DB_NAME=firewatch
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

### Base de données

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo   # données de démonstration (casernes, camions, pompiers, ressources autour de Kinshasa)
```

## Lancer le projet

```powershell
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

Ouvrir **http://127.0.0.1:8000/** (redirige vers `/login/`).

> Le projet utilise Django Channels pour le WebSocket de supervision temps réel (`dashboard_supervision`). `runserver` (fourni par Daphne via `[daphne]` dans `manage.py`) sert l'ASGI et gère donc aussi le WebSocket.

## Compte de démonstration

- Utilisateur : `admin`
- Mot de passe : `FireWatch2026!`

## Moteur de décision

`apps/interventions/services.py` → `selectionner_caserne(alerte)` calcule un score (sur 100) pour chaque caserne disponible selon :

- **Distance** (formule de Haversine) — jusqu'à 50 points
- **Camions disponibles** — jusqu'à 20 points
- **Pompiers disponibles** — jusqu'à 15 points
- **Ressources hydrauliques disponibles** — jusqu'à 15 points
- Seuils minimums de camions selon la gravité de l'alerte

La caserne avec le meilleur score est affectée automatiquement à l'intervention, avec justification et temps estimé d'arrivée.

## MQTT camions

FireWatch peut maintenant recevoir les positions et la capacité d'eau des camions via MQTT.

- Dans l'administration du camion, activer `mqtt_active` pour autoriser la réception.
- Le champ `mqtt_topic` est optionnel. S'il est vide, FireWatch utilise `truck/<numero>/data`.
- Champs utilisés : `lat` -> `latitude`, `lng` -> `longitude`, `water_dist` -> `capacite_eau_litres`
- Lancement du listener : `python manage.py run_camion_mqtt_listener`
- Filtre d'abonnement par défaut : `#` via `MQTT_TRUCK_TOPIC_FILTER`

Variables d'environnement utiles :

- `MQTT_BROKER_HOST`
- `MQTT_BROKER_PORT`
- `MQTT_KEEPALIVE`
- `MQTT_TRUCK_TOPIC_FILTER`

## Notifications

`apps/notifications/services.py` :

- `declencher_alarmes_locales()` : gyrophare, buzzer, alarme vocale (diffusées via WebSocket au groupe `dashboard_supervision`)
- `envoyer_notifications_distantes()` : SMS au déclarant, appel automatique à la caserne sélectionnée

## Rapports

- `/rapports/` : historique des alertes avec filtres (dates, caserne, type, gravité, statut)
- `/rapports/export/csv/` et `/rapports/export/pdf/` : export selon les mêmes filtres

## Thème

Thème sombre professionnel défini dans `static/css/style.css` (variables CSS) :

- `#DC2626` — urgence (rouge)
- `#F97316` — alerte (orange)
- `#22C55E` — disponible (vert)
- `#2563EB` — information (bleu)
