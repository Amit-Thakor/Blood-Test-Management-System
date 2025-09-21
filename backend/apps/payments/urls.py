"""
URL configuration for payments app.
"""
from django.urls import path
from .views import payments_api

app_name = 'payments'

urlpatterns = [
    path('', payments_api, name='payments_api'),
]
