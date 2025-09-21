"""
URL configuration for tests app.
"""
from django.urls import path
from .views import test_api

app_name = 'tests'

urlpatterns = [
    path('', test_api, name='test_api'),
]
