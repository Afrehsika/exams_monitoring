from django.urls import path
from . import views

urlpatterns = [
    path('upload_snapshot/', views.upload_snapshot, name='upload_snapshot'),
    path('log_event/', views.log_event, name='log_event'),
    path('dashboard/', views.dashboard, name='dashboard'),
]
