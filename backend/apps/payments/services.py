"""
Payment and discount service classes.
"""
import uuid
from decimal import Decimal
from django.utils import timezone
from django.db import transaction
from django.conf import settings

from .models import (
    Payment, PaymentAttempt, Discount, DiscountUsage,
    PaymentGatewayLog
)


class PaymentService:
    """
    Service class for handling payment operations.
    """
    
    def initiate_payment(self, booking, payment_method, user, return_url=None, cancel_url=None):
        """
        Initiate a payment for a booking.
        """
        try:
            with transaction.atomic():
                # Calculate amount to pay
                paid_amount = booking.payments.filter(
                    status=Payment.PaymentStatus.COMPLETED
                ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
                
                remaining_amount = booking.total_amount - paid_amount
                
                if remaining_amount <= 0:
                    return {
                        'success': False,
                        'error': 'Booking is already fully paid'
                    }
                
                # Calculate processing fee
                processing_fee = self._calculate_processing_fee(
                    remaining_amount, payment_method
                )
                
                # Create payment record
                payment = Payment.objects.create(
                    booking=booking,
                    payment_method=payment_method,
                    amount=remaining_amount,
                    processing_fee=processing_fee,
                    total_amount=remaining_amount + processing_fee,
                    customer_name=booking.patient.get_full_name(),
                    customer_email=booking.patient.email,
                    customer_phone=booking.patient.phone_number or ''
                )
                
                # Create first payment attempt
                attempt = PaymentAttempt.objects.create(
                    payment=payment,
                    attempt_number=1,
                    status=PaymentAttempt.AttemptStatus.INITIATED
                )
                
                # Process based on payment method
                if payment_method.is_online:
                    result = self._process_online_payment(
                        payment, attempt, return_url, cancel_url
                    )
                else:
                    result = self._process_offline_payment(payment, attempt)
                
                if result['success']:
                    result['payment'] = payment
                
                return result
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _calculate_processing_fee(self, amount, payment_method):
        """
        Calculate processing fee for a payment method.
        """
        percentage_fee = (amount * payment_method.processing_fee_percentage) / 100
        total_fee = percentage_fee + payment_method.processing_fee_fixed
        return total_fee
    
    def _process_online_payment(self, payment, attempt, return_url, cancel_url):
        """
        Process online payment through gateway.
        """
        try:
            gateway_name = payment.payment_method.gateway_name.lower()
            
            if gateway_name == 'razorpay':
                return self._process_razorpay_payment(payment, attempt, return_url, cancel_url)
            elif gateway_name == 'stripe':
                return self._process_stripe_payment(payment, attempt, return_url, cancel_url)
            else:
                # Mock payment for testing
                return self._process_mock_payment(payment, attempt)
                
        except Exception as e:
            attempt.status = PaymentAttempt.AttemptStatus.FAILED
            attempt.error_message = str(e)
            attempt.completed_at = timezone.now()
            attempt.save()
            
            payment.status = Payment.PaymentStatus.FAILED
            payment.failure_reason = str(e)
            payment.save()
            
            return {
                'success': False,
                'error': str(e)
            }
    
    def _process_razorpay_payment(self, payment, attempt, return_url, cancel_url):
        """
        Process payment through Razorpay (placeholder implementation).
        """
        try:
            # This would integrate with Razorpay API
            # For now, create a mock response
            
            gateway_order_id = f"order_{uuid.uuid4().hex[:12]}"
            
            # Log request
            PaymentGatewayLog.objects.create(
                payment=payment,
                gateway_name='razorpay',
                log_type=PaymentGatewayLog.LogType.REQUEST,
                endpoint='/orders',
                request_data={
                    'amount': int(payment.total_amount * 100),  # Razorpay uses paise
                    'currency': payment.currency,
                    'receipt': payment.payment_id
                }
            )
            
            # Update payment with gateway details
            payment.gateway_transaction_id = gateway_order_id
            payment.gateway_response = {
                'order_id': gateway_order_id,
                'amount': int(payment.total_amount * 100),
                'currency': payment.currency
            }
            payment.save()
            
            # Update attempt
            attempt.status = PaymentAttempt.AttemptStatus.GATEWAY_REDIRECT
            attempt.response_data = payment.gateway_response
            attempt.save()
            
            return {
                'success': True,
                'redirect_url': f'/payment/razorpay/{payment.id}',
                'payment_data': {
                    'key': settings.RAZORPAY_KEY_ID if hasattr(settings, 'RAZORPAY_KEY_ID') else 'test_key',
                    'order_id': gateway_order_id,
                    'amount': int(payment.total_amount * 100),
                    'currency': payment.currency,
                    'name': 'Blood Test Management System',
                    'description': f'Payment for booking {payment.booking.booking_id}',
                    'prefill': {
                        'name': payment.customer_name,
                        'email': payment.customer_email,
                        'contact': payment.customer_phone
                    }
                }
            }
            
        except Exception as e:
            raise e
    
    def _process_stripe_payment(self, payment, attempt, return_url, cancel_url):
        """
        Process payment through Stripe (placeholder implementation).
        """
        try:
            # This would integrate with Stripe API
            # For now, create a mock response
            
            session_id = f"cs_{uuid.uuid4().hex[:24]}"
            
            # Log request
            PaymentGatewayLog.objects.create(
                payment=payment,
                gateway_name='stripe',
                log_type=PaymentGatewayLog.LogType.REQUEST,
                endpoint='/checkout/sessions',
                request_data={
                    'amount': int(payment.total_amount * 100),  # Stripe uses cents
                    'currency': payment.currency.lower(),
                    'payment_method_types': ['card']
                }
            )
            
            # Update payment with gateway details
            payment.gateway_transaction_id = session_id
            payment.gateway_response = {
                'session_id': session_id,
                'amount': int(payment.total_amount * 100),
                'currency': payment.currency.lower()
            }
            payment.save()
            
            # Update attempt
            attempt.status = PaymentAttempt.AttemptStatus.GATEWAY_REDIRECT
            attempt.response_data = payment.gateway_response
            attempt.save()
            
            return {
                'success': True,
                'redirect_url': f'https://checkout.stripe.com/pay/{session_id}',
                'payment_data': {
                    'session_id': session_id,
                    'public_key': settings.STRIPE_PUBLISHABLE_KEY if hasattr(settings, 'STRIPE_PUBLISHABLE_KEY') else 'pk_test_mock'
                }
            }
            
        except Exception as e:
            raise e
    
    def _process_mock_payment(self, payment, attempt):
        """
        Process mock payment for testing.
        """
        try:
            # Generate mock transaction ID
            transaction_id = f"mock_{uuid.uuid4().hex[:12]}"
            
            # Update payment
            payment.gateway_transaction_id = transaction_id
            payment.status = Payment.PaymentStatus.COMPLETED
            payment.payment_date = timezone.now()
            payment.gateway_response = {
                'transaction_id': transaction_id,
                'status': 'success',
                'mock': True
            }
            payment.save()
            
            # Update attempt
            attempt.status = PaymentAttempt.AttemptStatus.SUCCESS
            attempt.completed_at = timezone.now()
            attempt.response_data = payment.gateway_response
            attempt.save()
            
            # Update booking status
            booking = payment.booking
            booking.status = 'confirmed'
            booking.save()
            
            return {
                'success': True,
                'payment_data': {
                    'transaction_id': transaction_id,
                    'status': 'completed',
                    'mock': True
                }
            }
            
        except Exception as e:
            raise e
    
    def _process_offline_payment(self, payment, attempt):
        """
        Process offline payment (cash, bank transfer, etc.).
        """
        try:
            # For offline payments, mark as pending for manual verification
            payment.status = Payment.PaymentStatus.PENDING
            payment.save()
            
            attempt.status = PaymentAttempt.AttemptStatus.SUCCESS
            attempt.completed_at = timezone.now()
            attempt.save()
            
            return {
                'success': True,
                'payment_data': {
                    'status': 'pending_verification',
                    'message': 'Payment is pending manual verification'
                }
            }
            
        except Exception as e:
            raise e
    
    def handle_callback(self, gateway_name, callback_data):
        """
        Handle payment gateway callback.
        """
        try:
            # Log callback
            PaymentGatewayLog.objects.create(
                gateway_name=gateway_name,
                log_type=PaymentGatewayLog.LogType.RESPONSE,
                response_data=callback_data
            )
            
            # Process based on gateway
            if gateway_name.lower() == 'razorpay':
                return self._handle_razorpay_callback(callback_data)
            elif gateway_name.lower() == 'stripe':
                return self._handle_stripe_callback(callback_data)
            else:
                return {
                    'success': False,
                    'error': 'Unsupported gateway'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _handle_razorpay_callback(self, callback_data):
        """
        Handle Razorpay callback (placeholder implementation).
        """
        try:
            # In real implementation, verify signature and process payment
            payment_id = callback_data.get('razorpay_payment_id')
            order_id = callback_data.get('razorpay_order_id')
            
            if payment_id and order_id:
                # Find payment by order ID
                payment = Payment.objects.get(gateway_transaction_id=order_id)
                
                # Update payment status
                payment.status = Payment.PaymentStatus.COMPLETED
                payment.payment_date = timezone.now()
                payment.gateway_response.update({
                    'payment_id': payment_id,
                    'callback_data': callback_data
                })
                payment.save()
                
                # Update booking status
                booking = payment.booking
                booking.status = 'confirmed'
                booking.save()
                
                return {'success': True}
            
            return {
                'success': False,
                'error': 'Invalid callback data'
            }
            
        except Payment.DoesNotExist:
            return {
                'success': False,
                'error': 'Payment not found'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _handle_stripe_callback(self, callback_data):
        """
        Handle Stripe callback (placeholder implementation).
        """
        try:
            # In real implementation, verify webhook signature and process event
            session_id = callback_data.get('session_id')
            
            if session_id:
                # Find payment by session ID
                payment = Payment.objects.get(gateway_transaction_id=session_id)
                
                # Update payment status
                payment.status = Payment.PaymentStatus.COMPLETED
                payment.payment_date = timezone.now()
                payment.gateway_response.update({
                    'callback_data': callback_data
                })
                payment.save()
                
                # Update booking status
                booking = payment.booking
                booking.status = 'confirmed'
                booking.save()
                
                return {'success': True}
            
            return {
                'success': False,
                'error': 'Invalid callback data'
            }
            
        except Payment.DoesNotExist:
            return {
                'success': False,
                'error': 'Payment not found'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def handle_webhook(self, gateway_name, webhook_data):
        """
        Handle payment gateway webhook.
        """
        try:
            transaction_id = webhook_data.get('transaction_id')
            status = webhook_data.get('status')
            
            # Find payment
            payment = Payment.objects.get(gateway_transaction_id=transaction_id)
            
            # Update payment status based on webhook
            if status == 'completed':
                payment.status = Payment.PaymentStatus.COMPLETED
                payment.payment_date = timezone.now()
                
                # Update booking status
                booking = payment.booking
                booking.status = 'confirmed'
                booking.save()
                
            elif status == 'failed':
                payment.status = Payment.PaymentStatus.FAILED
                payment.failure_reason = webhook_data.get('failure_reason', 'Payment failed')
            
            payment.gateway_response.update(webhook_data.get('gateway_data', {}))
            payment.save()
            
            return {'success': True}
            
        except Payment.DoesNotExist:
            return {
                'success': False,
                'error': 'Payment not found'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_refund(self, payment, refund_amount, reason, requested_by):
        """
        Process a payment refund.
        """
        try:
            with transaction.atomic():
                # Validate refund amount
                if refund_amount > payment.remaining_refund_amount:
                    return {
                        'success': False,
                        'error': 'Refund amount exceeds available amount'
                    }
                
                # Update payment
                payment.refund_amount += refund_amount
                payment.refund_date = timezone.now()
                payment.refund_reason = reason
                
                if payment.refund_amount >= payment.amount:
                    payment.status = Payment.PaymentStatus.REFUNDED
                else:
                    payment.status = Payment.PaymentStatus.PARTIALLY_REFUNDED
                
                payment.save()
                
                # In real implementation, process refund through gateway
                refund_id = f"refund_{uuid.uuid4().hex[:8]}"
                
                return {
                    'success': True,
                    'refund_id': refund_id
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class DiscountService:
    """
    Service class for handling discount operations.
    """
    
    def apply_discount(self, discount, booking, user):
        """
        Apply a discount to a booking.
        """
        try:
            with transaction.atomic():
                # Validate discount
                if not discount.is_valid():
                    return {
                        'success': False,
                        'error': 'Discount is not valid'
                    }
                
                # Check if already used by user
                if discount.usage_limit_per_user:
                    user_usage_count = DiscountUsage.objects.filter(
                        discount=discount,
                        user=user
                    ).count()
                    
                    if user_usage_count >= discount.usage_limit_per_user:
                        return {
                            'success': False,
                            'error': 'Discount usage limit exceeded for user'
                        }
                
                # Calculate discount amount
                discount_amount = discount.calculate_discount(booking.subtotal)
                
                if discount_amount <= 0:
                    return {
                        'success': False,
                        'error': 'No discount applicable'
                    }
                
                # Apply discount to booking
                booking.discount_amount = discount_amount
                booking.total_amount = booking.subtotal + booking.tax_amount - discount_amount
                booking.save()
                
                # Record discount usage
                DiscountUsage.objects.create(
                    discount=discount,
                    user=user,
                    booking=booking,
                    discount_amount=discount_amount
                )
                
                # Update discount usage count
                discount.used_count += 1
                discount.save()
                
                return {
                    'success': True,
                    'discount_amount': discount_amount,
                    'new_total': booking.total_amount
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
