from django.contrib import admin

from .models import Intervention


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ('id', 'alerte', 'caserne', 'statut', 'score_decisionnel', 'temps_estime_minutes', 'cree_le')
    list_filter = ('statut', 'caserne')
    search_fields = ('alerte__adresse',)
    filter_horizontal = ('camions', 'pompiers')
