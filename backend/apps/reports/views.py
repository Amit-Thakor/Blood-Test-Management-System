"""
Views for reports app.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
def reports_api(request):
    return Response({
        'message': 'Reports API is working',
        'status': 'online',
        'report_types': [
            'PDF Reports',
            'Digital Analysis',
            'Trend Charts',
            'Historical Data'
        ],
        'features': [
            'Instant download',
            'Secure access',
            'Mobile friendly',
            'Doctor annotations'
        ]
    })
