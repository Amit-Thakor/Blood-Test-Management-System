"""
Serializers for reports app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    ReportTemplate, GeneratedReport, ReportSection,
    ReportDelivery, ReportAnalytics
)
from apps.tests.models import TestBooking

User = get_user_model()


class ReportSectionSerializer(serializers.ModelSerializer):
    """
    Serializer for report sections.
    """
    
    class Meta:
        model = ReportSection
        fields = [
            'id', 'name', 'section_type', 'content', 'order',
            'is_required', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ReportTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for report templates.
    """
    sections = ReportSectionSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ReportTemplate
        fields = [
            'id', 'name', 'report_type', 'description', 'header_content',
            'footer_content', 'css_styles', 'include_logo', 'include_patient_info',
            'include_reference_ranges', 'include_charts', 'watermark_text',
            'is_active', 'created_by', 'created_by_name', 'sections',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by_name', 'sections', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        """Set created_by to current user."""
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class ReportDeliverySerializer(serializers.ModelSerializer):
    """
    Serializer for report deliveries.
    """
    
    class Meta:
        model = ReportDelivery
        fields = [
            'id', 'method', 'recipient', 'status', 'message',
            'sent_at', 'delivered_at', 'error_message', 'external_id',
            'retry_count', 'max_retries', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'status', 'sent_at', 'delivered_at', 'error_message',
            'external_id', 'retry_count', 'created_at', 'updated_at'
        ]


class ReportAnalyticsSerializer(serializers.ModelSerializer):
    """
    Serializer for report analytics.
    """
    
    class Meta:
        model = ReportAnalytics
        fields = [
            'view_count', 'unique_viewers', 'first_viewed_at', 'last_viewed_at',
            'download_count', 'first_downloaded_at', 'last_downloaded_at',
            'share_count', 'print_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'view_count', 'unique_viewers', 'first_viewed_at', 'last_viewed_at',
            'download_count', 'first_downloaded_at', 'last_downloaded_at',
            'share_count', 'print_count', 'created_at', 'updated_at'
        ]


class GeneratedReportSerializer(serializers.ModelSerializer):
    """
    Serializer for generated reports.
    """
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    patient_name = serializers.CharField(source='booking.patient.get_full_name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)
    deliveries = ReportDeliverySerializer(many=True, read_only=True)
    analytics = ReportAnalyticsSerializer(read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = GeneratedReport
        fields = [
            'id', 'report_id', 'booking', 'booking_id', 'patient_name',
            'template', 'template_name', 'title', 'format', 'status',
            'file_path', 'file_url', 'file_size', 'generated_by',
            'generated_by_name', 'generation_time', 'error_message',
            'email_sent', 'email_sent_at', 'download_count',
            'last_downloaded_at', 'deliveries', 'analytics',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'report_id', 'booking_id', 'patient_name', 'template_name',
            'generated_by_name', 'file_url', 'file_size', 'generation_time',
            'error_message', 'email_sent', 'email_sent_at', 'download_count',
            'last_downloaded_at', 'deliveries', 'analytics', 'created_at', 'updated_at'
        ]
    
    def get_file_url(self, obj):
        """Get file download URL."""
        if obj.file_path:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file_path.url)
        return None


class GeneratedReportListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for report lists.
    """
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    patient_name = serializers.CharField(source='booking.patient.get_full_name', read_only=True)
    
    class Meta:
        model = GeneratedReport
        fields = [
            'id', 'report_id', 'booking_id', 'patient_name', 'title',
            'format', 'status', 'file_size', 'download_count',
            'created_at'
        ]


class ReportGenerationRequestSerializer(serializers.Serializer):
    """
    Serializer for report generation requests.
    """
    booking_id = serializers.IntegerField()
    template_id = serializers.IntegerField(required=False)
    format = serializers.ChoiceField(
        choices=GeneratedReport.ReportFormat.choices,
        default=GeneratedReport.ReportFormat.PDF
    )
    title = serializers.CharField(max_length=200, required=False)
    include_charts = serializers.BooleanField(default=False)
    watermark = serializers.CharField(max_length=100, required=False, allow_blank=True)
    
    def validate_booking_id(self, value):
        """Validate booking exists and user has access."""
        user = self.context['request'].user
        
        try:
            booking = TestBooking.objects.get(id=value)
            
            # Check permissions
            if not (user.is_admin or user.is_superuser or 
                   user.is_lab_staff or booking.patient == user):
                raise serializers.ValidationError("You don't have permission to generate reports for this booking.")
            
            # Check if booking has results
            if not booking.results.exists():
                raise serializers.ValidationError("Cannot generate report. No test results available for this booking.")
            
            return value
            
        except TestBooking.DoesNotExist:
            raise serializers.ValidationError("Booking not found.")
    
    def validate_template_id(self, value):
        """Validate template exists and is active."""
        if value:
            try:
                template = ReportTemplate.objects.get(id=value, is_active=True)
                return value
            except ReportTemplate.DoesNotExist:
                raise serializers.ValidationError("Template not found or inactive.")
        return value


class ReportDeliveryRequestSerializer(serializers.Serializer):
    """
    Serializer for report delivery requests.
    """
    report_id = serializers.IntegerField()
    method = serializers.ChoiceField(choices=ReportDelivery.DeliveryMethod.choices)
    recipient = serializers.CharField(max_length=200)
    message = serializers.CharField(required=False, allow_blank=True)
    
    def validate_report_id(self, value):
        """Validate report exists and user has access."""
        user = self.context['request'].user
        
        try:
            report = GeneratedReport.objects.get(id=value)
            
            # Check permissions
            if not (user.is_admin or user.is_superuser or 
                   user.is_lab_staff or report.booking.patient == user):
                raise serializers.ValidationError("You don't have permission to deliver this report.")
            
            if report.status != GeneratedReport.ReportStatus.COMPLETED:
                raise serializers.ValidationError("Report is not ready for delivery.")
            
            return value
            
        except GeneratedReport.DoesNotExist:
            raise serializers.ValidationError("Report not found.")
    
    def validate(self, attrs):
        """Validate recipient based on delivery method."""
        method = attrs.get('method')
        recipient = attrs.get('recipient')
        
        if method == ReportDelivery.DeliveryMethod.EMAIL:
            # Validate email format
            from django.core.validators import validate_email
            from django.core.exceptions import ValidationError
            try:
                validate_email(recipient)
            except ValidationError:
                raise serializers.ValidationError({'recipient': 'Invalid email address.'})
        
        elif method in [ReportDelivery.DeliveryMethod.SMS, ReportDelivery.DeliveryMethod.WHATSAPP]:
            # Validate phone number format
            import re
            phone_pattern = r'^\+?1?\d{9,15}$'
            if not re.match(phone_pattern, recipient):
                raise serializers.ValidationError({'recipient': 'Invalid phone number format.'})
        
        return attrs


class ReportStatsSerializer(serializers.Serializer):
    """
    Serializer for report statistics.
    """
    total_reports = serializers.IntegerField()
    completed_reports = serializers.IntegerField()
    failed_reports = serializers.IntegerField()
    total_downloads = serializers.IntegerField()
    reports_by_format = serializers.DictField()
    reports_by_template = serializers.ListField()
    monthly_reports = serializers.ListField()
    delivery_stats = serializers.DictField()
