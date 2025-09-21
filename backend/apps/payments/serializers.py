"""
Serializers for payments app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal
from .models import (
    PaymentMethod, Payment, PaymentAttempt, Discount,
    DiscountUsage, PaymentGatewayLog
)
from apps.tests.models import TestBooking

User = get_user_model()


class PaymentMethodSerializer(serializers.ModelSerializer):
    """
    Serializer for payment methods.
    """
    
    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'name', 'method_type', 'description', 'is_active',
            'is_online', 'processing_fee_percentage', 'processing_fee_fixed',
            'gateway_name', 'icon', 'display_order'
        ]
        read_only_fields = ['id']


class PaymentAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer for payment attempts.
    """
    
    class Meta:
        model = PaymentAttempt
        fields = [
            'id', 'attempt_number', 'status', 'initiated_at',
            'completed_at', 'error_code', 'error_message'
        ]
        read_only_fields = [
            'id', 'attempt_number', 'initiated_at', 'completed_at'
        ]


class PaymentSerializer(serializers.ModelSerializer):
    """
    Serializer for payments.
    """
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    payment_method_name = serializers.CharField(source='payment_method.name', read_only=True)
    attempts = PaymentAttemptSerializer(many=True, read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_id', 'booking', 'booking_id', 'payment_method',
            'payment_method_name', 'payment_type', 'status', 'amount',
            'processing_fee', 'total_amount', 'currency', 'gateway_transaction_id',
            'customer_name', 'customer_email', 'customer_phone',
            'payment_date', 'failure_reason', 'notes', 'refund_amount',
            'refund_date', 'refund_reason', 'attempts', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'payment_id', 'booking_id', 'payment_method_name',
            'gateway_transaction_id', 'payment_date', 'attempts',
            'created_at', 'updated_at'
        ]


class PaymentListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for payment lists.
    """
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    payment_method_name = serializers.CharField(source='payment_method.name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_id', 'booking_id', 'payment_method_name',
            'status', 'amount', 'total_amount', 'payment_date', 'created_at'
        ]


class PaymentInitiationSerializer(serializers.Serializer):
    """
    Serializer for payment initiation requests.
    """
    booking_id = serializers.IntegerField()
    payment_method_id = serializers.IntegerField()
    return_url = serializers.URLField(required=False)
    cancel_url = serializers.URLField(required=False)
    
    def validate_booking_id(self, value):
        """Validate booking exists and is payable."""
        try:
            booking = TestBooking.objects.get(id=value)
            
            # Check if booking belongs to current user (for patients)
            user = self.context['request'].user
            if user.is_patient and booking.patient != user:
                raise serializers.ValidationError("You can only pay for your own bookings.")
            
            # Check if booking is in a payable state
            if booking.status not in ['pending', 'confirmed']:
                raise serializers.ValidationError("This booking cannot be paid for in its current state.")
            
            # Check if already paid
            completed_payments = booking.payments.filter(
                status=Payment.PaymentStatus.COMPLETED
            ).aggregate(total=models.Sum('amount'))['total'] or 0
            
            if completed_payments >= booking.total_amount:
                raise serializers.ValidationError("This booking is already fully paid.")
            
            return value
            
        except TestBooking.DoesNotExist:
            raise serializers.ValidationError("Booking not found.")
    
    def validate_payment_method_id(self, value):
        """Validate payment method exists and is active."""
        try:
            payment_method = PaymentMethod.objects.get(id=value, is_active=True)
            return value
        except PaymentMethod.DoesNotExist:
            raise serializers.ValidationError("Payment method not found or inactive.")


class DiscountSerializer(serializers.ModelSerializer):
    """
    Serializer for discounts.
    """
    applicable_tests_count = serializers.SerializerMethodField()
    applicable_packages_count = serializers.SerializerMethodField()
    is_currently_valid = serializers.SerializerMethodField()
    
    class Meta:
        model = Discount
        fields = [
            'id', 'code', 'name', 'description', 'discount_type',
            'percentage_value', 'fixed_amount', 'applicable_on',
            'minimum_order_value', 'maximum_discount', 'usage_limit',
            'usage_limit_per_user', 'used_count', 'valid_from',
            'valid_until', 'is_active', 'is_public',
            'applicable_tests_count', 'applicable_packages_count',
            'is_currently_valid', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'used_count', 'applicable_tests_count',
            'applicable_packages_count', 'is_currently_valid',
            'created_at', 'updated_at'
        ]
    
    def get_applicable_tests_count(self, obj):
        """Get count of applicable tests."""
        return obj.applicable_tests.count()
    
    def get_applicable_packages_count(self, obj):
        """Get count of applicable packages."""
        return obj.applicable_packages.count()
    
    def get_is_currently_valid(self, obj):
        """Check if discount is currently valid."""
        return obj.is_valid()


class DiscountValidationSerializer(serializers.Serializer):
    """
    Serializer for discount code validation.
    """
    code = serializers.CharField(max_length=20)
    booking_id = serializers.IntegerField()
    
    def validate(self, attrs):
        """Validate discount code against booking."""
        code = attrs.get('code')
        booking_id = attrs.get('booking_id')
        user = self.context['request'].user
        
        try:
            # Get discount
            discount = Discount.objects.get(code=code, is_active=True)
            
            # Check if discount is valid
            if not discount.is_valid():
                raise serializers.ValidationError({'code': 'This discount code is not valid or has expired.'})
            
            # Get booking
            booking = TestBooking.objects.get(id=booking_id)
            
            # Check user permission for booking
            if user.is_patient and booking.patient != user:
                raise serializers.ValidationError({'booking_id': 'You can only apply discounts to your own bookings.'})
            
            # Check usage limit per user
            if discount.usage_limit_per_user:
                user_usage_count = DiscountUsage.objects.filter(
                    discount=discount,
                    user=booking.patient
                ).count()
                
                if user_usage_count >= discount.usage_limit_per_user:
                    raise serializers.ValidationError({'code': 'You have already used this discount code the maximum number of times.'})
            
            # Check minimum order value
            if discount.minimum_order_value and booking.subtotal < discount.minimum_order_value:
                raise serializers.ValidationError({
                    'code': f'Minimum order value of ₹{discount.minimum_order_value} required for this discount.'
                })
            
            # Calculate discount amount
            discount_amount = discount.calculate_discount(booking.subtotal)
            
            attrs['discount'] = discount
            attrs['booking'] = booking
            attrs['discount_amount'] = discount_amount
            
            return attrs
            
        except Discount.DoesNotExist:
            raise serializers.ValidationError({'code': 'Invalid discount code.'})
        except TestBooking.DoesNotExist:
            raise serializers.ValidationError({'booking_id': 'Booking not found.'})


class DiscountUsageSerializer(serializers.ModelSerializer):
    """
    Serializer for discount usage tracking.
    """
    discount_code = serializers.CharField(source='discount.code', read_only=True)
    discount_name = serializers.CharField(source='discount.name', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    booking_id = serializers.CharField(source='booking.booking_id', read_only=True)
    
    class Meta:
        model = DiscountUsage
        fields = [
            'id', 'discount_code', 'discount_name', 'user_name',
            'booking_id', 'discount_amount', 'used_at'
        ]
        read_only_fields = ['id', 'used_at']


class PaymentStatsSerializer(serializers.Serializer):
    """
    Serializer for payment statistics.
    """
    total_payments = serializers.IntegerField()
    completed_payments = serializers.IntegerField()
    failed_payments = serializers.IntegerField()
    pending_payments = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_refunds = serializers.DecimalField(max_digits=12, decimal_places=2)
    payments_by_method = serializers.DictField()
    monthly_revenue = serializers.ListField()
    average_transaction_value = serializers.DecimalField(max_digits=10, decimal_places=2)


class RefundRequestSerializer(serializers.Serializer):
    """
    Serializer for refund requests.
    """
    payment_id = serializers.IntegerField()
    refund_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    reason = serializers.CharField(max_length=500)
    
    def validate_payment_id(self, value):
        """Validate payment exists and is refundable."""
        user = self.context['request'].user
        
        try:
            if user.is_admin or user.is_superuser:
                payment = Payment.objects.get(id=value)
            else:
                # Regular users can only refund their own payments
                payment = Payment.objects.get(
                    id=value,
                    booking__patient=user
                )
            
            if not payment.is_refundable:
                raise serializers.ValidationError("This payment cannot be refunded.")
            
            return value
            
        except Payment.DoesNotExist:
            raise serializers.ValidationError("Payment not found or you don't have permission to refund it.")
    
    def validate(self, attrs):
        """Validate refund amount."""
        payment_id = attrs.get('payment_id')
        refund_amount = attrs.get('refund_amount')
        
        payment = Payment.objects.get(id=payment_id)
        
        if refund_amount <= 0:
            raise serializers.ValidationError({'refund_amount': 'Refund amount must be greater than 0.'})
        
        if refund_amount > payment.remaining_refund_amount:
            raise serializers.ValidationError({
                'refund_amount': f'Refund amount cannot exceed ₹{payment.remaining_refund_amount}.'
            })
        
        attrs['payment'] = payment
        return attrs


class PaymentWebhookSerializer(serializers.Serializer):
    """
    Serializer for payment gateway webhooks.
    """
    gateway_name = serializers.CharField(max_length=50)
    event_type = serializers.CharField(max_length=50)
    transaction_id = serializers.CharField(max_length=100)
    status = serializers.CharField(max_length=20)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    currency = serializers.CharField(max_length=3, required=False)
    gateway_data = serializers.JSONField(required=False)
    
    def validate_transaction_id(self, value):
        """Validate transaction ID exists in our system."""
        try:
            payment = Payment.objects.get(gateway_transaction_id=value)
            return value
        except Payment.DoesNotExist:
            raise serializers.ValidationError("Transaction not found in our system.")
