from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils.text import slugify
from .models import Company, CompanyOwner, CompanyUser

User = get_user_model()


class CompanyRegistrationSerializer(serializers.Serializer):
    """Serializer for company registration"""
    
    # Company Information
    company_name = serializers.CharField(max_length=200, required=True)
    company_description = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    company_email = serializers.EmailField(required=False, allow_blank=True, allow_null=True)
    company_phone = serializers.CharField(max_length=20, required=False, allow_blank=True, allow_null=True)
    company_website = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    company_address = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    # Owner Information (User Account)
    first_name = serializers.CharField(max_length=200, required=True)
    last_name = serializers.CharField(max_length=200, required=True)
    phone = serializers.CharField(max_length=30, required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    gender = serializers.ChoiceField(choices=User.GENDER_CHOICES, default=1, required=False)
    
    def validate_phone(self, value):
        if User.objects.filter(phone=value).exists():
            raise serializers.ValidationError("A user with this phone number already exists.")
        return value
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate_company_name(self, value):
        if Company.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError("A company with this name already exists.")
        return value
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        # Create User (Owner)
        user = User.objects.create_user(
            phone=validated_data['phone'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            gender=validated_data.get('gender', 1),
            is_staff=True,  # Company owners are staff
            is_active=True,
        )
        
        # Create Company
        company = Company.objects.create(
            name=validated_data['company_name'],
            slug=slugify(validated_data['company_name']),
            description=validated_data.get('company_description'),
            email=validated_data.get('company_email'),
            phone=validated_data.get('company_phone'),
            website=validated_data.get('company_website'),
            address=validated_data.get('company_address'),
            owner=user,
            is_active=True,
        )
        
        # Create CompanyOwner relationship
        CompanyOwner.objects.create(
            company=company,
            user=user
        )
        
        # Create CompanyUser relationship with admin role
        CompanyUser.objects.create(
            company=company,
            user=user,
            role='admin',
            is_active=True,
        )
        
        return {
            'user': user,
            'company': company
        }


class CompanyLoginSerializer(serializers.Serializer):
    """Serializer for company login"""
    phone = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        phone = attrs.get('phone')
        password = attrs.get('password')
        
        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid phone number or password.")
        
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid phone number or password.")
        
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")
        
        # Check if user is associated with any company
        company = None
        if hasattr(user, 'owned_company'):
            company = user.owned_company.company
        else:
            company_user = CompanyUser.objects.filter(user=user, is_active=True).first()
            if company_user:
                company = company_user.company
        
        attrs['user'] = user
        attrs['company'] = company
        return attrs


class CompanySerializer(serializers.ModelSerializer):
    """Serializer for Company model"""
    class Meta:
        model = Company
        fields = ['id', 'name', 'slug', 'email', 'phone', 'website', 'address', 
                  'description', 'logo', 'is_active', 'created_at']
        read_only_fields = ['id', 'slug', 'created_at']

