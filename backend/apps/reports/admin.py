"""
Admin configuration for reports app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    ReportTemplate, GeneratedReport, ReportSection,
    ReportDelivery, ReportAnalytics
)


class ReportSectionInline(admin.TabularInline):
    """
    Inline for report sections.
    """
    model = ReportSection
    extra = 0
    fields = ['name', 'section_type', 'order', 'is_required', 'is_active']
    ordering = ['order']


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    """
    Report Template admin configuration.
    """
    list_display = [
        'name', 'report_type', 'include_logo', 'include_patient_info',
        'is_active', 'created_by', 'created_at'
    ]
    list_filter = ['report_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [ReportSectionInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'report_type', 'description')
        }),
        ('Content', {
            'fields': ('header_content', 'footer_content', 'css_styles')
        }),
        ('Settings', {
            'fields': (
                'include_logo', 'include_patient_info', 'include_reference_ranges',
                'include_charts', 'watermark_text'
            )
        }),
        ('Status', {
            'fields': ('is_active', 'created_by')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        """Set created_by to current user if not set."""
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


class ReportDeliveryInline(admin.TabularInline):
    """
    Inline for report deliveries.
    """
    model = ReportDelivery
    extra = 0
    readonly_fields = ['status', 'sent_at', 'delivered_at', 'error_message']
    fields = ['method', 'recipient', 'status', 'sent_at', 'error_message']


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    """
    Generated Report admin configuration.
    """
    list_display = [
        'report_id', 'booking', 'title', 'format', 'status',
        'file_size_display', 'download_count', 'created_at'
    ]
    list_filter = ['format', 'status', 'created_at']
    search_fields = [
        'report_id', 'title', 'booking__booking_id',
        'booking__patient__first_name', 'booking__patient__last_name'
    ]
    readonly_fields = [
        'report_id', 'file_size', 'generation_time', 'download_count',
        'last_downloaded_at', 'created_at', 'updated_at'
    ]
    inlines = [ReportDeliveryInline]
    
    fieldsets = (
        ('Report Information', {
            'fields': ('report_id', 'booking', 'template', 'title', 'format')
        }),
        ('Generation', {
            'fields': (
                'status', 'generated_by', 'generation_time', 'error_message'
            )
        }),
        ('File Information', {
            'fields': ('file_path', 'file_size', 'html_content')
        }),
        ('Delivery Tracking', {
            'fields': (
                'email_sent', 'email_sent_at', 'download_count', 'last_downloaded_at'
            )
        }),
    )
    
    def file_size_display(self, obj):
        """Display file size in human readable format."""
        if obj.file_size:
            if obj.file_size < 1024:
                return f"{obj.file_size} B"
            elif obj.file_size < 1024 * 1024:
                return f"{obj.file_size / 1024:.1f} KB"
            else:
                return f"{obj.file_size / (1024 * 1024):.1f} MB"
        return "N/A"
    file_size_display.short_description = 'File Size'


@admin.register(ReportSection)
class ReportSectionAdmin(admin.ModelAdmin):
    """
    Report Section admin configuration.
    """
    list_display = [
        'template', 'name', 'section_type', 'order',
        'is_required', 'is_active', 'created_at'
    ]
    list_filter = ['section_type', 'is_required', 'is_active', 'template']
    search_fields = ['name', 'template__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('template', 'name', 'section_type')
        }),
        ('Content', {
            'fields': ('content',)
        }),
        ('Settings', {
            'fields': ('order', 'is_required', 'is_active')
        }),
    )


@admin.register(ReportDelivery)
class ReportDeliveryAdmin(admin.ModelAdmin):
    """
    Report Delivery admin configuration.
    """
    list_display = [
        'report', 'method', 'recipient', 'status',
        'sent_at', 'retry_count', 'created_at'
    ]
    list_filter = ['method', 'status', 'created_at']
    search_fields = ['report__report_id', 'recipient']
    readonly_fields = [
        'status', 'sent_at', 'delivered_at', 'error_message',
        'external_id', 'retry_count', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Delivery Information', {
            'fields': ('report', 'method', 'recipient', 'message')
        }),
        ('Status', {
            'fields': ('status', 'sent_at', 'delivered_at', 'error_message')
        }),
        ('Tracking', {
            'fields': ('external_id', 'retry_count', 'max_retries')
        }),
    )


@admin.register(ReportAnalytics)
class ReportAnalyticsAdmin(admin.ModelAdmin):
    """
    Report Analytics admin configuration.
    """
    list_display = [
        'report', 'view_count', 'download_count', 'share_count',
        'print_count', 'last_viewed_at', 'created_at'
    ]
    search_fields = ['report__report_id', 'report__booking__booking_id']
    readonly_fields = [
        'view_count', 'unique_viewers', 'first_viewed_at', 'last_viewed_at',
        'download_count', 'first_downloaded_at', 'last_downloaded_at',
        'share_count', 'print_count', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('View Metrics', {
            'fields': (
                'view_count', 'unique_viewers', 'first_viewed_at', 'last_viewed_at'
            )
        }),
        ('Download Metrics', {
            'fields': (
                'download_count', 'first_downloaded_at', 'last_downloaded_at'
            )
        }),
        ('Other Metrics', {
            'fields': ('share_count', 'print_count')
        }),
    )
    
    def has_add_permission(self, request):
        """Disable manual creation of analytics."""
        return False
