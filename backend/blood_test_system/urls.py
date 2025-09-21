"""
URL configuration for blood_test_system project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from simple_auth import login_api, register_api, profile_api, auth_test
from dashboard_views import dashboard_view, api_overview, health_check

urlpatterns = [
    # Root URL - Dashboard
    path('', dashboard_view, name='dashboard'),
    
    # API Overview
    path('api/', api_overview, name='api_overview'),
    path('health/', health_check, name='health_check'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API Endpoints
    # path('api/auth/', include('apps.authentication.urls')),
    path('api/auth/login/', login_api, name='api_login'),
    path('api/auth/register/', register_api, name='api_register'),
    path('api/auth/profile/', profile_api, name='api_profile'),
    path('api/auth/', auth_test, name='api_auth_test'),
    path('api/tests/', include('apps.tests.urls')),
    path('api/reports/', include('apps.reports.urls')),
    path('api/payments/', include('apps.payments.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
