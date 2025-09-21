"""
Simple authentication views for the Blood Test Management System
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

@api_view(['POST'])
@permission_classes([AllowAny])
def login_api(request):
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({
            'error': 'Email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Mock successful login
    return Response({
        'message': 'Login successful',
        'user': {
            'id': 1,
            'email': email,
            'first_name': 'Demo',
            'last_name': 'User',
            'role': 'patient',
            'username': email.split('@')[0],
            'is_active': True,
            'is_verified': True
        },
        'tokens': {
            'access': 'mock-access-token-12345',
            'refresh': 'mock-refresh-token-12345'
        }
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def register_api(request):
    email = request.data.get('email')
    
    # Mock successful registration
    return Response({
        'message': 'Registration successful',
        'user': {
            'id': 1,
            'email': email or 'demo@example.com',
            'first_name': request.data.get('first_name', 'Demo'),
            'last_name': request.data.get('last_name', 'User'),
            'role': 'patient',
            'username': request.data.get('username', 'demo'),
            'is_active': True,
            'is_verified': True
        },
        'tokens': {
            'access': 'mock-access-token-12345',
            'refresh': 'mock-refresh-token-12345'
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def profile_api(request):
    return Response({
        'data': {
            'id': 1,
            'email': 'demo@example.com',
            'first_name': 'Demo',
            'last_name': 'User',
            'role': 'patient',
            'username': 'demo',
            'is_active': True,
            'is_verified': True
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def auth_test(request):
    return Response({'message': 'Auth API is working'})
