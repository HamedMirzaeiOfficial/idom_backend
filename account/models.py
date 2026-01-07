from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import Q
from datetime import datetime
from .managers import UserManager
from .utils import generate_new_verification_code


class General(models.Model):
    """Base model with common fields"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Created At")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Updated At")
    is_deleted = models.BooleanField(default=False, verbose_name="Is Deleted")

    class Meta:
        abstract = True


class User(AbstractUser):
    GENDER_CHOICES = [
        (1, 'Male'),
        (2, 'Female'),
    ]

    USER_TYPE_CHOICES = [
        ('admin', 'Admin'),
    ]
    
    first_name = models.CharField(verbose_name="First Name", max_length=200, null=True, blank=False)
    last_name = models.CharField(verbose_name="Last Name", max_length=200, null=True, blank=False)
    date_joined = models.DateTimeField(verbose_name="Date Joined", null=True, blank=True, default=datetime.now)
    last_update = models.DateTimeField(verbose_name="Last Update", auto_now=True, null=True)
    last_login = models.DateTimeField(verbose_name="Last Login", null=True, blank=True)
    gender = models.PositiveSmallIntegerField(verbose_name="Gender", choices=GENDER_CHOICES, default=1)
    phone = models.CharField(verbose_name="Phone Number", blank=True, null=True, max_length=30, unique=True)
    email = models.EmailField(verbose_name="Email", null=True, blank=True)
    valid_phone = models.BooleanField(default=False, verbose_name="Valid Phone")    
    valid_email = models.BooleanField(default=False, verbose_name="Valid Email")
    date_of_birth = models.DateField(verbose_name="Date of Birth", null=True, blank=True)
    user_type = models.CharField(max_length=100, choices=USER_TYPE_CHOICES, null=True, verbose_name='User Type')
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True, verbose_name='Profile Image')
    default_password = models.BooleanField(default=True, verbose_name='Default Password?')
    
    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        verbose_name_plural = 'Users'
        verbose_name = 'User'
    
    def get_full_name(self):
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        elif self.first_name:
            return f'{self.first_name}'
        elif self.last_name:
            return f'{self.last_name}'
        else:
            return '_'

    def get_gender(self):
        if self.gender == 1:
            return 'Mr.'
        elif self.gender == 2:
            return 'Ms.'
        else:
            return 'Invalid'

    def __str__(self):
        if self.get_full_name():
            return self.get_full_name()
        return self.username

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__previous_phone = self.phone
        self.__previous_email = self.email

    def save(self, *args, **kwargs):   
        if self.__previous_phone != self.phone:
            self.valid_phone = False
        if self.__previous_email != self.email:
            self.valid_email = False
        super(User, self).save()

    def get_role(self):
        if self.user_type:
            return dict(self.USER_TYPE_CHOICES).get(self.user_type)
        return None
    
    def has_module_perms(self, app_label):
        """Override to ensure staff users can see modules they have any permission for"""
        if self.is_active and self.is_staff:
            return True
        return super().has_module_perms(app_label)

    def has_perm(self, perm, obj=None):
        """Override to ensure proper permission checking"""
        if self.is_active and self.is_staff:
            if self.is_superuser:
                return True
            # Check if user has the permission through their groups
            return self.groups.filter(permissions__codename=perm.split('.')[-1]).exists()
        return False


class VerificationCode(General):
    SUBJECT_CHOICES = [
        ("phone", "Phone Number"),
        ("email", "Email"),
        ('login', 'Login'),
        ("password_reset", "Password Reset"),
    ]
    STATUS_CHOICES = [
        (0, "Invalid"),
        (1, "Valid"),
        (2, "Applied"),
    ]
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES, verbose_name="Verification Code Type")
    code = models.CharField(max_length=50, blank=True, editable=False, unique=True,
           default=generate_new_verification_code, verbose_name="Verification Code")
    status = models.PositiveSmallIntegerField(default=1, choices=STATUS_CHOICES, verbose_name="Code Status")
    attempts = models.PositiveSmallIntegerField(default=0, verbose_name="Attempts")
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, verbose_name="User")

    class Meta:
        verbose_name = 'Verification Code'
        verbose_name_plural = 'Verification Codes'

    def __str__(self):
        return f"{self.subject} - {self.code}"
    
    @property
    def get_status(self):
        return dict(self.STATUS_CHOICES)[self.status]

    @property
    def get_subject(self):
        return dict(self.SUBJECT_CHOICES)[self.subject]
