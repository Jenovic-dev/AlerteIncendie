from django.contrib import admin

from .models import Profile, HistoriqueAction


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'caserne', 'telephone')
    list_filter = ('role', 'caserne')


@admin.register(HistoriqueAction)
class HistoriqueActionAdmin(admin.ModelAdmin):
    list_display = ('action', 'utilisateur', 'date_action')
    list_filter = ('utilisateur',)
    search_fields = ('action', 'details')
    date_hierarchy = 'date_action'
