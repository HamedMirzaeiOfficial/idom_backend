from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from django.utils.text import slugify
import random
import string

User = get_user_model()

phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="Phone number must be in correct format."
)


class Company(models.Model):
    """Company Model - Connected to User as Owner"""
    name = models.CharField(max_length=200, verbose_name='Company Name', unique=True)
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug', blank=True)
    database_name = models.CharField(max_length=100, unique=True, null=True, blank=True, verbose_name='Database Name')
    description = models.TextField(null=True, blank=True, verbose_name='Description')
    logo = models.ImageField(upload_to='companies/logos/', null=True, blank=True, verbose_name='Logo')
    
    # Contact Information
    email = models.EmailField(null=True, blank=True, verbose_name='Email')
    phone = models.CharField(max_length=20, validators=[phone_validator], null=True, blank=True, verbose_name='Phone')
    website = models.URLField(null=True, blank=True, verbose_name='Website')
    address = models.TextField(null=True, blank=True, verbose_name='Address')
    
    # Owner - Connected to User
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_companies', 
                             verbose_name='Owner', null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['is_active']),
            models.Index(fields=['owner']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.database_name:
            self.database_name = f"company_{self.slug}"
        super().save(*args, **kwargs)


class CompanyOwner(models.Model):
    """Company Owner - Each company has one Owner"""
    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='company_owner', verbose_name='Company')
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owned_company', verbose_name='User')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')

    class Meta:
        verbose_name = "Company Owner"
        verbose_name_plural = "Company Owners"

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.company.name}"


class Employee(models.Model):
    """Employee Model - Connected to User and Company"""
    
    class Gender(models.TextChoices):
        MALE = 'male', 'Male'
        FEMALE = 'female', 'Female'
        OTHER = 'other', 'Other'

    class MaritalStatus(models.TextChoices):
        SINGLE = 'single', 'Single'
        MARRIED = 'married', 'Married'
        DIVORCED = 'divorced', 'Divorced'
        WIDOWED = 'widowed', 'Widowed'

    class Religion(models.TextChoices):
        ISLAM = 'islam', 'Islam'
        CHRISTIANITY = 'christianity', 'Christianity'
        JUDAISM = 'judaism', 'Judaism'
        HINDUISM = 'hinduism', 'Hinduism'
        BUDDHISM = 'buddhism', 'Buddhism'
        OTHER = 'other', 'Other'

    class BloodGroup(models.TextChoices):
        A_POSITIVE = 'a+', 'A+'
        A_NEGATIVE = 'a-', 'A-'
        B_POSITIVE = 'b+', 'B+'
        B_NEGATIVE = 'b-', 'B-'
        AB_POSITIVE = 'ab+', 'AB+'
        AB_NEGATIVE = 'ab-', 'AB-'
        O_POSITIVE = 'o+', 'O+'
        O_NEGATIVE = 'o-', 'O-'

    class ContractType(models.TextChoices):
        PERMANENT = 'permanent', 'Permanent'
        LIMITED_1_YEAR = '1_year', '1 Year Limited'
        LIMITED_2_YEARS = '2_years', '2 Years Limited'
        LIMITED_3_YEARS = '3_years', '3 Years Limited'
        TEMPORARY = 'temporary', 'Temporary'
        CONTRACT = 'contract', 'Contract'
        PROBATION = 'probation', 'Probation'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        SUSPENDED = 'suspended', 'Suspended'
        TERMINATED = 'terminated', 'Terminated'
        ON_LEAVE = 'on_leave', 'On Leave'
        PROBATION = 'probation', 'Probation Period'

    # Relations
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employees', verbose_name='Company')
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, 
                               related_name='employee_profile', verbose_name='User Account')
    team = models.ForeignKey('Team', on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='employees', verbose_name='Team')
    site = models.ForeignKey('Site', on_delete=models.SET_NULL, null=True, blank=True,
                           related_name='employees', verbose_name='Site')
    
    # Employee Information
    employee_code = models.CharField(max_length=50, unique=True, verbose_name='Employee Code', 
                                    help_text='Unique employee code - auto-generated')
    employee_doc_no = models.CharField(max_length=50, null=True, blank=True, verbose_name='Employee Document Number')
    
    # Personal Information
    first_name = models.CharField(max_length=100, verbose_name='First Name')
    last_name = models.CharField(max_length=100, verbose_name='Last Name')
    email = models.EmailField(null=True, blank=True, verbose_name='Email')
    phone_number = models.CharField(max_length=20, validators=[phone_validator], null=True, blank=True, 
                                   verbose_name='Phone Number')
    national_id = models.CharField(max_length=20, null=True, blank=True, verbose_name='National ID')
    
    # Personal Details
    gender = models.CharField(max_length=10, choices=Gender.choices, null=True, blank=True, verbose_name='Gender')
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='Date of Birth')
    nationality = models.CharField(max_length=100, null=True, blank=True, verbose_name='Nationality')
    marital_status = models.CharField(max_length=20, choices=MaritalStatus.choices, null=True, blank=True, 
                                     verbose_name='Marital Status')
    religion = models.CharField(max_length=20, choices=Religion.choices, null=True, blank=True, verbose_name='Religion')
    blood_group = models.CharField(max_length=5, choices=BloodGroup.choices, null=True, blank=True, 
                                  verbose_name='Blood Group')
    visa_designation = models.CharField(max_length=100, null=True, blank=True, verbose_name='Visa Designation')
    
    # Photo
    photo = models.ImageField(upload_to='employees/photos/', null=True, blank=True, verbose_name='Photo')
    
    # Job Information
    department = models.CharField(max_length=100, null=True, blank=True, verbose_name='Department')
    working_company = models.CharField(max_length=100, null=True, blank=True, verbose_name='Working Company')
    company_wps = models.CharField(max_length=100, null=True, blank=True, verbose_name='Company (WPS)')
    designation = models.CharField(max_length=100, null=True, blank=True, verbose_name='Designation')
    job_category = models.CharField(max_length=100, null=True, blank=True, verbose_name='Job Category')
    grade = models.CharField(max_length=100, null=True, blank=True, verbose_name='Grade')
    division = models.CharField(max_length=100, null=True, blank=True, verbose_name='Division')
    reporting_to = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, 
                                    related_name='subordinates', verbose_name='Reports To')
    reporting_manager = models.CharField(max_length=200, null=True, blank=True, verbose_name='Reporting Manager')
    
    # Contract Information
    contract_type = models.CharField(max_length=20, choices=ContractType.choices, null=True, blank=True, 
                                    verbose_name='Contract Type')
    employee_shift = models.CharField(max_length=200, null=True, blank=True, verbose_name='Employee Shift')
    working_location = models.CharField(max_length=100, null=True, blank=True, verbose_name='Working Location')
    project = models.CharField(max_length=100, null=True, blank=True, verbose_name='Project')
    pay_group = models.CharField(max_length=100, null=True, blank=True, verbose_name='Pay Group')
    
    # Employment Dates
    date_of_joining = models.DateField(null=True, blank=True, verbose_name='Date of Joining')
    training_months = models.IntegerField(default=0, verbose_name='Training Months')
    probation_start_on = models.DateField(null=True, blank=True, verbose_name='Probation Start Date')
    probation_months = models.IntegerField(default=0, verbose_name='Probation Months')
    confirmation_date = models.DateField(null=True, blank=True, verbose_name='Confirmation Date')
    notice_period_months = models.IntegerField(default=0, verbose_name='Notice Period (Months)')
    
    # Status
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, verbose_name='Status')
    
    # Additional Information
    address = models.TextField(null=True, blank=True, verbose_name='Address')
    notes = models.TextField(null=True, blank=True, verbose_name='Notes')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Employee"
        verbose_name_plural = "Employees"
        ordering = ['last_name', 'first_name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['employee_code']),
            models.Index(fields=['date_of_joining']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.employee_code})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def save(self, *args, **kwargs):
        if not self.employee_code:
            base_code = slugify(f"{self.first_name}-{self.last_name}")[:20].upper()
            random_suffix = ''.join(random.choices(string.digits, k=6))
            self.employee_code = f"{base_code}-{random_suffix}"
            # Ensure uniqueness
            while Employee.objects.filter(employee_code=self.employee_code).exists():
                random_suffix = ''.join(random.choices(string.digits, k=6))
                self.employee_code = f"{base_code}-{random_suffix}"
        super().save(*args, **kwargs)


class CompanyUser(models.Model):
    """Company Users with different roles and permissions"""
    
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        MANAGER = 'manager', 'Manager'
        SUPERVISOR = 'supervisor', 'Supervisor'
        VIEWER = 'viewer', 'Viewer'
        OPERATOR = 'operator', 'Operator'
        HR = 'hr', 'HR'
        ACCOUNTANT = 'accountant', 'Accountant'

    class Permission(models.TextChoices):
        # Main permissions
        VIEW_DASHBOARD = 'view_dashboard', 'View Dashboard'
        VIEW_EMPLOYEES = 'view_employees', 'View Employees'
        MANAGE_EMPLOYEES = 'manage_employees', 'Manage Employees'
        VIEW_CAMERAS = 'view_cameras', 'View Cameras'
        MANAGE_CAMERAS = 'manage_cameras', 'Manage Cameras'
        VIEW_EVENTS = 'view_events', 'View Events'
        MANAGE_EVENTS = 'manage_events', 'Manage Events'
        VIEW_REPORTS = 'view_reports', 'View Reports'
        MANAGE_REPORTS = 'manage_reports', 'Manage Reports'
        VIEW_EXCEPTIONS = 'view_exceptions', 'View Exceptions'
        MANAGE_EXCEPTIONS = 'manage_exceptions', 'Manage Exceptions'
        CONFIGURE_SYSTEM = 'configure_system', 'Configure System'
        MANAGE_USERS = 'manage_users', 'Manage Users'
        VIEW_LIVE_MAP = 'view_live_map', 'View Live Map'
        TALK_TO_CAMERAS = 'talk_to_cameras', 'Talk to Cameras'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='users', verbose_name='Company')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='company_users', verbose_name='User')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER, verbose_name='Role')
    permissions = models.JSONField(default=list, verbose_name='Permissions')  # List of Permission choices
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Company User"
        verbose_name_plural = "Company Users"
        unique_together = ['company', 'user']
        ordering = ['company', 'role']
        indexes = [
            models.Index(fields=['company', 'user']),
            models.Index(fields=['role']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.company.name} ({self.get_role_display()})"

    def has_permission(self, permission):
        """Check if user has permission"""
        return permission in self.permissions or self.role == self.Role.ADMIN


class Team(models.Model):
    """Team Model - For grouping employees"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='teams', verbose_name='Company')
    name = models.CharField(max_length=100, verbose_name='Team Name')
    code = models.CharField(max_length=50, verbose_name='Team Code')  # Like HR, Sales, Engineering
    description = models.TextField(null=True, blank=True, verbose_name='Description')
    manager = models.ForeignKey('Employee', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='managed_teams', verbose_name='Team Manager')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Team"
        verbose_name_plural = "Teams"
        unique_together = ['company', 'code']
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.company.name})"


class Site(models.Model):
    """Site Model - For different company locations"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='sites', verbose_name='Company')
    name = models.CharField(max_length=200, verbose_name='Site Name')
    code = models.CharField(max_length=50, verbose_name='Site Code')
    address = models.TextField(verbose_name='Address')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name='Latitude')
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name='Longitude')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Site"
        verbose_name_plural = "Sites"
        unique_together = ['company', 'code']
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.company.name})"

