from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('asignacion/', views.parking_assignment, name='parking_assignment'),
    
    # API Endpoints
    path('api/residentes/<int:residente_id>/vehiculos/', views.residente_vehiculos_api, name='residente_vehiculos_api'),
]