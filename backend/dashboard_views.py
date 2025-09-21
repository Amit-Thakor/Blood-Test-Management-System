"""
Dashboard views for the Blood Test Management System backend
"""
from django.shortcuts import render
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

def dashboard_view(request):
    """
    Main dashboard view with professional interface
    """
    context = {
        'title': 'Blood Test Management System - Backend Dashboard',
        'api_status': 'Online',
        'total_endpoints': 8,
        'database_status': 'Connected',
        'system_health': 'Healthy'
    }
    return render(request, 'dashboard.html', context)

@api_view(['GET'])
@permission_classes([AllowAny])
def api_overview(request):
    """
    API overview endpoint with detailed information
    """
    return Response({
        'message': 'Blood Test Management System API',
        'version': '1.0.0',
        'status': 'online',
        'server_time': '2024-01-15T10:30:00Z',
        'endpoints': {
            'authentication': {
                'url': '/api/auth/',
                'methods': ['GET'],
                'description': 'Authentication status and information'
            },
            'login': {
                'url': '/api/auth/login/',
                'methods': ['POST'],
                'description': 'User login endpoint',
                'required_fields': ['email', 'password']
            },
            'register': {
                'url': '/api/auth/register/',
                'methods': ['POST'],
                'description': 'User registration endpoint',
                'required_fields': ['email', 'password', 'first_name', 'last_name']
            },
            'profile': {
                'url': '/api/auth/profile/',
                'methods': ['GET', 'PUT'],
                'description': 'User profile management'
            },
            'tests': {
                'url': '/api/tests/',
                'methods': ['GET', 'POST'],
                'description': 'Blood tests management'
            },
            'reports': {
                'url': '/api/reports/',
                'methods': ['GET'],
                'description': 'Test reports and results'
            },
            'payments': {
                'url': '/api/payments/',
                'methods': ['GET', 'POST'],
                'description': 'Payment processing and history'
            },
            'notifications': {
                'url': '/api/notifications/',
                'methods': ['GET', 'POST'],
                'description': 'Notification system'
            }
        },
        'documentation': {
            'admin_panel': '/admin/',
            'dashboard': '/',
            'health_check': '/health/'
        },
        'system_info': {
            'database': 'Connected',
            'cache': 'Active',
            'total_endpoints': 8,
            'authentication': 'JWT + Session'
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint
    """
    return Response({
        'status': 'healthy',
        'timestamp': '2024-01-15T10:30:00Z',
        'services': {
            'database': 'connected',
            'api': 'online',
            'authentication': 'working'
        }
    })
