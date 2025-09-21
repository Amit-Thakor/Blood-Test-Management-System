"""
Management command to set up sample data for the Blood Test Management System.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal
from datetime import date, timedelta
import random

from apps.tests.models import (
    TestCategory, BloodTest, TestPackage, LabLocation
)
from apps.payments.models import PaymentMethod, Discount
from apps.notifications.services import NotificationTemplateService

User = get_user_model()


class Command(BaseCommand):
    help = 'Set up sample data for the Blood Test Management System'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--skip-users',
            action='store_true',
            help='Skip creating sample users',
        )
        parser.add_argument(
            '--skip-tests',
            action='store_true',
            help='Skip creating sample tests',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Setting up sample data for Blood Test Management System...')
        )
        
        # Create sample users
        if not options['skip_users']:
            self.create_sample_users()
        
        # Create test categories and tests
        if not options['skip_tests']:
            self.create_test_categories()
            self.create_blood_tests()
            self.create_test_packages()
        
        # Create lab locations
        self.create_lab_locations()
        
        # Create payment methods
        self.create_payment_methods()
        
        # Create sample discounts
        self.create_sample_discounts()
        
        # Create notification templates
        self.create_notification_templates()
        
        self.stdout.write(
            self.style.SUCCESS('Sample data setup completed successfully!')
        )
    
    def create_sample_users(self):
        """Create sample users with different roles."""
        self.stdout.write('Creating sample users...')
        
        # Create admin user
        if not User.objects.filter(email='admin@bloodtest.com').exists():
            admin = User.objects.create_user(
                username='admin',
                email='admin@bloodtest.com',
                password='admin123',
                first_name='System',
                last_name='Administrator',
                role=User.UserRole.ADMIN,
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(f'Created admin user: {admin.email}')
        
        # Create lab staff
        lab_staff_data = [
            {
                'username': 'labtech1',
                'email': 'labtech1@bloodtest.com',
                'first_name': 'John',
                'last_name': 'Smith',
                'phone_number': '+919876543210'
            },
            {
                'username': 'labtech2',
                'email': 'labtech2@bloodtest.com',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'phone_number': '+919876543211'
            }
        ]
        
        for staff_data in lab_staff_data:
            if not User.objects.filter(email=staff_data['email']).exists():
                staff = User.objects.create_user(
                    password='staff123',
                    role=User.UserRole.LAB_STAFF,
                    **staff_data
                )
                self.stdout.write(f'Created lab staff: {staff.email}')
        
        # Create sample patients
        patient_data = [
            {
                'username': 'patient1',
                'email': 'patient1@example.com',
                'first_name': 'Alice',
                'last_name': 'Wilson',
                'phone_number': '+919876543220',
                'date_of_birth': date(1990, 5, 15),
                'gender': 'female'
            },
            {
                'username': 'patient2',
                'email': 'patient2@example.com',
                'first_name': 'Bob',
                'last_name': 'Brown',
                'phone_number': '+919876543221',
                'date_of_birth': date(1985, 8, 22),
                'gender': 'male'
            },
            {
                'username': 'patient3',
                'email': 'patient3@example.com',
                'first_name': 'Carol',
                'last_name': 'Davis',
                'phone_number': '+919876543222',
                'date_of_birth': date(1992, 12, 3),
                'gender': 'female'
            }
        ]
        
        for patient_data in patient_data:
            if not User.objects.filter(email=patient_data['email']).exists():
                patient = User.objects.create_user(
                    password='patient123',
                    role=User.UserRole.PATIENT,
                    **patient_data
                )
                self.stdout.write(f'Created patient: {patient.email}')
    
    def create_test_categories(self):
        """Create test categories."""
        self.stdout.write('Creating test categories...')
        
        categories = [
            {
                'name': 'Complete Blood Count',
                'description': 'Basic blood tests including CBC, hemoglobin, etc.',
                'icon': 'blood-drop',
                'color': '#EF4444'
            },
            {
                'name': 'Lipid Profile',
                'description': 'Cholesterol and lipid-related tests',
                'icon': 'heart',
                'color': '#F59E0B'
            },
            {
                'name': 'Liver Function',
                'description': 'Tests to assess liver health and function',
                'icon': 'liver',
                'color': '#10B981'
            },
            {
                'name': 'Kidney Function',
                'description': 'Tests to evaluate kidney health',
                'icon': 'kidney',
                'color': '#3B82F6'
            },
            {
                'name': 'Diabetes',
                'description': 'Blood sugar and diabetes-related tests',
                'icon': 'glucose',
                'color': '#8B5CF6'
            },
            {
                'name': 'Thyroid Function',
                'description': 'Tests to check thyroid hormone levels',
                'icon': 'thyroid',
                'color': '#EC4899'
            }
        ]
        
        for cat_data in categories:
            category, created = TestCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')
    
    def create_blood_tests(self):
        """Create blood tests."""
        self.stdout.write('Creating blood tests...')
        
        # Get categories
        cbc_cat = TestCategory.objects.get(name='Complete Blood Count')
        lipid_cat = TestCategory.objects.get(name='Lipid Profile')
        liver_cat = TestCategory.objects.get(name='Liver Function')
        kidney_cat = TestCategory.objects.get(name='Kidney Function')
        diabetes_cat = TestCategory.objects.get(name='Diabetes')
        thyroid_cat = TestCategory.objects.get(name='Thyroid Function')
        
        tests = [
            # CBC Tests
            {
                'name': 'Complete Blood Count (CBC)',
                'code': 'CBC001',
                'category': cbc_cat,
                'description': 'Complete blood count with differential',
                'price': Decimal('299.00'),
                'normal_range_min': Decimal('4.5'),
                'normal_range_max': Decimal('11.0'),
                'unit': '10^3/μL'
            },
            {
                'name': 'Hemoglobin',
                'code': 'HGB001',
                'category': cbc_cat,
                'description': 'Hemoglobin level in blood',
                'price': Decimal('149.00'),
                'normal_range_min': Decimal('12.0'),
                'normal_range_max': Decimal('16.0'),
                'unit': 'g/dL'
            },
            
            # Lipid Profile Tests
            {
                'name': 'Total Cholesterol',
                'code': 'CHOL001',
                'category': lipid_cat,
                'description': 'Total cholesterol level',
                'price': Decimal('199.00'),
                'fasting_required': True,
                'normal_range_min': Decimal('150'),
                'normal_range_max': Decimal('200'),
                'unit': 'mg/dL'
            },
            {
                'name': 'HDL Cholesterol',
                'code': 'HDL001',
                'category': lipid_cat,
                'description': 'High-density lipoprotein cholesterol',
                'price': Decimal('179.00'),
                'fasting_required': True,
                'normal_range_min': Decimal('40'),
                'normal_range_max': Decimal('60'),
                'unit': 'mg/dL'
            },
            {
                'name': 'LDL Cholesterol',
                'code': 'LDL001',
                'category': lipid_cat,
                'description': 'Low-density lipoprotein cholesterol',
                'price': Decimal('179.00'),
                'fasting_required': True,
                'normal_range_min': Decimal('0'),
                'normal_range_max': Decimal('100'),
                'unit': 'mg/dL'
            },
            
            # Liver Function Tests
            {
                'name': 'ALT (SGPT)',
                'code': 'ALT001',
                'category': liver_cat,
                'description': 'Alanine aminotransferase',
                'price': Decimal('159.00'),
                'normal_range_min': Decimal('7'),
                'normal_range_max': Decimal('56'),
                'unit': 'U/L'
            },
            {
                'name': 'AST (SGOT)',
                'code': 'AST001',
                'category': liver_cat,
                'description': 'Aspartate aminotransferase',
                'price': Decimal('159.00'),
                'normal_range_min': Decimal('10'),
                'normal_range_max': Decimal('40'),
                'unit': 'U/L'
            },
            
            # Kidney Function Tests
            {
                'name': 'Creatinine',
                'code': 'CREAT001',
                'category': kidney_cat,
                'description': 'Serum creatinine level',
                'price': Decimal('129.00'),
                'normal_range_min': Decimal('0.6'),
                'normal_range_max': Decimal('1.2'),
                'unit': 'mg/dL'
            },
            {
                'name': 'Blood Urea Nitrogen (BUN)',
                'code': 'BUN001',
                'category': kidney_cat,
                'description': 'Blood urea nitrogen test',
                'price': Decimal('119.00'),
                'normal_range_min': Decimal('7'),
                'normal_range_max': Decimal('20'),
                'unit': 'mg/dL'
            },
            
            # Diabetes Tests
            {
                'name': 'Fasting Blood Sugar',
                'code': 'FBS001',
                'category': diabetes_cat,
                'description': 'Fasting blood glucose level',
                'price': Decimal('99.00'),
                'fasting_required': True,
                'normal_range_min': Decimal('70'),
                'normal_range_max': Decimal('100'),
                'unit': 'mg/dL'
            },
            {
                'name': 'HbA1c',
                'code': 'HBA1C001',
                'category': diabetes_cat,
                'description': 'Glycated hemoglobin',
                'price': Decimal('399.00'),
                'normal_range_min': Decimal('4.0'),
                'normal_range_max': Decimal('5.6'),
                'unit': '%'
            },
            
            # Thyroid Tests
            {
                'name': 'TSH',
                'code': 'TSH001',
                'category': thyroid_cat,
                'description': 'Thyroid stimulating hormone',
                'price': Decimal('249.00'),
                'normal_range_min': Decimal('0.4'),
                'normal_range_max': Decimal('4.0'),
                'unit': 'mIU/L'
            },
            {
                'name': 'T3',
                'code': 'T3001',
                'category': thyroid_cat,
                'description': 'Triiodothyronine',
                'price': Decimal('199.00'),
                'normal_range_min': Decimal('80'),
                'normal_range_max': Decimal('200'),
                'unit': 'ng/dL'
            },
            {
                'name': 'T4',
                'code': 'T4001',
                'category': thyroid_cat,
                'description': 'Thyroxine',
                'price': Decimal('199.00'),
                'normal_range_min': Decimal('5.1'),
                'normal_range_max': Decimal('14.1'),
                'unit': 'μg/dL'
            }
        ]
        
        for test_data in tests:
            test, created = BloodTest.objects.get_or_create(
                code=test_data['code'],
                defaults=test_data
            )
            if created:
                self.stdout.write(f'Created test: {test.name}')
    
    def create_test_packages(self):
        """Create test packages."""
        self.stdout.write('Creating test packages...')
        
        packages = [
            {
                'name': 'Basic Health Checkup',
                'code': 'PKG001',
                'description': 'Essential tests for general health screening',
                'test_codes': ['CBC001', 'FBS001', 'CREAT001'],
                'discounted_price': Decimal('499.00'),
                'is_popular': True
            },
            {
                'name': 'Comprehensive Health Package',
                'code': 'PKG002',
                'description': 'Complete health checkup with all major tests',
                'test_codes': ['CBC001', 'HGB001', 'CHOL001', 'HDL001', 'LDL001', 'ALT001', 'AST001', 'CREAT001', 'BUN001', 'FBS001', 'HBA1C001'],
                'discounted_price': Decimal('1499.00'),
                'is_popular': True
            },
            {
                'name': 'Diabetes Package',
                'code': 'PKG003',
                'description': 'Tests specifically for diabetes monitoring',
                'test_codes': ['FBS001', 'HBA1C001', 'CREAT001'],
                'discounted_price': Decimal('599.00')
            },
            {
                'name': 'Thyroid Package',
                'code': 'PKG004',
                'description': 'Complete thyroid function tests',
                'test_codes': ['TSH001', 'T3001', 'T4001'],
                'discounted_price': Decimal('599.00')
            }
        ]
        
        for pkg_data in packages:
            test_codes = pkg_data.pop('test_codes')
            
            package, created = TestPackage.objects.get_or_create(
                code=pkg_data['code'],
                defaults=pkg_data
            )
            
            if created:
                # Add tests to package
                tests = BloodTest.objects.filter(code__in=test_codes)
                package.tests.set(tests)
                
                # Calculate original price
                package.original_price = sum(test.price for test in tests)
                package.save()
                
                self.stdout.write(f'Created package: {package.name}')
    
    def create_lab_locations(self):
        """Create lab locations."""
        self.stdout.write('Creating lab locations...')
        
        locations = [
            {
                'name': 'Central Lab - Mumbai',
                'address': '123 Main Street, Andheri West',
                'city': 'Mumbai',
                'state': 'Maharashtra',
                'postal_code': '400058',
                'phone_number': '+912234567890',
                'email': 'mumbai@bloodtest.com',
                'latitude': Decimal('19.1136'),
                'longitude': Decimal('72.8697')
            },
            {
                'name': 'North Lab - Delhi',
                'address': '456 Ring Road, Connaught Place',
                'city': 'New Delhi',
                'state': 'Delhi',
                'postal_code': '110001',
                'phone_number': '+911134567890',
                'email': 'delhi@bloodtest.com',
                'latitude': Decimal('28.6139'),
                'longitude': Decimal('77.2090')
            },
            {
                'name': 'South Lab - Bangalore',
                'address': '789 MG Road, Koramangala',
                'city': 'Bangalore',
                'state': 'Karnataka',
                'postal_code': '560034',
                'phone_number': '+918034567890',
                'email': 'bangalore@bloodtest.com',
                'latitude': Decimal('12.9716'),
                'longitude': Decimal('77.5946')
            }
        ]
        
        for loc_data in locations:
            location, created = LabLocation.objects.get_or_create(
                name=loc_data['name'],
                defaults=loc_data
            )
            if created:
                self.stdout.write(f'Created location: {location.name}')
    
    def create_payment_methods(self):
        """Create payment methods."""
        self.stdout.write('Creating payment methods...')
        
        methods = [
            {
                'name': 'Credit Card',
                'method_type': 'credit_card',
                'description': 'Pay using credit card',
                'processing_fee_percentage': Decimal('2.5'),
                'gateway_name': 'razorpay',
                'icon': 'credit-card',
                'display_order': 1
            },
            {
                'name': 'Debit Card',
                'method_type': 'debit_card',
                'description': 'Pay using debit card',
                'processing_fee_percentage': Decimal('1.5'),
                'gateway_name': 'razorpay',
                'icon': 'debit-card',
                'display_order': 2
            },
            {
                'name': 'UPI',
                'method_type': 'upi',
                'description': 'Pay using UPI (Google Pay, PhonePe, etc.)',
                'processing_fee_percentage': Decimal('0.5'),
                'gateway_name': 'razorpay',
                'icon': 'upi',
                'display_order': 3
            },
            {
                'name': 'Net Banking',
                'method_type': 'net_banking',
                'description': 'Pay using internet banking',
                'processing_fee_percentage': Decimal('1.0'),
                'gateway_name': 'razorpay',
                'icon': 'bank',
                'display_order': 4
            },
            {
                'name': 'Cash',
                'method_type': 'cash',
                'description': 'Pay in cash at lab',
                'is_online': False,
                'icon': 'cash',
                'display_order': 5
            }
        ]
        
        for method_data in methods:
            method, created = PaymentMethod.objects.get_or_create(
                name=method_data['name'],
                defaults=method_data
            )
            if created:
                self.stdout.write(f'Created payment method: {method.name}')
    
    def create_sample_discounts(self):
        """Create sample discount codes."""
        self.stdout.write('Creating sample discounts...')
        
        discounts = [
            {
                'code': 'WELCOME10',
                'name': 'Welcome Discount',
                'description': '10% off for new users',
                'discount_type': 'percentage',
                'percentage_value': Decimal('10.00'),
                'maximum_discount': Decimal('500.00'),
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=365),
                'usage_limit': 1000,
                'usage_limit_per_user': 1
            },
            {
                'code': 'HEALTH50',
                'name': 'Health Package Discount',
                'description': '₹50 off on orders above ₹500',
                'discount_type': 'fixed_amount',
                'fixed_amount': Decimal('50.00'),
                'minimum_order_value': Decimal('500.00'),
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=90),
                'usage_limit': 500
            },
            {
                'code': 'FAMILY20',
                'name': 'Family Package',
                'description': '20% off for family packages',
                'discount_type': 'percentage',
                'percentage_value': Decimal('20.00'),
                'maximum_discount': Decimal('1000.00'),
                'applicable_on': 'packages',
                'valid_from': timezone.now(),
                'valid_until': timezone.now() + timedelta(days=180)
            }
        ]
        
        for discount_data in discounts:
            discount, created = Discount.objects.get_or_create(
                code=discount_data['code'],
                defaults=discount_data
            )
            if created:
                self.stdout.write(f'Created discount: {discount.code}')
    
    def create_notification_templates(self):
        """Create notification templates."""
        self.stdout.write('Creating notification templates...')
        
        template_service = NotificationTemplateService()
        template_service.create_default_templates()
        
        self.stdout.write('Created default notification templates')
