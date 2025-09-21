"""
Notification service classes.
"""
import uuid
from django.utils import timezone
from django.template import Template, Context
from django.core.mail import EmailMessage
from django.conf import settings
from django.db import transaction

from .models import (
    NotificationTemplate, Notification, NotificationPreference,
    NotificationBatch, NotificationLog
)


class NotificationService:
    """
    Service class for handling notification operations.
    """
    
    def send_notification(self, recipient_id, notification_type, channel, 
                         subject=None, message=None, html_content=None,
                         priority='normal', scheduled_at=None, metadata=None,
                         sender=None, related_object=None):
        """
        Send a single notification.
        """
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            # Get recipient
            recipient = User.objects.get(id=recipient_id)
            
            # Check user preferences
            preferences = self._get_user_preferences(recipient)
            if not self._should_send_notification(preferences, notification_type, channel):
                return {
                    'success': False,
                    'error': 'Notification blocked by user preferences'
                }
            
            # Get or create template
            template = self._get_template(notification_type, channel)
            
            # Generate content if not provided
            if not subject or not message:
                content = self._generate_content(template, recipient, metadata or {})
                subject = subject or content['subject']
                message = message or content['message']
                html_content = html_content or content.get('html_content')
            
            # Get recipient address
            recipient_address = self._get_recipient_address(recipient, channel)
            
            # Create notification
            notification = Notification.objects.create(
                recipient=recipient,
                template=template,
                notification_type=notification_type,
                channel=channel,
                subject=subject,
                message=message,
                html_content=html_content or '',
                priority=priority,
                recipient_address=recipient_address,
                scheduled_at=scheduled_at or timezone.now(),
                metadata=metadata or {},
                content_type=self._get_content_type(related_object),
                object_id=related_object.id if related_object else None
            )
            
            # Send immediately or schedule
            if not scheduled_at or scheduled_at <= timezone.now():
                success = self._deliver_notification(notification)
                if not success:
                    return {
                        'success': False,
                        'error': 'Failed to deliver notification'
                    }
            
            # Log the action
            self._log_notification(
                notification=notification,
                level='info',
                message=f'Notification created by {sender.get_full_name() if sender else "system"}'
            )
            
            return {
                'success': True,
                'notification': notification
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_bulk_notification(self, recipient_ids, template_id, scheduled_at=None,
                              context_data=None, sender=None):
        """
        Send bulk notifications using a template.
        """
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            with transaction.atomic():
                # Get template
                template = NotificationTemplate.objects.get(id=template_id)
                
                # Get recipients
                recipients = User.objects.filter(id__in=recipient_ids)
                
                # Create batch
                batch = NotificationBatch.objects.create(
                    name=f"Bulk {template.get_notification_type_display()}",
                    description=f"Bulk notification sent at {timezone.now()}",
                    template=template,
                    scheduled_at=scheduled_at,
                    total_count=recipients.count(),
                    created_by=sender
                )
                
                # Add recipients to batch
                batch.recipients.set(recipients)
                
                # Create individual notifications
                notifications_created = 0
                for recipient in recipients:
                    # Check user preferences
                    preferences = self._get_user_preferences(recipient)
                    if not self._should_send_notification(
                        preferences, template.notification_type, template.channel
                    ):
                        continue
                    
                    # Generate content
                    content = self._generate_content(template, recipient, context_data or {})
                    recipient_address = self._get_recipient_address(recipient, template.channel)
                    
                    # Create notification
                    notification = Notification.objects.create(
                        recipient=recipient,
                        template=template,
                        notification_type=template.notification_type,
                        channel=template.channel,
                        subject=content['subject'],
                        message=content['message'],
                        html_content=content.get('html_content', ''),
                        recipient_address=recipient_address,
                        scheduled_at=scheduled_at or timezone.now(),
                        metadata={'batch_id': batch.id}
                    )
                    
                    notifications_created += 1
                    
                    # Send immediately if not scheduled
                    if not scheduled_at or scheduled_at <= timezone.now():
                        success = self._deliver_notification(notification)
                        if success:
                            batch.sent_count += 1
                        else:
                            batch.failed_count += 1
                
                # Update batch
                batch.total_count = notifications_created
                batch.status = NotificationBatch.BatchStatus.COMPLETED
                batch.completed_at = timezone.now()
                batch.save()
                
                return {
                    'success': True,
                    'batch': batch,
                    'total_recipients': notifications_created
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def send_test_notification(self, recipient, channel='email'):
        """
        Send a test notification.
        """
        return self.send_notification(
            recipient_id=recipient.id,
            notification_type='custom',
            channel=channel,
            subject='Test Notification',
            message='This is a test notification from the Blood Test Management System.',
            priority='normal'
        )
    
    def _get_user_preferences(self, user):
        """
        Get user notification preferences.
        """
        try:
            return user.notification_preferences
        except:
            # Create default preferences if they don't exist
            return NotificationPreference.objects.create(user=user)
    
    def _should_send_notification(self, preferences, notification_type, channel):
        """
        Check if notification should be sent based on user preferences.
        """
        # Check channel preference
        if not preferences.is_channel_enabled(channel):
            return False
        
        # Check notification type preference
        if not preferences.is_notification_type_enabled(notification_type):
            return False
        
        # Check quiet hours (for non-urgent notifications)
        if preferences.quiet_hours_start and preferences.quiet_hours_end:
            current_time = timezone.now().time()
            if preferences.quiet_hours_start <= current_time <= preferences.quiet_hours_end:
                return False
        
        return True
    
    def _get_template(self, notification_type, channel):
        """
        Get notification template for type and channel.
        """
        try:
            return NotificationTemplate.objects.get(
                notification_type=notification_type,
                channel=channel,
                is_default=True,
                is_active=True
            )
        except NotificationTemplate.DoesNotExist:
            # Return a basic template if none found
            return NotificationTemplate.objects.create(
                name=f"Default {notification_type} {channel}",
                notification_type=notification_type,
                channel=channel,
                subject_template="{{subject}}",
                body_template="{{message}}",
                is_default=True
            )
    
    def _generate_content(self, template, recipient, context_data):
        """
        Generate notification content from template.
        """
        # Base context
        context = {
            'recipient': recipient,
            'user': recipient,
            'system_name': 'Blood Test Management System',
            'current_date': timezone.now().strftime('%B %d, %Y'),
            **context_data
        }
        
        # Generate subject
        subject_template = Template(template.subject_template)
        subject = subject_template.render(Context(context))
        
        # Generate message
        body_template = Template(template.body_template)
        message = body_template.render(Context(context))
        
        # Generate HTML content if template has it
        html_content = ''
        if template.html_template:
            html_template = Template(template.html_template)
            html_content = html_template.render(Context(context))
        
        return {
            'subject': subject,
            'message': message,
            'html_content': html_content
        }
    
    def _get_recipient_address(self, recipient, channel):
        """
        Get recipient address for the specified channel.
        """
        if channel == 'email':
            return recipient.email
        elif channel in ['sms', 'whatsapp']:
            return recipient.phone_number or ''
        else:
            return recipient.email  # Default to email
    
    def _deliver_notification(self, notification):
        """
        Deliver notification through the specified channel.
        """
        try:
            if notification.channel == 'email':
                return self._send_email(notification)
            elif notification.channel == 'sms':
                return self._send_sms(notification)
            elif notification.channel == 'push':
                return self._send_push_notification(notification)
            elif notification.channel == 'whatsapp':
                return self._send_whatsapp(notification)
            elif notification.channel == 'in_app':
                # In-app notifications are just stored in database
                notification.status = Notification.NotificationStatus.DELIVERED
                notification.delivered_at = timezone.now()
                notification.save()
                return True
            else:
                return False
                
        except Exception as e:
            notification.status = Notification.NotificationStatus.FAILED
            notification.error_message = str(e)
            notification.save()
            
            self._log_notification(
                notification=notification,
                level='error',
                message=f'Delivery failed: {str(e)}'
            )
            
            return False
    
    def _send_email(self, notification):
        """
        Send email notification.
        """
        try:
            email = EmailMessage(
                subject=notification.subject,
                body=notification.html_content or notification.message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[notification.recipient_address]
            )
            
            if notification.html_content:
                email.content_subtype = 'html'
            
            email.send()
            
            # Update notification status
            notification.status = Notification.NotificationStatus.SENT
            notification.sent_at = timezone.now()
            notification.save()
            
            self._log_notification(
                notification=notification,
                level='info',
                message='Email sent successfully'
            )
            
            return True
            
        except Exception as e:
            raise e
    
    def _send_sms(self, notification):
        """
        Send SMS notification (placeholder implementation).
        """
        try:
            # This would integrate with SMS service like Twilio
            # For now, just mark as sent
            notification.status = Notification.NotificationStatus.SENT
            notification.sent_at = timezone.now()
            notification.external_id = f"sms_{uuid.uuid4().hex[:8]}"
            notification.save()
            
            self._log_notification(
                notification=notification,
                level='info',
                message='SMS sent successfully (mock)'
            )
            
            return True
            
        except Exception as e:
            raise e
    
    def _send_push_notification(self, notification):
        """
        Send push notification (placeholder implementation).
        """
        try:
            # This would integrate with push notification service
            # For now, just mark as sent
            notification.status = Notification.NotificationStatus.SENT
            notification.sent_at = timezone.now()
            notification.external_id = f"push_{uuid.uuid4().hex[:8]}"
            notification.save()
            
            self._log_notification(
                notification=notification,
                level='info',
                message='Push notification sent successfully (mock)'
            )
            
            return True
            
        except Exception as e:
            raise e
    
    def _send_whatsapp(self, notification):
        """
        Send WhatsApp notification (placeholder implementation).
        """
        try:
            # This would integrate with WhatsApp Business API
            # For now, just mark as sent
            notification.status = Notification.NotificationStatus.SENT
            notification.sent_at = timezone.now()
            notification.external_id = f"wa_{uuid.uuid4().hex[:8]}"
            notification.save()
            
            self._log_notification(
                notification=notification,
                level='info',
                message='WhatsApp message sent successfully (mock)'
            )
            
            return True
            
        except Exception as e:
            raise e
    
    def _get_content_type(self, obj):
        """
        Get content type for generic foreign key.
        """
        if obj:
            from django.contrib.contenttypes.models import ContentType
            return ContentType.objects.get_for_model(obj)
        return None
    
    def _log_notification(self, notification=None, batch=None, level='info', 
                         message='', context_data=None, service_name='',
                         service_response=None):
        """
        Log notification activity.
        """
        NotificationLog.objects.create(
            notification=notification,
            batch=batch,
            level=level,
            message=message,
            context_data=context_data or {},
            service_name=service_name,
            service_response=service_response or {}
        )


class NotificationTemplateService:
    """
    Service for managing notification templates.
    """
    
    def create_default_templates(self):
        """
        Create default notification templates.
        """
        templates = [
            {
                'name': 'Booking Confirmation Email',
                'notification_type': 'booking_confirmation',
                'channel': 'email',
                'subject_template': 'Booking Confirmed - {{booking.booking_id}}',
                'body_template': '''
                Dear {{user.first_name}},
                
                Your blood test booking has been confirmed.
                
                Booking Details:
                - Booking ID: {{booking.booking_id}}
                - Date: {{booking.preferred_date}}
                - Time: {{booking.preferred_time_slot}}
                - Total Amount: ₹{{booking.total_amount}}
                
                Thank you for choosing our services.
                
                Best regards,
                {{system_name}}
                ''',
                'is_default': True
            },
            {
                'name': 'Payment Success Email',
                'notification_type': 'payment_success',
                'channel': 'email',
                'subject_template': 'Payment Successful - {{payment.payment_id}}',
                'body_template': '''
                Dear {{user.first_name}},
                
                Your payment has been processed successfully.
                
                Payment Details:
                - Payment ID: {{payment.payment_id}}
                - Amount: ₹{{payment.amount}}
                - Date: {{payment.payment_date}}
                
                Your booking is now confirmed.
                
                Best regards,
                {{system_name}}
                ''',
                'is_default': True
            },
            {
                'name': 'Results Ready Email',
                'notification_type': 'results_ready',
                'channel': 'email',
                'subject_template': 'Test Results Ready - {{booking.booking_id}}',
                'body_template': '''
                Dear {{user.first_name}},
                
                Your test results are now ready for download.
                
                Booking ID: {{booking.booking_id}}
                
                Please log in to your account to view and download your results.
                
                Best regards,
                {{system_name}}
                ''',
                'is_default': True
            }
        ]
        
        for template_data in templates:
            NotificationTemplate.objects.get_or_create(
                notification_type=template_data['notification_type'],
                channel=template_data['channel'],
                is_default=True,
                defaults=template_data
            )
