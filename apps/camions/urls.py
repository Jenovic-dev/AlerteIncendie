from django.urls import path

from . import views

app_name = 'camions'

urlpatterns = [
    path('', views.liste, name='liste'),
]
