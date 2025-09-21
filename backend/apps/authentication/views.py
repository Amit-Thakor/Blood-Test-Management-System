"""
Views for authentication app.
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.models import User

@api_view(['GET'])
def auth_api(request):
    return Response({'message': 'Authentication API is working'})

@api_view(['POST'])
def login_view(request):
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({
            'error': 'Email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # For now, return a mock response
    return Response({
        'message': 'Login successful',
        'user': {
            'id': 1,
            'email': email,
            'first_name': 'Demo',
            'last_name': 'User',
            'role': 'patient'
        },
        'tokens': {
            'access': 'mock-access-token',
            'refresh': 'mock-refresh-token'
        }
    })

@api_view(['POST'])
def register_view(request):
    return Response({
        'message': 'Registration successful',
        'user': {
            'id': 1,
            'email': request.data.get('email', 'demo@example.com'),
            'first_name': request.data.get('first_name', 'Demo'),
            'last_name': request.data.get('last_name', 'User'),
            'role': 'patient'
        },
        'tokens': {
            'access': 'mock-access-token',
            'refresh': 'mock-refresh-token'
        }
    })

@api_view(['GET'])
def profile_view(request):
    return Response({
        'data': {
            'id': 1,
            'email': 'demo@example.com',
            'first_name': 'Demo',
            'last_name': 'User',
            'role': 'patient'
        }
    })
