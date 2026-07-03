from django.contrib import admin

from .models import Caserne


@admin.register(Caserne)
class CaserneAdmin(admin.ModelAdmin):
    list_display = ('nom', 'adresse', 'responsable', 'telephone', 'statut', 'nombre_camions', 'nombre_pompiers')
    list_filter = ('statut',)
    search_fields = ('nom', 'adresse', 'responsable')
