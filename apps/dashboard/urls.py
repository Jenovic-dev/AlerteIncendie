from django.urls import path

from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('carte/', views.carte, name='carte'),
    path('parametres/', views.parametres, name='parametres'),
]
