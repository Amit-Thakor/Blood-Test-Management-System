"""
Models for report generation and management.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from apps.tests.models import TestBooking

User = get_user_model()


class ReportTemplate(models.Model):
    """
    Templates for generating different types of reports.
    """
    
    class ReportType(models.TextChoices):
        INDIVIDUAL_TEST = 'individual_test', _('Individual Test Report')
        COMPREHENSIVE = 'comprehensive', _('Comprehensive Report')
        PACKAGE = 'package', _('Package Report')
        CUSTOM = 'custom', _('Custom Report')
    
    name = models.CharField(
        max_length=200,
        help_text=_('Template name')
    )
    
    report_type = models.CharField(
        max_length=20,
        choices=ReportType.choices,
        help_text=_('Type of report')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Template description')
    )
    
    # Template content
    header_content = models.TextField(
        help_text=_('Header content for the report')
    )
    
    footer_content = models.TextField(
        help_text=_('Footer content for the report')
    )
    
    css_styles = models.TextField(
        blank=True,
        help_text=_('CSS styles for the report')
    )
    
    # Template settings
    include_logo = models.BooleanField(
        default=True,
        help_text=_('Include company logo in report')
    )
    
    include_patient_info = models.BooleanField(
        default=True,
        help_text=_('Include patient information')
    )
    
    include_reference_ranges = models.BooleanField(
        default=True,
        help_text=_('Include reference ranges for tests')
    )
    
    include_charts = models.BooleanField(
        default=False,
        help_text=_('Include charts and graphs')
    )
    
    watermark_text = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Watermark text for the report')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this template is active')
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_templates',
        help_text=_('User who created this template')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_template'
        verbose_name = _('Report Template')
        verbose_name_plural = _('Report Templates')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.get_report_type_display()})"


class GeneratedReport(models.Model):
    """
    Generated reports for test bookings.
    """
    
    class ReportStatus(models.TextChoices):
        GENERATING = 'generating', _('Generating')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        SENT = 'sent', _('Sent to Patient')
    
    class ReportFormat(models.TextChoices):
        PDF = 'pdf', _('PDF')
        HTML = 'html', _('HTML')
        DOCX = 'docx', _('Word Document')
    
    report_id = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Unique report identifier')
    )
    
    booking = models.ForeignKey(
        TestBooking,
        on_delete=models.CASCADE,
        related_name='generated_reports',
        help_text=_('Associated test booking')
    )
    
    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_('Template used for generation')
    )
    
    title = models.CharField(
        max_length=200,
        help_text=_('Report title')
    )
    
    format = models.CharField(
        max_length=10,
        choices=ReportFormat.choices,
        default=ReportFormat.PDF,
        help_text=_('Report format')
    )
    
    status = models.CharField(
        max_length=20,
        choices=ReportStatus.choices,
        default=ReportStatus.GENERATING,
        help_text=_('Report generation status')
    )
    
    # File storage
    file_path = models.FileField(
        upload_to='reports/',
        null=True,
        blank=True,
        help_text=_('Generated report file')
    )
    
    file_size = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=_('File size in bytes')
    )
    
    # Report content
    html_content = models.TextField(
        blank=True,
        help_text=_('Generated HTML content')
    )
    
    # Generation details
    generated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_reports',
        help_text=_('User who generated the report')
    )
    
    generation_time = models.DurationField(
        null=True,
        blank=True,
        help_text=_('Time taken to generate the report')
    )
    
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message if generation failed')
    )
    
    # Delivery tracking
    email_sent = models.BooleanField(
        default=False,
        help_text=_('Whether report was sent via email')
    )
    
    email_sent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the report was sent via email')
    )
    
    download_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times report was downloaded')
    )
    
    last_downloaded_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('Last download timestamp')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'generated_report'
        verbose_name = _('Generated Report')
        verbose_name_plural = _('Generated Reports')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Report {self.report_id} - {self.booking.booking_id}"
    
    def save(self, *args, **kwargs):
        """Generate report ID if not provided."""
        if not self.report_id:
            import uuid
            self.report_id = f"RPT{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


class ReportSection(models.Model):
    """
    Configurable sections for reports.
    """
    
    class SectionType(models.TextChoices):
        PATIENT_INFO = 'patient_info', _('Patient Information')
        TEST_RESULTS = 'test_results', _('Test Results')
        INTERPRETATION = 'interpretation', _('Interpretation')
        RECOMMENDATIONS = 'recommendations', _('Recommendations')
        CHARTS = 'charts', _('Charts and Graphs')
        CUSTOM = 'custom', _('Custom Section')
    
    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.CASCADE,
        related_name='sections'
    )
    
    name = models.CharField(
        max_length=100,
        help_text=_('Section name')
    )
    
    section_type = models.CharField(
        max_length=20,
        choices=SectionType.choices,
        help_text=_('Type of section')
    )
    
    content = models.TextField(
        help_text=_('Section content template')
    )
    
    order = models.PositiveIntegerField(
        default=0,
        help_text=_('Display order')
    )
    
    is_required = models.BooleanField(
        default=True,
        help_text=_('Whether this section is required')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this section is active')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_section'
        verbose_name = _('Report Section')
        verbose_name_plural = _('Report Sections')
        ordering = ['template', 'order']
        unique_together = ['template', 'name']
    
    def __str__(self):
        return f"{self.template.name} - {self.name}"


class ReportDelivery(models.Model):
    """
    Track report delivery methods and status.
    """
    
    class DeliveryMethod(models.TextChoices):
        EMAIL = 'email', _('Email')
        SMS = 'sms', _('SMS')
        WHATSAPP = 'whatsapp', _('WhatsApp')
        PORTAL = 'portal', _('Patient Portal')
        PHYSICAL = 'physical', _('Physical Delivery')
    
    class DeliveryStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        SENT = 'sent', _('Sent')
        DELIVERED = 'delivered', _('Delivered')
        FAILED = 'failed', _('Failed')
        BOUNCED = 'bounced', _('Bounced')
    
    report = models.ForeignKey(
        GeneratedReport,
        on_delete=models.CASCADE,
        related_name='deliveries'
    )
    
    method = models.CharField(
        max_length=20,
        choices=DeliveryMethod.choices,
        help_text=_('Delivery method')
    )
    
    recipient = models.CharField(
        max_length=200,
        help_text=_('Recipient (email, phone, etc.)')
    )
    
    status = models.CharField(
        max_length=20,
        choices=DeliveryStatus.choices,
        default=DeliveryStatus.PENDING,
        help_text=_('Delivery status')
    )
    
    message = models.TextField(
        blank=True,
        help_text=_('Delivery message or content')
    )
    
    # Tracking
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the delivery was sent')
    )
    
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the delivery was confirmed')
    )
    
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message if delivery failed')
    )
    
    # External tracking
    external_id = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('External service tracking ID')
    )
    
    retry_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of retry attempts')
    )
    
    max_retries = models.PositiveIntegerField(
        default=3,
        help_text=_('Maximum retry attempts')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_delivery'
        verbose_name = _('Report Delivery')
        verbose_name_plural = _('Report Deliveries')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.report.report_id} - {self.get_method_display()} to {self.recipient}"


class ReportAnalytics(models.Model):
    """
    Analytics and metrics for report generation and usage.
    """
    report = models.OneToOneField(
        GeneratedReport,
        on_delete=models.CASCADE,
        related_name='analytics'
    )
    
    # View metrics
    view_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times report was viewed')
    )
    
    unique_viewers = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of unique viewers')
    )
    
    first_viewed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('First view timestamp')
    )
    
    last_viewed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('Last view timestamp')
    )
    
    # Download metrics
    download_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of downloads')
    )
    
    first_downloaded_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('First download timestamp')
    )
    
    last_downloaded_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('Last download timestamp')
    )
    
    # Share metrics
    share_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times report was shared')
    )
    
    # Print metrics
    print_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times report was printed')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_analytics'
        verbose_name = _('Report Analytics')
        verbose_name_plural = _('Report Analytics')
    
    def __str__(self):
        return f"Analytics for {self.report.report_id}"
