"""
Models for notification system.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

User = get_user_model()


class NotificationTemplate(models.Model):
    """
    Templates for different types of notifications.
    """
    
    class NotificationType(models.TextChoices):
        BOOKING_CONFIRMATION = 'booking_confirmation', _('Booking Confirmation')
        PAYMENT_SUCCESS = 'payment_success', _('Payment Success')
        PAYMENT_FAILED = 'payment_failed', _('Payment Failed')
        TEST_SCHEDULED = 'test_scheduled', _('Test Scheduled')
        SAMPLE_COLLECTED = 'sample_collected', _('Sample Collected')
        RESULTS_READY = 'results_ready', _('Results Ready')
        REPORT_GENERATED = 'report_generated', _('Report Generated')
        APPOINTMENT_REMINDER = 'appointment_reminder', _('Appointment Reminder')
        BOOKING_CANCELLED = 'booking_cancelled', _('Booking Cancelled')
        REFUND_PROCESSED = 'refund_processed', _('Refund Processed')
        ACCOUNT_CREATED = 'account_created', _('Account Created')
        PASSWORD_RESET = 'password_reset', _('Password Reset')
        CUSTOM = 'custom', _('Custom')
    
    class DeliveryChannel(models.TextChoices):
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
        PUSH = 'push', _('Push Notification')
        IN_APP = 'in_app', _('In-App Notification')
        WHATSAPP = 'whatsapp', _('WhatsApp')
    
    name = models.CharField(
        max_length=200,
        help_text=_('Template name')
    )
    
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationType.choices,
        help_text=_('Type of notification')
    )
    
    channel = models.CharField(
        max_length=20,
        choices=DeliveryChannel.choices,
        help_text=_('Delivery channel')
    )
    
    # Template content
    subject_template = models.CharField(
        max_length=200,
        help_text=_('Subject template (for email/SMS)')
    )
    
    body_template = models.TextField(
        help_text=_('Message body template')
    )
    
    html_template = models.TextField(
        blank=True,
        help_text=_('HTML template (for email)')
    )
    
    # Settings
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this template is active')
    )
    
    is_default = models.BooleanField(
        default=False,
        help_text=_('Whether this is the default template for this type/channel')
    )
    
    # Scheduling
    send_immediately = models.BooleanField(
        default=True,
        help_text=_('Send notification immediately')
    )
    
    delay_minutes = models.PositiveIntegerField(
        default=0,
        help_text=_('Delay in minutes before sending')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification_template'
        verbose_name = _('Notification Template')
        verbose_name_plural = _('Notification Templates')
        unique_together = ['notification_type', 'channel', 'is_default']
        ordering = ['notification_type', 'channel']
    
    def __str__(self):
        return f"{self.name} ({self.get_notification_type_display()} - {self.get_channel_display()})"


class Notification(models.Model):
    """
    Individual notifications sent to users.
    """
    
    class NotificationStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        SENT = 'sent', _('Sent')
        DELIVERED = 'delivered', _('Delivered')
        READ = 'read', _('Read')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        NORMAL = 'normal', _('Normal')
        HIGH = 'high', _('High')
        URGENT = 'urgent', _('Urgent')
    
    # Recipient
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text=_('Notification recipient')
    )
    
    # Template and content
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_('Template used for this notification')
    )
    
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationTemplate.NotificationType.choices,
        help_text=_('Type of notification')
    )
    
    channel = models.CharField(
        max_length=20,
        choices=NotificationTemplate.DeliveryChannel.choices,
        help_text=_('Delivery channel')
    )
    
    # Content
    subject = models.CharField(
        max_length=200,
        help_text=_('Notification subject')
    )
    
    message = models.TextField(
        help_text=_('Notification message')
    )
    
    html_content = models.TextField(
        blank=True,
        help_text=_('HTML content (for email)')
    )
    
    # Related object (generic foreign key)
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')
    
    # Status and tracking
    status = models.CharField(
        max_length=20,
        choices=NotificationStatus.choices,
        default=NotificationStatus.PENDING,
        help_text=_('Notification status')
    )
    
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.NORMAL,
        help_text=_('Notification priority')
    )
    
    # Delivery details
    recipient_address = models.CharField(
        max_length=200,
        help_text=_('Recipient address (email, phone, etc.)')
    )
    
    scheduled_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When notification is scheduled to be sent')
    )
    
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When notification was sent')
    )
    
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When notification was delivered')
    )
    
    read_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When notification was read')
    )
    
    # Error handling
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message if delivery failed')
    )
    
    retry_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of retry attempts')
    )
    
    max_retries = models.PositiveIntegerField(
        default=3,
        help_text=_('Maximum retry attempts')
    )
    
    # External tracking
    external_id = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('External service tracking ID')
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        help_text=_('Additional metadata')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification'
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'status']),
            models.Index(fields=['notification_type', 'channel']),
            models.Index(fields=['scheduled_at']),
        ]
    
    def __str__(self):
        return f"{self.get_notification_type_display()} to {self.recipient.get_full_name()}"
    
    def mark_as_read(self):
        """Mark notification as read."""
        if self.status != self.NotificationStatus.READ:
            self.status = self.NotificationStatus.READ
            self.read_at = timezone.now()
            self.save(update_fields=['status', 'read_at', 'updated_at'])


class NotificationPreference(models.Model):
    """
    User preferences for notifications.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    
    # Channel preferences
    email_enabled = models.BooleanField(
        default=True,
        help_text=_('Enable email notifications')
    )
    
    sms_enabled = models.BooleanField(
        default=True,
        help_text=_('Enable SMS notifications')
    )
    
    push_enabled = models.BooleanField(
        default=True,
        help_text=_('Enable push notifications')
    )
    
    whatsapp_enabled = models.BooleanField(
        default=False,
        help_text=_('Enable WhatsApp notifications')
    )
    
    # Notification type preferences
    booking_notifications = models.BooleanField(
        default=True,
        help_text=_('Receive booking-related notifications')
    )
    
    payment_notifications = models.BooleanField(
        default=True,
        help_text=_('Receive payment-related notifications')
    )
    
    result_notifications = models.BooleanField(
        default=True,
        help_text=_('Receive test result notifications')
    )
    
    reminder_notifications = models.BooleanField(
        default=True,
        help_text=_('Receive appointment reminders')
    )
    
    marketing_notifications = models.BooleanField(
        default=False,
        help_text=_('Receive marketing notifications')
    )
    
    # Timing preferences
    quiet_hours_start = models.TimeField(
        null=True,
        blank=True,
        help_text=_('Start of quiet hours (no notifications)')
    )
    
    quiet_hours_end = models.TimeField(
        null=True,
        blank=True,
        help_text=_('End of quiet hours')
    )
    
    timezone = models.CharField(
        max_length=50,
        default='UTC',
        help_text=_('User timezone')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification_preference'
        verbose_name = _('Notification Preference')
        verbose_name_plural = _('Notification Preferences')
    
    def __str__(self):
        return f"Preferences for {self.user.get_full_name()}"
    
    def is_channel_enabled(self, channel):
        """Check if a specific channel is enabled."""
        channel_map = {
            'email': self.email_enabled,
            'sms': self.sms_enabled,
            'push': self.push_enabled,
            'whatsapp': self.whatsapp_enabled,
        }
        return channel_map.get(channel, False)
    
    def is_notification_type_enabled(self, notification_type):
        """Check if a specific notification type is enabled."""
        type_map = {
            'booking_confirmation': self.booking_notifications,
            'booking_cancelled': self.booking_notifications,
            'test_scheduled': self.booking_notifications,
            'sample_collected': self.booking_notifications,
            'payment_success': self.payment_notifications,
            'payment_failed': self.payment_notifications,
            'refund_processed': self.payment_notifications,
            'results_ready': self.result_notifications,
            'report_generated': self.result_notifications,
            'appointment_reminder': self.reminder_notifications,
        }
        return type_map.get(notification_type, True)


class NotificationBatch(models.Model):
    """
    Batch notifications for bulk sending.
    """
    
    class BatchStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    name = models.CharField(
        max_length=200,
        help_text=_('Batch name')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Batch description')
    )
    
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.CASCADE,
        help_text=_('Template to use for notifications')
    )
    
    # Recipients
    recipients = models.ManyToManyField(
        User,
        help_text=_('Batch recipients')
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=BatchStatus.choices,
        default=BatchStatus.PENDING,
        help_text=_('Batch status')
    )
    
    # Scheduling
    scheduled_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When to send the batch')
    )
    
    # Progress tracking
    total_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Total notifications in batch')
    )
    
    sent_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of notifications sent')
    )
    
    failed_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of failed notifications')
    )
    
    # Timing
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When batch processing started')
    )
    
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When batch processing completed')
    )
    
    # Error handling
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message if batch failed')
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_notification_batches',
        help_text=_('User who created this batch')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification_batch'
        verbose_name = _('Notification Batch')
        verbose_name_plural = _('Notification Batches')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Batch: {self.name}"
    
    @property
    def success_rate(self):
        """Calculate success rate percentage."""
        if self.total_count == 0:
            return 0
        return ((self.sent_count / self.total_count) * 100)


class NotificationLog(models.Model):
    """
    Log all notification activities for debugging and analytics.
    """
    
    class LogLevel(models.TextChoices):
        DEBUG = 'debug', _('Debug')
        INFO = 'info', _('Info')
        WARNING = 'warning', _('Warning')
        ERROR = 'error', _('Error')
    
    notification = models.ForeignKey(
        Notification,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True
    )
    
    batch = models.ForeignKey(
        NotificationBatch,
        on_delete=models.CASCADE,
        related_name='logs',
        null=True,
        blank=True
    )
    
    level = models.CharField(
        max_length=10,
        choices=LogLevel.choices,
        help_text=_('Log level')
    )
    
    message = models.TextField(
        help_text=_('Log message')
    )
    
    # Context data
    context_data = models.JSONField(
        default=dict,
        help_text=_('Additional context data')
    )
    
    # External service details
    service_name = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('External service name')
    )
    
    service_response = models.JSONField(
        default=dict,
        help_text=_('Service response data')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notification_log'
        verbose_name = _('Notification Log')
        verbose_name_plural = _('Notification Logs')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_level_display()}: {self.message[:50]}"
