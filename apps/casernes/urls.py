from django.urls import path

from . import views

app_name = 'casernes'

urlpatterns = [
    path('', views.liste, name='liste'),
    path('<int:pk>/', views.detail, name='detail'),
]
