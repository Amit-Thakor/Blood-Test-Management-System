"""
Models for payment processing and management.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from decimal import Decimal
from django.core.validators import MinValueValidator
from apps.tests.models import TestBooking

User = get_user_model()


class PaymentMethod(models.Model):
    """
    Available payment methods in the system.
    """
    
    class MethodType(models.TextChoices):
        CREDIT_CARD = 'credit_card', _('Credit Card')
        DEBIT_CARD = 'debit_card', _('Debit Card')
        UPI = 'upi', _('UPI')
        NET_BANKING = 'net_banking', _('Net Banking')
        WALLET = 'wallet', _('Digital Wallet')
        CASH = 'cash', _('Cash')
        BANK_TRANSFER = 'bank_transfer', _('Bank Transfer')
    
    name = models.CharField(
        max_length=100,
        help_text=_('Payment method name')
    )
    
    method_type = models.CharField(
        max_length=20,
        choices=MethodType.choices,
        help_text=_('Type of payment method')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Payment method description')
    )
    
    # Configuration
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this payment method is active')
    )
    
    is_online = models.BooleanField(
        default=True,
        help_text=_('Whether this is an online payment method')
    )
    
    processing_fee_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Processing fee percentage')
    )
    
    processing_fee_fixed = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Fixed processing fee amount')
    )
    
    # Gateway configuration
    gateway_name = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Payment gateway name (e.g., Stripe, Razorpay)')
    )
    
    gateway_config = models.JSONField(
        default=dict,
        help_text=_('Gateway-specific configuration')
    )
    
    # Display settings
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Icon class for UI display')
    )
    
    display_order = models.PositiveIntegerField(
        default=0,
        help_text=_('Display order in payment options')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payment_method'
        verbose_name = _('Payment Method')
        verbose_name_plural = _('Payment Methods')
        ordering = ['display_order', 'name']
    
    def __str__(self):
        return self.name


class Payment(models.Model):
    """
    Payment transactions for test bookings.
    """
    
    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
        REFUNDED = 'refunded', _('Refunded')
        PARTIALLY_REFUNDED = 'partially_refunded', _('Partially Refunded')
    
    class PaymentType(models.TextChoices):
        BOOKING = 'booking', _('Booking Payment')
        REFUND = 'refund', _('Refund')
        PARTIAL_PAYMENT = 'partial_payment', _('Partial Payment')
        ADDITIONAL_CHARGE = 'additional_charge', _('Additional Charge')
    
    payment_id = models.CharField(
        max_length=50,
        unique=True,
        help_text=_('Unique payment identifier')
    )
    
    booking = models.ForeignKey(
        TestBooking,
        on_delete=models.CASCADE,
        related_name='payments',
        help_text=_('Associated test booking')
    )
    
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        help_text=_('Payment method used')
    )
    
    payment_type = models.CharField(
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.BOOKING,
        help_text=_('Type of payment')
    )
    
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        help_text=_('Payment status')
    )
    
    # Amount details
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text=_('Payment amount')
    )
    
    processing_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Processing fee charged')
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text=_('Total amount including fees')
    )
    
    currency = models.CharField(
        max_length=3,
        default='INR',
        help_text=_('Payment currency')
    )
    
    # Gateway details
    gateway_transaction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Gateway transaction ID')
    )
    
    gateway_response = models.JSONField(
        default=dict,
        help_text=_('Gateway response data')
    )
    
    # Customer details
    customer_name = models.CharField(
        max_length=200,
        help_text=_('Customer name for payment')
    )
    
    customer_email = models.EmailField(
        help_text=_('Customer email for payment')
    )
    
    customer_phone = models.CharField(
        max_length=17,
        blank=True,
        help_text=_('Customer phone for payment')
    )
    
    # Payment details
    payment_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When payment was completed')
    )
    
    failure_reason = models.TextField(
        blank=True,
        help_text=_('Reason for payment failure')
    )
    
    notes = models.TextField(
        blank=True,
        help_text=_('Additional notes about the payment')
    )
    
    # Refund details
    refund_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Amount refunded')
    )
    
    refund_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When refund was processed')
    )
    
    refund_reason = models.TextField(
        blank=True,
        help_text=_('Reason for refund')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payment'
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment {self.payment_id} - {self.booking.booking_id}"
    
    def save(self, *args, **kwargs):
        """Generate payment ID if not provided."""
        if not self.payment_id:
            import uuid
            self.payment_id = f"PAY{uuid.uuid4().hex[:8].upper()}"
        
        # Calculate total amount including processing fee
        if not self.total_amount:
            self.total_amount = self.amount + self.processing_fee
        
        super().save(*args, **kwargs)
    
    @property
    def is_refundable(self):
        """Check if payment can be refunded."""
        return (self.status == self.PaymentStatus.COMPLETED and 
                self.refund_amount < self.amount)
    
    @property
    def remaining_refund_amount(self):
        """Get remaining amount that can be refunded."""
        if self.status == self.PaymentStatus.COMPLETED:
            return self.amount - self.refund_amount
        return 0


class PaymentAttempt(models.Model):
    """
    Track payment attempts for debugging and analytics.
    """
    
    class AttemptStatus(models.TextChoices):
        INITIATED = 'initiated', _('Initiated')
        GATEWAY_REDIRECT = 'gateway_redirect', _('Gateway Redirect')
        GATEWAY_CALLBACK = 'gateway_callback', _('Gateway Callback')
        SUCCESS = 'success', _('Success')
        FAILED = 'failed', _('Failed')
        TIMEOUT = 'timeout', _('Timeout')
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    
    attempt_number = models.PositiveIntegerField(
        help_text=_('Attempt sequence number')
    )
    
    status = models.CharField(
        max_length=20,
        choices=AttemptStatus.choices,
        help_text=_('Attempt status')
    )
    
    # Request details
    request_data = models.JSONField(
        default=dict,
        help_text=_('Request data sent to gateway')
    )
    
    response_data = models.JSONField(
        default=dict,
        help_text=_('Response data from gateway')
    )
    
    # Timing
    initiated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When attempt was completed')
    )
    
    # Error details
    error_code = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Error code from gateway')
    )
    
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message from gateway')
    )
    
    # User agent and IP for fraud detection
    user_agent = models.TextField(
        blank=True,
        help_text=_('User agent string')
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text=_('IP address of the user')
    )
    
    class Meta:
        db_table = 'payment_attempt'
        verbose_name = _('Payment Attempt')
        verbose_name_plural = _('Payment Attempts')
        ordering = ['-initiated_at']
        unique_together = ['payment', 'attempt_number']
    
    def __str__(self):
        return f"Attempt {self.attempt_number} for {self.payment.payment_id}"


class Discount(models.Model):
    """
    Discount codes and promotional offers.
    """
    
    class DiscountType(models.TextChoices):
        PERCENTAGE = 'percentage', _('Percentage')
        FIXED_AMOUNT = 'fixed_amount', _('Fixed Amount')
        FREE_TEST = 'free_test', _('Free Test')
    
    class ApplicableOn(models.TextChoices):
        ALL_TESTS = 'all_tests', _('All Tests')
        SPECIFIC_TESTS = 'specific_tests', _('Specific Tests')
        PACKAGES = 'packages', _('Packages Only')
        MINIMUM_ORDER = 'minimum_order', _('Minimum Order Value')
    
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Discount code')
    )
    
    name = models.CharField(
        max_length=200,
        help_text=_('Discount name/title')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Discount description')
    )
    
    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        help_text=_('Type of discount')
    )
    
    # Discount value
    percentage_value = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Percentage discount value')
    )
    
    fixed_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Fixed discount amount')
    )
    
    # Applicability
    applicable_on = models.CharField(
        max_length=20,
        choices=ApplicableOn.choices,
        default=ApplicableOn.ALL_TESTS,
        help_text=_('What this discount applies to')
    )
    
    minimum_order_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Minimum order value for discount')
    )
    
    maximum_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Maximum discount amount')
    )
    
    # Usage limits
    usage_limit = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=_('Maximum number of times this discount can be used')
    )
    
    usage_limit_per_user = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=_('Maximum uses per user')
    )
    
    used_count = models.PositiveIntegerField(
        default=0,
        help_text=_('Number of times discount has been used')
    )
    
    # Validity
    valid_from = models.DateTimeField(
        help_text=_('Discount valid from date')
    )
    
    valid_until = models.DateTimeField(
        help_text=_('Discount valid until date')
    )
    
    # Settings
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether discount is active')
    )
    
    is_public = models.BooleanField(
        default=True,
        help_text=_('Whether discount is publicly visible')
    )
    
    # Specific tests/packages (if applicable)
    applicable_tests = models.ManyToManyField(
        'tests.BloodTest',
        blank=True,
        help_text=_('Specific tests this discount applies to')
    )
    
    applicable_packages = models.ManyToManyField(
        'tests.TestPackage',
        blank=True,
        help_text=_('Specific packages this discount applies to')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'discount'
        verbose_name = _('Discount')
        verbose_name_plural = _('Discounts')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def is_valid(self):
        """Check if discount is currently valid."""
        from django.utils import timezone
        now = timezone.now()
        
        return (self.is_active and 
                self.valid_from <= now <= self.valid_until and
                (not self.usage_limit or self.used_count < self.usage_limit))
    
    def calculate_discount(self, amount):
        """Calculate discount amount for given order amount."""
        if not self.is_valid():
            return 0
        
        if self.minimum_order_value and amount < self.minimum_order_value:
            return 0
        
        if self.discount_type == self.DiscountType.PERCENTAGE:
            discount = (amount * self.percentage_value) / 100
        elif self.discount_type == self.DiscountType.FIXED_AMOUNT:
            discount = self.fixed_amount
        else:
            discount = 0
        
        # Apply maximum discount limit
        if self.maximum_discount:
            discount = min(discount, self.maximum_discount)
        
        return discount


class DiscountUsage(models.Model):
    """
    Track discount code usage by users.
    """
    discount = models.ForeignKey(
        Discount,
        on_delete=models.CASCADE,
        related_name='usages'
    )
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='discount_usages'
    )
    
    booking = models.ForeignKey(
        TestBooking,
        on_delete=models.CASCADE,
        related_name='discount_usages'
    )
    
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text=_('Actual discount amount applied')
    )
    
    used_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'discount_usage'
        verbose_name = _('Discount Usage')
        verbose_name_plural = _('Discount Usages')
        ordering = ['-used_at']
    
    def __str__(self):
        return f"{self.discount.code} used by {self.user.get_full_name()}"


class PaymentGatewayLog(models.Model):
    """
    Log all interactions with payment gateways for debugging.
    """
    
    class LogType(models.TextChoices):
        REQUEST = 'request', _('Request')
        RESPONSE = 'response', _('Response')
        WEBHOOK = 'webhook', _('Webhook')
        ERROR = 'error', _('Error')
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.CASCADE,
        related_name='gateway_logs',
        null=True,
        blank=True
    )
    
    gateway_name = models.CharField(
        max_length=50,
        help_text=_('Payment gateway name')
    )
    
    log_type = models.CharField(
        max_length=20,
        choices=LogType.choices,
        help_text=_('Type of log entry')
    )
    
    endpoint = models.CharField(
        max_length=200,
        blank=True,
        help_text=_('API endpoint called')
    )
    
    request_data = models.JSONField(
        default=dict,
        help_text=_('Request data')
    )
    
    response_data = models.JSONField(
        default=dict,
        help_text=_('Response data')
    )
    
    status_code = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text=_('HTTP status code')
    )
    
    error_message = models.TextField(
        blank=True,
        help_text=_('Error message if any')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'payment_gateway_log'
        verbose_name = _('Payment Gateway Log')
        verbose_name_plural = _('Payment Gateway Logs')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.gateway_name} {self.log_type} - {self.created_at}"
