from django.contrib import admin

from .models import RessourceHydraulique, RessourceMaterielle


@admin.register(RessourceHydraulique)
class RessourceHydrauliqueAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type_ressource', 'caserne', 'capacite_litres', 'disponible')
    list_filter = ('type_ressource', 'disponible', 'caserne')
    search_fields = ('nom',)


@admin.register(RessourceMaterielle)
class RessourceMaterielleAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type_ressource', 'caserne', 'quantite_disponible', 'quantite_totale')
    list_filter = ('type_ressource', 'caserne')
    search_fields = ('nom',)
