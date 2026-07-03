"""
URL configuration for firewatch project.
"""
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from apps.alertes.api_views import api_creer_alerte
from apps.notifications.api_views import (
    webhook_sms_recu,
    webhook_appel_entrant,
    api_alerter_casernes_support,
)

urlpatterns = [
    path('admin/', admin.site.urls),

    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('', include('apps.dashboard.urls')),
    path('alertes/', include('apps.alertes.urls')),
    path('casernes/', include('apps.casernes.urls')),
    path('ressources/', include('apps.ressources.urls')),
    path('camions/', include('apps.camions.urls')),
    path('pompiers/', include('apps.pompiers.urls')),
    path('interventions/', include('apps.interventions.urls')),
    path('rapports/', include('apps.rapports.urls')),
    
    # API Routes
    path('api/alertes/nouvelle/', api_creer_alerte, name='api_creer_alerte'),

    # Webhooks recus depuis la passerelle ESP32 (SIM800L)
    path('api/sms-recu/', webhook_sms_recu, name='api_sms_recu'),
    path('api/appel-entrant/', webhook_appel_entrant, name='api_appel_entrant'),

    # Alertes casernes support (selection manuelle depuis la plateforme)
    path('api/interventions/<int:intervention_pk>/alerter-support/', api_alerter_casernes_support, name='api_alerter_support'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
