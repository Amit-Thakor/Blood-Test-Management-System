"""
Authentication models for the Blood Test Management System.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model with additional fields for the blood test system.
    """
    
    class UserRole(models.TextChoices):
        PATIENT = 'patient', _('Patient')
        ADMIN = 'admin', _('Admin')
        LAB_STAFF = 'lab_staff', _('Lab Staff')
        DOCTOR = 'doctor', _('Doctor')
    
    class Gender(models.TextChoices):
        MALE = 'male', _('Male')
        FEMALE = 'female', _('Female')
        OTHER = 'other', _('Other')
    
    # Basic Information
    email = models.EmailField(_('email address'), unique=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PATIENT,
        help_text=_('User role in the system')
    )
    
    # Personal Information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        help_text=_('Contact phone number')
    )
    
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        help_text=_('Date of birth')
    )
    
    gender = models.CharField(
        max_length=10,
        choices=Gender.choices,
        blank=True,
        help_text=_('Gender')
    )
    
    # Address Information
    address_line_1 = models.CharField(
        max_length=255,
        blank=True,
        help_text=_('Address line 1')
    )
    
    address_line_2 = models.CharField(
        max_length=255,
        blank=True,
        help_text=_('Address line 2')
    )
    
    city = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('City')
    )
    
    state = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('State/Province')
    )
    
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        help_text=_('Postal/ZIP code')
    )
    
    country = models.CharField(
        max_length=100,
        blank=True,
        default='India',
        help_text=_('Country')
    )
    
    # Profile Information
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        null=True,
        blank=True,
        help_text=_('Profile picture')
    )
    
    # Emergency Contact
    emergency_contact_name = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Emergency contact name')
    )
    
    emergency_contact_phone = models.CharField(
        validators=[phone_regex],
        max_length=17,
        blank=True,
        help_text=_('Emergency contact phone')
    )
    
    emergency_contact_relationship = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Relationship to emergency contact')
    )
    
    # System Fields
    is_verified = models.BooleanField(
        default=False,
        help_text=_('Whether the user has verified their email')
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text=_('Whether the user account is active')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Use email as the username field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    def get_full_name(self):
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_short_name(self):
        """Return the user's short name."""
        return self.first_name
    
    @property
    def is_patient(self):
        """Check if user is a patient."""
        return self.role == self.UserRole.PATIENT
    
    @property
    def is_admin(self):
        """Check if user is an admin."""
        return self.role == self.UserRole.ADMIN
    
    @property
    def is_lab_staff(self):
        """Check if user is lab staff."""
        return self.role == self.UserRole.LAB_STAFF
    
    @property
    def is_doctor(self):
        """Check if user is a doctor."""
        return self.role == self.UserRole.DOCTOR
    
    @property
    def age(self):
        """Calculate and return user's age."""
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class UserProfile(models.Model):
    """
    Extended profile information for users.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    
    # Medical Information (for patients)
    blood_group = models.CharField(
        max_length=5,
        blank=True,
        choices=[
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
            ('O+', 'O+'), ('O-', 'O-'),
        ],
        help_text=_('Blood group')
    )
    
    allergies = models.TextField(
        blank=True,
        help_text=_('Known allergies')
    )
    
    medical_conditions = models.TextField(
        blank=True,
        help_text=_('Existing medical conditions')
    )
    
    medications = models.TextField(
        blank=True,
        help_text=_('Current medications')
    )
    
    # Professional Information (for staff)
    employee_id = models.CharField(
        max_length=20,
        blank=True,
        unique=True,
        null=True,
        help_text=_('Employee ID for staff members')
    )
    
    department = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Department for staff members')
    )
    
    specialization = models.CharField(
        max_length=100,
        blank=True,
        help_text=_('Medical specialization for doctors')
    )
    
    license_number = models.CharField(
        max_length=50,
        blank=True,
        help_text=_('Professional license number')
    )
    
    # Preferences
    preferred_language = models.CharField(
        max_length=10,
        default='en',
        choices=[
            ('en', 'English'),
            ('hi', 'Hindi'),
            ('es', 'Spanish'),
            ('fr', 'French'),
        ],
        help_text=_('Preferred language for communications')
    )
    
    notification_preferences = models.JSONField(
        default=dict,
        help_text=_('User notification preferences')
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profile'
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')
    
    def __str__(self):
        return f"Profile for {self.user.get_full_name()}"


class PasswordResetToken(models.Model):
    """
    Model to handle password reset tokens.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='password_reset_tokens'
    )
    
    token = models.CharField(
        max_length=100,
        unique=True,
        help_text=_('Password reset token')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(help_text=_('Token expiration time'))
    used = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'password_reset_token'
        verbose_name = _('Password Reset Token')
        verbose_name_plural = _('Password Reset Tokens')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Password reset token for {self.user.email}"
    
    @property
    def is_expired(self):
        """Check if the token is expired."""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    @property
    def is_valid(self):
        """Check if the token is valid (not used and not expired)."""
        return not self.used and not self.is_expired
