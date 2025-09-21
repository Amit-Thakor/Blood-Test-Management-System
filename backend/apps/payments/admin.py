"""
Admin configuration for payments app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    PaymentMethod, Payment, PaymentAttempt, Discount,
    DiscountUsage, PaymentGatewayLog
)


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    """
    Payment Method admin configuration.
    """
    list_display = [
        'name', 'method_type', 'is_active', 'is_online',
        'processing_fee_percentage', 'processing_fee_fixed',
        'gateway_name', 'display_order'
    ]
    list_filter = ['method_type', 'is_active', 'is_online', 'gateway_name']
    search_fields = ['name', 'gateway_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'method_type', 'description')
        }),
        ('Configuration', {
            'fields': ('is_active', 'is_online', 'gateway_name', 'gateway_config')
        }),
        ('Fees', {
            'fields': ('processing_fee_percentage', 'processing_fee_fixed')
        }),
        ('Display', {
            'fields': ('icon', 'display_order')
        }),
    )


class PaymentAttemptInline(admin.TabularInline):
    """
    Inline for payment attempts.
    """
    model = PaymentAttempt
    extra = 0
    readonly_fields = ['attempt_number', 'status', 'initiated_at', 'completed_at', 'error_message']
    fields = ['attempt_number', 'status', 'initiated_at', 'completed_at', 'error_message']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """
    Payment admin configuration.
    """
    list_display = [
        'payment_id', 'booking', 'payment_method', 'status',
        'amount_display', 'total_amount_display', 'payment_date', 'created_at'
    ]
    list_filter = ['status', 'payment_type', 'payment_method', 'created_at']
    search_fields = [
        'payment_id', 'booking__booking_id', 'customer_name',
        'customer_email', 'gateway_transaction_id'
    ]
    readonly_fields = [
        'payment_id', 'gateway_transaction_id', 'payment_date',
        'created_at', 'updated_at'
    ]
    inlines = [PaymentAttemptInline]
    
    fieldsets = (
        ('Payment Information', {
            'fields': (
                'payment_id', 'booking', 'payment_method', 'payment_type', 'status'
            )
        }),
        ('Amount Details', {
            'fields': ('amount', 'processing_fee', 'total_amount', 'currency')
        }),
        ('Customer Information', {
            'fields': ('customer_name', 'customer_email', 'customer_phone')
        }),
        ('Gateway Details', {
            'fields': ('gateway_transaction_id', 'gateway_response')
        }),
        ('Payment Status', {
            'fields': ('payment_date', 'failure_reason', 'notes')
        }),
        ('Refund Information', {
            'fields': ('refund_amount', 'refund_date', 'refund_reason')
        }),
    )
    
    def amount_display(self, obj):
        """Display amount with currency."""
        return f"₹{obj.amount}"
    amount_display.short_description = 'Amount'
    
    def total_amount_display(self, obj):
        """Display total amount with currency."""
        return f"₹{obj.total_amount}"
    total_amount_display.short_description = 'Total Amount'


@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):
    """
    Discount admin configuration.
    """
    list_display = [
        'code', 'name', 'discount_type', 'discount_value_display',
        'used_count', 'usage_limit', 'is_active', 'valid_until'
    ]
    list_filter = ['discount_type', 'applicable_on', 'is_active', 'is_public']
    search_fields = ['code', 'name', 'description']
    readonly_fields = ['used_count', 'created_at', 'updated_at']
    filter_horizontal = ['applicable_tests', 'applicable_packages']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('code', 'name', 'description')
        }),
        ('Discount Configuration', {
            'fields': (
                'discount_type', 'percentage_value', 'fixed_amount',
                'applicable_on', 'minimum_order_value', 'maximum_discount'
            )
        }),
        ('Usage Limits', {
            'fields': ('usage_limit', 'usage_limit_per_user', 'used_count')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_until')
        }),
        ('Settings', {
            'fields': ('is_active', 'is_public')
        }),
        ('Applicable Items', {
            'fields': ('applicable_tests', 'applicable_packages'),
            'classes': ('collapse',)
        }),
    )
    
    def discount_value_display(self, obj):
        """Display discount value based on type."""
        if obj.discount_type == obj.DiscountType.PERCENTAGE:
            return f"{obj.percentage_value}%"
        elif obj.discount_type == obj.DiscountType.FIXED_AMOUNT:
            return f"₹{obj.fixed_amount}"
        else:
            return "Free Test"
    discount_value_display.short_description = 'Discount Value'


@admin.register(DiscountUsage)
class DiscountUsageAdmin(admin.ModelAdmin):
    """
    Discount Usage admin configuration.
    """
    list_display = [
        'discount', 'user', 'booking', 'discount_amount_display', 'used_at'
    ]
    list_filter = ['discount', 'used_at']
    search_fields = [
        'discount__code', 'user__first_name', 'user__last_name',
        'booking__booking_id'
    ]
    readonly_fields = ['used_at']
    
    def discount_amount_display(self, obj):
        """Display discount amount with currency."""
        return f"₹{obj.discount_amount}"
    discount_amount_display.short_description = 'Discount Amount'


@admin.register(PaymentGatewayLog)
class PaymentGatewayLogAdmin(admin.ModelAdmin):
    """
    Payment Gateway Log admin configuration.
    """
    list_display = [
        'payment', 'gateway_name', 'log_type', 'endpoint',
        'status_code', 'created_at'
    ]
    list_filter = ['gateway_name', 'log_type', 'status_code', 'created_at']
    search_fields = ['payment__payment_id', 'endpoint', 'error_message']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Log Information', {
            'fields': ('payment', 'gateway_name', 'log_type', 'endpoint')
        }),
        ('Request/Response', {
            'fields': ('request_data', 'response_data', 'status_code')
        }),
        ('Error Details', {
            'fields': ('error_message',)
        }),
    )
    
    def has_add_permission(self, request):
        """Disable manual creation of logs."""
        return False
