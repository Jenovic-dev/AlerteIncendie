from django.urls import path

from . import views

app_name = 'alertes'

urlpatterns = [
    path('', views.liste, name='liste'),
    path('nouvelle/', views.creer, name='creer'),
    path('<int:pk>/', views.detail, name='detail'),
]
