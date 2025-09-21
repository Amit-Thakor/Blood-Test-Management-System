"""
Serializers for tests app.
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    TestCategory, BloodTest, TestPackage, TestBooking,
    TestBookingItem, TestResult, LabLocation
)

User = get_user_model()


class TestCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for test categories.
    """
    test_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TestCategory
        fields = [
            'id', 'name', 'description', 'icon', 'color',
            'is_active', 'test_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_test_count(self, obj):
        """Get number of active tests in this category."""
        return obj.tests.filter(is_active=True).count()


class BloodTestSerializer(serializers.ModelSerializer):
    """
    Serializer for blood tests.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_color = serializers.CharField(source='category.color', read_only=True)
    
    class Meta:
        model = BloodTest
        fields = [
            'id', 'name', 'code', 'category', 'category_name', 'category_color',
            'description', 'preparation_instructions', 'price', 'duration_hours',
            'fasting_required', 'sample_type', 'normal_range_min', 'normal_range_max',
            'unit', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BloodTestListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for test lists.
    """
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = BloodTest
        fields = [
            'id', 'name', 'code', 'category_name', 'price',
            'fasting_required', 'sample_type', 'duration_hours'
        ]


class TestPackageSerializer(serializers.ModelSerializer):
    """
    Serializer for test packages.
    """
    tests = BloodTestListSerializer(many=True, read_only=True)
    test_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    savings = serializers.SerializerMethodField()
    
    class Meta:
        model = TestPackage
        fields = [
            'id', 'name', 'code', 'description', 'tests', 'test_ids',
            'original_price', 'discounted_price', 'discount_percentage',
            'savings', 'is_popular', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'discount_percentage', 'created_at', 'updated_at']
    
    def get_savings(self, obj):
        """Calculate savings amount."""
        return obj.original_price - obj.discounted_price
    
    def create(self, validated_data):
        """Create package with tests."""
        test_ids = validated_data.pop('test_ids', [])
        package = TestPackage.objects.create(**validated_data)
        
        if test_ids:
            tests = BloodTest.objects.filter(id__in=test_ids)
            package.tests.set(tests)
            # Calculate original price
            package.original_price = sum(test.price for test in tests)
            package.save()
        
        return package
    
    def update(self, instance, validated_data):
        """Update package with tests."""
        test_ids = validated_data.pop('test_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if test_ids is not None:
            tests = BloodTest.objects.filter(id__in=test_ids)
            instance.tests.set(tests)
            # Recalculate original price
            instance.original_price = sum(test.price for test in tests)
        
        instance.save()
        return instance


class TestBookingItemSerializer(serializers.ModelSerializer):
    """
    Serializer for booking items.
    """
    test_name = serializers.CharField(source='test.name', read_only=True)
    test_code = serializers.CharField(source='test.code', read_only=True)
    
    class Meta:
        model = TestBookingItem
        fields = ['id', 'test', 'test_name', 'test_code', 'price']


class TestBookingSerializer(serializers.ModelSerializer):
    """
    Serializer for test bookings.
    """
    patient_name = serializers.CharField(source='patient.get_full_name', read_only=True)
    patient_email = serializers.CharField(source='patient.email', read_only=True)
    assigned_staff_name = serializers.CharField(source='assigned_staff.get_full_name', read_only=True)
    booking_items = TestBookingItemSerializer(many=True, read_only=True)
    packages = TestPackageSerializer(many=True, read_only=True)
    
    # Write-only fields for creating bookings
    test_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    package_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = TestBooking
        fields = [
            'id', 'booking_id', 'patient', 'patient_name', 'patient_email',
            'booking_type', 'status', 'preferred_date', 'preferred_time_slot',
            'scheduled_date', 'scheduled_time', 'collection_address',
            'subtotal', 'discount_amount', 'tax_amount', 'total_amount',
            'assigned_staff', 'assigned_staff_name', 'patient_notes',
            'staff_notes', 'booking_items', 'packages', 'test_ids',
            'package_ids', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'booking_id', 'patient_name', 'patient_email',
            'assigned_staff_name', 'booking_items', 'packages',
            'created_at', 'updated_at'
        ]
    
    def create(self, validated_data):
        """Create booking with tests and packages."""
        test_ids = validated_data.pop('test_ids', [])
        package_ids = validated_data.pop('package_ids', [])
        
        # Set patient from request user if not provided
        if 'patient' not in validated_data:
            validated_data['patient'] = self.context['request'].user
        
        booking = TestBooking.objects.create(**validated_data)
        
        # Add individual tests
        if test_ids:
            tests = BloodTest.objects.filter(id__in=test_ids, is_active=True)
            for test in tests:
                TestBookingItem.objects.create(
                    booking=booking,
                    test=test,
                    price=test.price
                )
        
        # Add packages
        if package_ids:
            packages = TestPackage.objects.filter(id__in=package_ids, is_active=True)
            booking.packages.set(packages)
        
        # Calculate totals
        booking.subtotal = self._calculate_subtotal(booking)
        booking.tax_amount = booking.subtotal * 0.18  # 18% GST
        booking.total_amount = booking.subtotal + booking.tax_amount - booking.discount_amount
        booking.save()
        
        return booking
    
    def _calculate_subtotal(self, booking):
        """Calculate booking subtotal."""
        items_total = sum(item.price for item in booking.booking_items.all())
        packages_total = sum(package.discounted_price for package in booking.packages.all())
        return items_total + packages_total


class TestBookingListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for booking lists.
    """
    patient_name = serializers.CharField(source='patient.get_full_name', read_only=True)
    test_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TestBooking
        fields = [
            'id', 'booking_id', 'patient_name', 'booking_type', 'status',
            'preferred_date', 'scheduled_date', 'total_amount', 'test_count',
            'created_at'
        ]
    
    def get_test_count(self, obj):
        """Get total number of tests in booking."""
        return obj.booking_items.count()


class TestResultSerializer(serializers.ModelSerializer):
    """
    Serializer for test results.
    """
    test_name = serializers.CharField(source='test.name', read_only=True)
    test_code = serializers.CharField(source='test.code', read_only=True)
    test_unit = serializers.CharField(source='test.unit', read_only=True)
    normal_range = serializers.SerializerMethodField()
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = TestResult
        fields = [
            'id', 'booking', 'test', 'test_name', 'test_code', 'test_unit',
            'value', 'text_result', 'status', 'reference_range', 'normal_range',
            'unit', 'comments', 'processed_by', 'processed_by_name',
            'verified_by', 'verified_by_name', 'verified_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'test_name', 'test_code', 'test_unit', 'normal_range',
            'processed_by_name', 'verified_by_name', 'created_at', 'updated_at'
        ]
    
    def get_normal_range(self, obj):
        """Get normal range for the test."""
        if obj.test.normal_range_min and obj.test.normal_range_max:
            return f"{obj.test.normal_range_min} - {obj.test.normal_range_max}"
        return ""


class LabLocationSerializer(serializers.ModelSerializer):
    """
    Serializer for lab locations.
    """
    
    class Meta:
        model = LabLocation
        fields = [
            'id', 'name', 'address', 'city', 'state', 'postal_code',
            'phone_number', 'email', 'opening_time', 'closing_time',
            'home_collection_available', 'latitude', 'longitude',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BookingStatsSerializer(serializers.Serializer):
    """
    Serializer for booking statistics.
    """
    total_bookings = serializers.IntegerField()
    pending_bookings = serializers.IntegerField()
    completed_bookings = serializers.IntegerField()
    cancelled_bookings = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    monthly_bookings = serializers.ListField()
    popular_tests = serializers.ListField()
