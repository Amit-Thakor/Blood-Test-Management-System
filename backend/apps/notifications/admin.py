"""
Admin configuration for notifications app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    NotificationTemplate, Notification, NotificationPreference,
    NotificationBatch, NotificationLog
)


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """
    Notification Template admin configuration.
    """
    list_display = [
        'name', 'notification_type', 'channel', 'is_active',
        'is_default', 'send_immediately', 'created_at'
    ]
    list_filter = ['notification_type', 'channel', 'is_active', 'is_default']
    search_fields = ['name', 'subject_template', 'body_template']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'notification_type', 'channel')
        }),
        ('Content Templates', {
            'fields': ('subject_template', 'body_template', 'html_template')
        }),
        ('Settings', {
            'fields': ('is_active', 'is_default', 'send_immediately', 'delay_minutes')
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """
    Notification admin configuration.
    """
    list_display = [
        'recipient', 'notification_type', 'channel', 'status',
        'priority', 'sent_at', 'read_at', 'created_at'
    ]
    list_filter = [
        'notification_type', 'channel', 'status', 'priority', 'created_at'
    ]
    search_fields = [
        'recipient__first_name', 'recipient__last_name', 'recipient__email',
        'subject', 'message'
    ]
    readonly_fields = [
        'sent_at', 'delivered_at', 'read_at', 'external_id', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Recipient Information', {
            'fields': ('recipient', 'recipient_address')
        }),
        ('Notification Details', {
            'fields': (
                'template', 'notification_type', 'channel', 'subject',
                'message', 'html_content'
            )
        }),
        ('Status and Priority', {
            'fields': ('status', 'priority', 'scheduled_at')
        }),
        ('Delivery Tracking', {
            'fields': (
                'sent_at', 'delivered_at', 'read_at', 'external_id'
            )
        }),
        ('Error Handling', {
            'fields': ('error_message', 'retry_count', 'max_retries')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related('recipient', 'template')


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """
    Notification Preference admin configuration.
    """
    list_display = [
        'user', 'email_enabled', 'sms_enabled', 'push_enabled',
        'booking_notifications', 'payment_notifications', 'updated_at'
    ]
    list_filter = [
        'email_enabled', 'sms_enabled', 'push_enabled', 'booking_notifications',
        'payment_notifications', 'result_notifications'
    ]
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Channel Preferences', {
            'fields': (
                'email_enabled', 'sms_enabled', 'push_enabled', 'whatsapp_enabled'
            )
        }),
        ('Notification Type Preferences', {
            'fields': (
                'booking_notifications', 'payment_notifications',
                'result_notifications', 'reminder_notifications',
                'marketing_notifications'
            )
        }),
        ('Timing Preferences', {
            'fields': ('quiet_hours_start', 'quiet_hours_end', 'timezone')
        }),
    )


@admin.register(NotificationBatch)
class NotificationBatchAdmin(admin.ModelAdmin):
    """
    Notification Batch admin configuration.
    """
    list_display = [
        'name', 'template', 'status', 'total_count',
        'sent_count', 'failed_count', 'success_rate_display', 'created_at'
    ]
    list_filter = ['status', 'template', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = [
        'total_count', 'sent_count', 'failed_count', 'started_at',
        'completed_at', 'created_at', 'updated_at'
    ]
    filter_horizontal = ['recipients']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'template')
        }),
        ('Recipients', {
            'fields': ('recipients',)
        }),
        ('Status', {
            'fields': ('status', 'scheduled_at')
        }),
        ('Progress', {
            'fields': (
                'total_count', 'sent_count', 'failed_count',
                'started_at', 'completed_at'
            )
        }),
        ('Error Information', {
            'fields': ('error_message',)
        }),
        ('Created By', {
            'fields': ('created_by',)
        }),
    )
    
    def success_rate_display(self, obj):
        """Display success rate as percentage."""
        return f"{obj.success_rate:.1f}%"
    success_rate_display.short_description = 'Success Rate'


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """
    Notification Log admin configuration.
    """
    list_display = [
        'notification', 'batch', 'level', 'message_preview',
        'service_name', 'created_at'
    ]
    list_filter = ['level', 'service_name', 'created_at']
    search_fields = ['message', 'service_name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Log Information', {
            'fields': ('notification', 'batch', 'level', 'message')
        }),
        ('Context Data', {
            'fields': ('context_data',)
        }),
        ('Service Information', {
            'fields': ('service_name', 'service_response')
        }),
    )
    
    def message_preview(self, obj):
        """Show preview of log message."""
        return obj.message[:100] + '...' if len(obj.message) > 100 else obj.message
    message_preview.short_description = 'Message'
    
    def has_add_permission(self, request):
        """Disable manual creation of logs."""
        return False
