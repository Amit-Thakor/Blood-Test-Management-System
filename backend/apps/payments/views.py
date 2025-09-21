"""
Views for payments app.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

@api_view(['GET'])
@permission_classes([AllowAny])
def payments_api(request):
    return Response({
        'message': 'Payments API is working',
        'status': 'online',
        'payment_methods': [
            'Credit/Debit Cards',
            'UPI Payments',
            'Net Banking',
            'Digital Wallets'
        ],
        'features': [
            'Secure transactions',
            'Instant confirmation',
            'Refund support',
            'Payment history'
        ]
    })
