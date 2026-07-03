from django.contrib import admin

from .models import Camion


@admin.register(Camion)
class CamionAdmin(admin.ModelAdmin):
    list_display = ('numero', 'caserne', 'type_camion', 'conducteur', 'etat', 'mqtt_active', 'mqtt_topic', 'niveau_carburant')
    list_filter = ('caserne', 'type_camion', 'etat', 'mqtt_active')
    search_fields = ('numero', 'mqtt_topic')
    fieldsets = (
        (None, {
            'fields': ('numero', 'caserne', 'type_camion', 'conducteur', 'etat')
        }),
        ('MQTT', {
            'fields': ('mqtt_active', 'mqtt_topic'),
        }),
        ('Etat technique', {
            'fields': ('latitude', 'longitude', 'niveau_carburant', 'capacite_eau_litres'),
        }),
    )
