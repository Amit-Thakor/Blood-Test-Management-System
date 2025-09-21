"""
URL configuration for reports app.
"""
from django.urls import path
from .views import reports_api

app_name = 'reports'

urlpatterns = [
    path('', reports_api, name='reports_api'),
]
