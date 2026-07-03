from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'type_notification', 'destinataire', 'intervention', 'statut', 'date_envoi')
    list_filter = ('type_notification', 'statut')
    search_fields = ('destinataire', 'message')
