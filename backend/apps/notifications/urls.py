"""
URL configuration for notifications app.
"""
from django.urls import path
from .views import notifications_api

app_name = 'notifications'

urlpatterns = [
    path('', notifications_api, name='notifications_api'),
]
