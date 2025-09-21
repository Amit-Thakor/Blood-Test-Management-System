"""
Serializers for notifications app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    NotificationTemplate, Notification, NotificationPreference,
    NotificationBatch, NotificationLog
)

User = get_user_model()


class NotificationTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for notification templates.
    """
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'notification_type', 'channel', 'subject_template',
            'body_template', 'html_template', 'is_active', 'is_default',
            'send_immediately', 'delay_minutes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer for notifications.
    """
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    related_object_info = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'recipient_name', 'template', 'template_name',
            'notification_type', 'channel', 'subject', 'message', 'html_content',
            'status', 'priority', 'recipient_address', 'scheduled_at',
            'sent_at', 'delivered_at', 'read_at', 'error_message',
            'retry_count', 'max_retries', 'external_id', 'metadata',
            'related_object_info', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'recipient_name', 'template_name', 'sent_at', 'delivered_at',
            'read_at', 'error_message', 'retry_count', 'external_id',
            'related_object_info', 'created_at', 'updated_at'
        ]
    
    def get_related_object_info(self, obj):
        """Get information about the related object."""
        if obj.related_object:
            if hasattr(obj.related_object, 'booking_id'):
                return {
                    'type': 'booking',
                    'id': obj.related_object.booking_id,
                    'description': f"Booking {obj.related_object.booking_id}"
                }
            elif hasattr(obj.related_object, 'payment_id'):
                return {
                    'type': 'payment',
                    'id': obj.related_object.payment_id,
                    'description': f"Payment {obj.related_object.payment_id}"
                }
            elif hasattr(obj.related_object, 'report_id'):
                return {
                    'type': 'report',
                    'id': obj.related_object.report_id,
                    'description': f"Report {obj.related_object.report_id}"
                }
        return None


class NotificationListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for notification lists.
    """
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient_name', 'notification_type', 'channel',
            'subject', 'status', 'priority', 'sent_at', 'read_at', 'created_at'
        ]


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """
    Serializer for notification preferences.
    """
    
    class Meta:
        model = NotificationPreference
        fields = [
            'email_enabled', 'sms_enabled', 'push_enabled', 'whatsapp_enabled',
            'booking_notifications', 'payment_notifications', 'result_notifications',
            'reminder_notifications', 'marketing_notifications', 'quiet_hours_start',
            'quiet_hours_end', 'timezone', 'updated_at'
        ]
        read_only_fields = ['updated_at']


class NotificationBatchSerializer(serializers.ModelSerializer):
    """
    Serializer for notification batches.
    """
    template_name = serializers.CharField(source='template.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    recipient_count = serializers.SerializerMethodField()
    success_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = NotificationBatch
        fields = [
            'id', 'name', 'description', 'template', 'template_name',
            'status', 'scheduled_at', 'total_count', 'sent_count',
            'failed_count', 'recipient_count', 'success_rate',
            'started_at', 'completed_at', 'error_message',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'template_name', 'total_count', 'sent_count', 'failed_count',
            'recipient_count', 'success_rate', 'started_at', 'completed_at',
            'error_message', 'created_by_name', 'created_at', 'updated_at'
        ]
    
    def get_recipient_count(self, obj):
        """Get number of recipients."""
        return obj.recipients.count()


class NotificationLogSerializer(serializers.ModelSerializer):
    """
    Serializer for notification logs.
    """
    
    class Meta:
        model = NotificationLog
        fields = [
            'id', 'notification', 'batch', 'level', 'message',
            'context_data', 'service_name', 'service_response', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class SendNotificationSerializer(serializers.Serializer):
    """
    Serializer for sending individual notifications.
    """
    recipient_id = serializers.IntegerField()
    notification_type = serializers.ChoiceField(choices=NotificationTemplate.NotificationType.choices)
    channel = serializers.ChoiceField(choices=NotificationTemplate.DeliveryChannel.choices)
    subject = serializers.CharField(max_length=200, required=False)
    message = serializers.CharField()
    html_content = serializers.CharField(required=False, allow_blank=True)
    priority = serializers.ChoiceField(
        choices=Notification.Priority.choices,
        default=Notification.Priority.NORMAL
    )
    scheduled_at = serializers.DateTimeField(required=False)
    metadata = serializers.JSONField(required=False, default=dict)
    
    def validate_recipient_id(self, value):
        """Validate recipient exists."""
        try:
            User.objects.get(id=value)
            return value
        except User.DoesNotExist:
            raise serializers.ValidationError("Recipient not found.")


class BulkNotificationSerializer(serializers.Serializer):
    """
    Serializer for sending bulk notifications.
    """
    recipient_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    template_id = serializers.IntegerField()
    scheduled_at = serializers.DateTimeField(required=False)
    context_data = serializers.JSONField(required=False, default=dict)
    
    def validate_template_id(self, value):
        """Validate template exists and is active."""
        try:
            template = NotificationTemplate.objects.get(id=value, is_active=True)
            return value
        except NotificationTemplate.DoesNotExist:
            raise serializers.ValidationError("Template not found or inactive.")
    
    def validate_recipient_ids(self, value):
        """Validate all recipients exist."""
        existing_ids = set(User.objects.filter(id__in=value).values_list('id', flat=True))
        invalid_ids = set(value) - existing_ids
        
        if invalid_ids:
            raise serializers.ValidationError(f"Recipients not found: {list(invalid_ids)}")
        
        return value


class NotificationStatsSerializer(serializers.Serializer):
    """
    Serializer for notification statistics.
    """
    total_notifications = serializers.IntegerField()
    sent_notifications = serializers.IntegerField()
    pending_notifications = serializers.IntegerField()
    failed_notifications = serializers.IntegerField()
    read_notifications = serializers.IntegerField()
    notifications_by_type = serializers.DictField()
    notifications_by_channel = serializers.DictField()
    daily_notifications = serializers.ListField()
    delivery_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    read_rate = serializers.DecimalField(max_digits=5, decimal_places=2)


class MarkAsReadSerializer(serializers.Serializer):
    """
    Serializer for marking notifications as read.
    """
    notification_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1
    )
    
    def validate_notification_ids(self, value):
        """Validate notification IDs belong to the current user."""
        user = self.context['request'].user
        
        # Check if all notifications belong to the user
        user_notifications = set(
            Notification.objects.filter(
                id__in=value,
                recipient=user
            ).values_list('id', flat=True)
        )
        
        invalid_ids = set(value) - user_notifications
        if invalid_ids:
            raise serializers.ValidationError(f"Invalid notification IDs: {list(invalid_ids)}")
        
        return value
