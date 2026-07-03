from django.contrib import admin

from .models import AlerteIncendie


@admin.register(AlerteIncendie)
class AlerteIncendieAdmin(admin.ModelAdmin):
    list_display = ('id', 'type_incendie', 'gravite', 'adresse', 'statut', 'date_heure')
    list_filter = ('type_incendie', 'gravite', 'statut')
    search_fields = ('adresse', 'description', 'declarant_nom')
    date_hierarchy = 'date_heure'
