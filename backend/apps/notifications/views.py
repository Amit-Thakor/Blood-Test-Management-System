"""
Views for notifications app.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
def notifications_api(request):
    return Response({
        'message': 'Notifications API is working',
        'status': 'online',
        'notification_types': [
            'Test Results',
            'Appointment Reminders',
            'Payment Confirmations',
            'Health Tips'
        ],
        'delivery_methods': [
            'Email notifications',
            'SMS alerts',
            'In-app notifications',
            'Push notifications'
        ]
    })
