"""
URL configuration for authentication app.
"""
from django.urls import path
from .views import auth_api, login_view, register_view, profile_view

app_name = 'authentication'

urlpatterns = [
    path('', auth_api, name='auth_api'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('profile/', profile_view, name='profile'),
]
