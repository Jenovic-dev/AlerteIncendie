from django.urls import path

from . import views

app_name = 'pompiers'

urlpatterns = [
    path('', views.liste, name='liste'),
]
