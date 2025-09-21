"""
Admin configuration for authentication app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, UserProfile, PasswordResetToken


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom User admin configuration.
    """
    list_display = [
        'email', 'username', 'first_name', 'last_name',
        'role', 'is_active', 'is_verified', 'created_at'
    ]
    list_filter = [
        'role', 'is_active', 'is_verified', 'gender',
        'created_at', 'last_login'
    ]
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone_number']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Personal info'), {
            'fields': (
                'first_name', 'last_name', 'phone_number',
                'date_of_birth', 'gender', 'profile_picture'
            )
        }),
        (_('Address'), {
            'fields': (
                'address_line_1', 'address_line_2', 'city',
                'state', 'postal_code', 'country'
            ),
            'classes': ('collapse',)
        }),
        (_('Emergency Contact'), {
            'fields': (
                'emergency_contact_name', 'emergency_contact_phone',
                'emergency_contact_relationship'
            ),
            'classes': ('collapse',)
        }),
        (_('Permissions'), {
            'fields': (
                'role', 'is_active', 'is_verified', 'is_staff',
                'is_superuser', 'groups', 'user_permissions'
            )
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'username', 'first_name', 'last_name',
                'role', 'password1', 'password2'
            ),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    User Profile admin configuration.
    """
    list_display = [
        'user', 'blood_group', 'employee_id',
        'department', 'preferred_language', 'created_at'
    ]
    list_filter = [
        'blood_group', 'department', 'preferred_language',
        'created_at'
    ]
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'employee_id', 'department', 'specialization'
    ]
    
    fieldsets = (
        (_('Medical Information'), {
            'fields': (
                'blood_group', 'allergies', 'medical_conditions',
                'medications'
            )
        }),
        (_('Professional Information'), {
            'fields': (
                'employee_id', 'department', 'specialization',
                'license_number'
            )
        }),
        (_('Preferences'), {
            'fields': ('preferred_language', 'notification_preferences')
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    """
    Password Reset Token admin configuration.
    """
    list_display = [
        'user', 'token', 'created_at', 'expires_at', 'used'
    ]
    list_filter = ['used', 'created_at', 'expires_at']
    search_fields = ['user__email', 'token']
    readonly_fields = ['token', 'created_at']
    
    def has_add_permission(self, request):
        """Disable add permission for security."""
        return False
