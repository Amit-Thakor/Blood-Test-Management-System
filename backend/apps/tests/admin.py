"""
Admin configuration for tests app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    TestCategory, BloodTest, TestPackage, TestBooking,
    TestBookingItem, TestResult, LabLocation
)


@admin.register(TestCategory)
class TestCategoryAdmin(admin.ModelAdmin):
    """
    Test Category admin configuration.
    """
    list_display = ['name', 'color_display', 'test_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    def color_display(self, obj):
        """Display color as a colored box."""
        return format_html(
            '<div style="width: 20px; height: 20px; background-color: {}; border: 1px solid #ccc;"></div>',
            obj.color
        )
    color_display.short_description = 'Color'
    
    def test_count(self, obj):
        """Display number of tests in category."""
        return obj.tests.filter(is_active=True).count()
    test_count.short_description = 'Active Tests'


@admin.register(BloodTest)
class BloodTestAdmin(admin.ModelAdmin):
    """
    Blood Test admin configuration.
    """
    list_display = [
        'name', 'code', 'category', 'price', 'fasting_required',
        'sample_type', 'is_active', 'created_at'
    ]
    list_filter = [
        'category', 'fasting_required', 'sample_type', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'category', 'description')
        }),
        ('Test Details', {
            'fields': (
                'preparation_instructions', 'price', 'duration_hours',
                'fasting_required', 'sample_type'
            )
        }),
        ('Reference Range', {
            'fields': ('normal_range_min', 'normal_range_max', 'unit'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


class TestBookingItemInline(admin.TabularInline):
    """
    Inline for test booking items.
    """
    model = TestBookingItem
    extra = 0
    readonly_fields = ['price']


@admin.register(TestPackage)
class TestPackageAdmin(admin.ModelAdmin):
    """
    Test Package admin configuration.
    """
    list_display = [
        'name', 'code', 'original_price', 'discounted_price',
        'discount_percentage', 'is_popular', 'is_active', 'created_at'
    ]
    list_filter = ['is_popular', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['discount_percentage', 'created_at', 'updated_at']
    filter_horizontal = ['tests']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'description')
        }),
        ('Tests', {
            'fields': ('tests',)
        }),
        ('Pricing', {
            'fields': ('original_price', 'discounted_price', 'discount_percentage')
        }),
        ('Settings', {
            'fields': ('is_popular', 'is_active')
        }),
    )


@admin.register(TestBooking)
class TestBookingAdmin(admin.ModelAdmin):
    """
    Test Booking admin configuration.
    """
    list_display = [
        'booking_id', 'patient', 'booking_type', 'status',
        'preferred_date', 'total_amount', 'created_at'
    ]
    list_filter = [
        'booking_type', 'status', 'preferred_date', 'created_at'
    ]
    search_fields = [
        'booking_id', 'patient__first_name', 'patient__last_name',
        'patient__email'
    ]
    readonly_fields = ['booking_id', 'created_at', 'updated_at']
    inlines = [TestBookingItemInline]
    
    fieldsets = (
        ('Booking Information', {
            'fields': (
                'booking_id', 'patient', 'booking_type', 'status'
            )
        }),
        ('Scheduling', {
            'fields': (
                'preferred_date', 'preferred_time_slot',
                'scheduled_date', 'scheduled_time', 'collection_address'
            )
        }),
        ('Pricing', {
            'fields': (
                'subtotal', 'discount_amount', 'tax_amount', 'total_amount'
            )
        }),
        ('Assignment', {
            'fields': ('assigned_staff',)
        }),
        ('Notes', {
            'fields': ('patient_notes', 'staff_notes'),
            'classes': ('collapse',)
        }),
    )


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    """
    Test Result admin configuration.
    """
    list_display = [
        'booking', 'test', 'value', 'status', 'processed_by',
        'verified_by', 'created_at'
    ]
    list_filter = [
        'status', 'test__category', 'processed_by', 'verified_by', 'created_at'
    ]
    search_fields = [
        'booking__booking_id', 'test__name', 'booking__patient__first_name',
        'booking__patient__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Test Information', {
            'fields': ('booking', 'test')
        }),
        ('Results', {
            'fields': ('value', 'text_result', 'status', 'reference_range', 'unit')
        }),
        ('Comments', {
            'fields': ('comments',)
        }),
        ('Processing', {
            'fields': ('processed_by', 'verified_by', 'verified_at')
        }),
    )


@admin.register(LabLocation)
class LabLocationAdmin(admin.ModelAdmin):
    """
    Lab Location admin configuration.
    """
    list_display = [
        'name', 'city', 'state', 'phone_number',
        'home_collection_available', 'is_active', 'created_at'
    ]
    list_filter = [
        'city', 'state', 'home_collection_available', 'is_active', 'created_at'
    ]
    search_fields = ['name', 'city', 'state', 'address']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'address', 'city', 'state', 'postal_code')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'email')
        }),
        ('Operating Hours', {
            'fields': ('opening_time', 'closing_time')
        }),
        ('Services', {
            'fields': ('home_collection_available',)
        }),
        ('Location', {
            'fields': ('latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
