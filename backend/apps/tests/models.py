"""
Models for blood test management.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from decimal import Decimal

User = get_user_model()


class TestCategory(models.Model):
    """
    Categories for different types of blood tests.
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text=_('Category name')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Category description')
    )
    
    icon = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Icon class name for UI')
    )
    
    color = models.CharField(
        max_length=7,
        default='#3B82F6',
        help_text=_('Hex color code for category')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this category is active')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'test_category'
        verbose_name = _('Test Category')
        verbose_name_plural = _('Test Categories')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class BloodTest(models.Model):
    """
    Available blood tests in the system.
    """
    name = models.CharField(
        max_length=200,
        help_text=_('Test name')
    )
    
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Unique test code')
    )
    
    category = models.ForeignKey(
        TestCategory,
        on_delete=models.CASCADE,
        related_name='tests',
        help_text=_('Test category')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Test description')
    )
    
    preparation_instructions = models.TextField(
        blank=True,
        help_text=_('Instructions for test preparation')
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text=_('Test price')
    )
    
    duration_hours = models.PositiveIntegerField(
        default=24,
        help_text=_('Expected duration for results in hours')
    )
    
    fasting_required = models.BooleanField(
        default=False,
        help_text=_('Whether fasting is required')
    )
    
    sample_type = models.CharField(
        max_length=50,
        choices=[
            ('blood', _('Blood')),
            ('urine', _('Urine')),
            ('stool', _('Stool')),
            ('saliva', _('Saliva')),
            ('other', _('Other')),
        ],
        default='blood',
        help_text=_('Type of sample required')
    )
    
    normal_range_min = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        null=True,
        blank=True,
        help_text=_('Normal range minimum value')
    )
    
    normal_range_max = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        null=True,
        blank=True,
        help_text=_('Normal range maximum value')
    )
    
    unit = models.CharField(
        max_length=20,
        blank=True,
        help_text=_('Unit of measurement')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this test is available for booking')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'blood_test'
        verbose_name = _('Blood Test')
        verbose_name_plural = _('Blood Tests')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class TestPackage(models.Model):
    """
    Packages containing multiple tests at discounted prices.
    """
    name = models.CharField(
        max_length=200,
        help_text=_('Package name')
    )
    
    code = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Unique package code')
    )
    
    description = models.TextField(
        blank=True,
        help_text=_('Package description')
    )
    
    tests = models.ManyToManyField(
        BloodTest,
        related_name='packages',
        help_text=_('Tests included in this package')
    )
    
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text=_('Sum of individual test prices')
    )
    
    discounted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text=_('Discounted package price')
    )
    
    discount_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Discount percentage')
    )
    
    is_popular = models.BooleanField(
        default=False,
        help_text=_('Mark as popular package')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this package is available for booking')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'test_package'
        verbose_name = _('Test Package')
        verbose_name_plural = _('Test Packages')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def save(self, *args, **kwargs):
        """Calculate discount percentage on save."""
        if self.original_price and self.discounted_price:
            discount = ((self.original_price - self.discounted_price) / self.original_price) * 100
            self.discount_percentage = round(discount, 2)
        super().save(*args, **kwargs)


class TestBooking(models.Model):
    """
    Test bookings made by patients.
    """
    
    class BookingStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        CONFIRMED = 'confirmed', _('Confirmed')
        SAMPLE_COLLECTED = 'sample_collected', _('Sample Collected')
        IN_PROGRESS = 'in_progress', _('In Progress')
        COMPLETED = 'completed', _('Completed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class BookingType(models.TextChoices):
        HOME_COLLECTION = 'home_collection', _('Home Collection')
        LAB_VISIT = 'lab_visit', _('Lab Visit')
    
    booking_id = models.CharField(
        max_length=20,
        unique=True,
        help_text=_('Unique booking identifier')
    )
    
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='test_bookings',
        limit_choices_to={'role': 'patient'},
        help_text=_('Patient who booked the test')
    )
    
    tests = models.ManyToManyField(
        BloodTest,
        through='TestBookingItem',
        help_text=_('Tests included in this booking')
    )
    
    packages = models.ManyToManyField(
        TestPackage,
        blank=True,
        help_text=_('Packages included in this booking')
    )
    
    booking_type = models.CharField(
        max_length=20,
        choices=BookingType.choices,
        default=BookingType.LAB_VISIT,
        help_text=_('Type of booking')
    )
    
    status = models.CharField(
        max_length=20,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING,
        help_text=_('Current booking status')
    )
    
    # Scheduling
    preferred_date = models.DateField(
        help_text=_('Preferred date for test')
    )
    
    preferred_time_slot = models.CharField(
        max_length=20,
        choices=[
            ('morning', _('Morning (8:00 AM - 12:00 PM)')),
            ('afternoon', _('Afternoon (12:00 PM - 4:00 PM)')),
            ('evening', _('Evening (4:00 PM - 8:00 PM)')),
        ],
        help_text=_('Preferred time slot')
    )
    
    scheduled_date = models.DateField(
        null=True,
        blank=True,
        help_text=_('Confirmed scheduled date')
    )
    
    scheduled_time = models.TimeField(
        null=True,
        blank=True,
        help_text=_('Confirmed scheduled time')
    )
    
    # Address for home collection
    collection_address = models.TextField(
        blank=True,
        help_text=_('Address for home collection')
    )
    
    # Pricing
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Subtotal amount')
    )
    
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Discount amount')
    )
    
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Tax amount')
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Total amount')
    )
    
    # Staff assignment
    assigned_staff = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_bookings',
        limit_choices_to={'role': 'lab_staff'},
        help_text=_('Lab staff assigned to this booking')
    )
    
    # Notes
    patient_notes = models.TextField(
        blank=True,
        help_text=_('Notes from patient')
    )
    
    staff_notes = models.TextField(
        blank=True,
        help_text=_('Internal staff notes')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'test_booking'
        verbose_name = _('Test Booking')
        verbose_name_plural = _('Test Bookings')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Booking {self.booking_id} - {self.patient.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Generate booking ID if not provided."""
        if not self.booking_id:
            import uuid
            self.booking_id = f"BT{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)


class TestBookingItem(models.Model):
    """
    Individual test items in a booking.
    """
    booking = models.ForeignKey(
        TestBooking,
        on_delete=models.CASCADE,
        related_name='booking_items'
    )
    
    test = models.ForeignKey(
        BloodTest,
        on_delete=models.CASCADE
    )
    
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text=_('Price at the time of booking')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'test_booking_item'
        verbose_name = _('Test Booking Item')
        verbose_name_plural = _('Test Booking Items')
        unique_together = ['booking', 'test']
    
    def __str__(self):
        return f"{self.booking.booking_id} - {self.test.name}"


class TestResult(models.Model):
    """
    Test results for completed tests.
    """
    
    class ResultStatus(models.TextChoices):
        NORMAL = 'normal', _('Normal')
        ABNORMAL = 'abnormal', _('Abnormal')
        CRITICAL = 'critical', _('Critical')
        PENDING = 'pending', _('Pending')
    
    booking = models.ForeignKey(
        TestBooking,
        on_delete=models.CASCADE,
        related_name='results'
    )
    
    test = models.ForeignKey(
        BloodTest,
        on_delete=models.CASCADE
    )
    
    value = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        null=True,
        blank=True,
        help_text=_('Test result value')
    )
    
    text_result = models.TextField(
        blank=True,
        help_text=_('Text-based result for qualitative tests')
    )
    
    status = models.CharField(
        max_length=20,
        choices=ResultStatus.choices,
        default=ResultStatus.PENDING,
        help_text=_('Result status')
    )
    
    reference_range = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Reference range for this result')
    )
    
    unit = models.CharField(
        max_length=20,
        blank=True,
        help_text=_('Unit of measurement')
    )
    
    comments = models.TextField(
        blank=True,
        help_text=_('Additional comments from lab staff')
    )
    
    # Staff who processed the result
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_results',
        limit_choices_to={'role__in': ['lab_staff', 'doctor']},
        help_text=_('Staff member who processed this result')
    )
    
    # Verification
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_results',
        limit_choices_to={'role': 'doctor'},
        help_text=_('Doctor who verified this result')
    )
    
    verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text=_('When the result was verified')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'test_result'
        verbose_name = _('Test Result')
        verbose_name_plural = _('Test Results')
        unique_together = ['booking', 'test']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.booking.booking_id} - {self.test.name} Result"
    
    @property
    def is_abnormal(self):
        """Check if result is outside normal range."""
        if self.value and self.test.normal_range_min and self.test.normal_range_max:
            return not (self.test.normal_range_min <= self.value <= self.test.normal_range_max)
        return False


class LabLocation(models.Model):
    """
    Laboratory locations for test collection.
    """
    name = models.CharField(
        max_length=200,
        help_text=_('Lab location name')
    )
    
    address = models.TextField(
        help_text=_('Complete address')
    )
    
    city = models.CharField(
        max_length=100,
        help_text=_('City')
    )
    
    state = models.CharField(
        max_length=100,
        help_text=_('State')
    )
    
    postal_code = models.CharField(
        max_length=20,
        help_text=_('Postal code')
    )
    
    phone_number = models.CharField(
        max_length=17,
        help_text=_('Contact phone number')
    )
    
    email = models.EmailField(
        blank=True,
        help_text=_('Contact email')
    )
    
    # Operating hours
    opening_time = models.TimeField(
        default='08:00',
        help_text=_('Opening time')
    )
    
    closing_time = models.TimeField(
        default='20:00',
        help_text=_('Closing time')
    )
    
    # Services
    home_collection_available = models.BooleanField(
        default=True,
        help_text=_('Whether home collection is available from this location')
    )
    
    # Location coordinates
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text=_('Latitude coordinate')
    )
    
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        help_text=_('Longitude coordinate')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether this location is active')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'lab_location'
        verbose_name = _('Lab Location')
        verbose_name_plural = _('Lab Locations')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.city}"
