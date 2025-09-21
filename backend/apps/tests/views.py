"""
Views for tests app.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
def test_api(request):
    return Response({
        'message': 'Tests API is working',
        'status': 'online',
        'available_tests': [
            'Complete Blood Count (CBC)',
            'Diabetes Panel',
            'Thyroid Function Test',
            'Lipid Profile',
            'Liver Function Test',
            'Kidney Function Test'
        ],
        'features': [
            'Home collection available',
            'Results within 24-48 hours',
            'Digital reports',
            'Expert analysis'
        ]
    })
