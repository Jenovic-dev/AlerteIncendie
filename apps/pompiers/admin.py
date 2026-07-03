from django.contrib import admin

from .models import Pompier


@admin.register(Pompier)
class PompierAdmin(admin.ModelAdmin):
    list_display = ('nom_complet', 'grade', 'caserne', 'telephone', 'disponible')
    list_filter = ('caserne', 'grade', 'disponible')
    search_fields = ('nom', 'prenom')
