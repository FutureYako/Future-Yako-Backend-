from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from .models import PhoneVerification, Region, University
import re
import random
import string

User = get_user_model()


class PasswordValidator:
    """
    Custom password validator for the registration requirements
    """
    @staticmethod
    def validate(password):
        errors = []
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        
        if not re.search(r'\d', password):
            errors.append("Password must contain at least 1 number.")
        
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\/?]', password):
            errors.append("Password must contain at least 1 symbol.")
        
        if errors:
            raise ValidationError(errors)
        
        return password


class RegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration with conditional fields based on user type
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        validators=[PasswordValidator.validate]
    )
    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    terms_accepted = serializers.BooleanField(required=True)
    
    class Meta:
        model = User
        fields = [
            'phone_number', 'email', 'password', 'confirm_password',
            'terms_accepted'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'phone_number': {'required': True},
        }
    
    def validate_phone_number(self, value):
        """
        Validate phone number format (255XXXXXXXXX)
        """
        pattern = r'^255\d{9}$'
        if not re.match(pattern, value):
            raise serializers.ValidationError(
                "Phone number must be in format 255XXXXXXXXX (e.g., 255622330425)"
            )
        return value
    
    def validate_email(self, value):
        """
        Check if email already exists
        """
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate(self, attrs):
        """
        Validate password confirmation
        """
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': "Passwords do not match."
            })
        
        # Validate terms acceptance
        if not attrs.get('terms_accepted'):
            raise serializers.ValidationError({
                'terms_accepted': "You must agree to the terms and conditions."
            })
        
        return attrs
    
    def create(self, validated_data):
        """
        Create user with hashed password
        """
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        
        # Set username to email if not provided
        if 'username' not in validated_data:
            validated_data['username'] = validated_data['email']
        
        # Set terms_accepted_at timestamp
        from django.utils import timezone
        validated_data['terms_accepted_at'] = timezone.now()
        
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        return user


class PhoneVerificationSerializer(serializers.Serializer):
    """
    Serializer for phone verification code submission
    """
    phone_number = serializers.CharField(required=True)
    verification_code = serializers.CharField(
        required=True,
        min_length=6,
        max_length=6
    )
    
    def validate_verification_code(self, value):
        """
        Ensure verification code contains only digits
        """
        if not value.isdigit():
            raise serializers.ValidationError("Verification code must contain only digits.")
        return value
    
    def validate(self, attrs):
        """
        Validate that verification code matches and is not expired
        """
        phone_number = attrs.get('phone_number')
        verification_code = attrs.get('verification_code')
        
        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            raise serializers.ValidationError({
                'phone_number': "User with this phone number does not exist."
            })
        
        # Get the most recent unverified verification code
        verification = PhoneVerification.objects.filter(
            user=user,
            phone_number=phone_number,
            is_verified=False
        ).order_by('-created_at').first()
        
        if not verification:
            raise serializers.ValidationError({
                'verification_code': "No pending verification found. Please request a new code."
            })
        
        # Check if code is expired (15 minutes)
        from django.utils import timezone
        from datetime import timedelta
        if timezone.now() - verification.created_at > timedelta(minutes=15):
            raise serializers.ValidationError({
                'verification_code': "Verification code has expired. Please request a new one."
            })
        
        # Check attempts (max 5 attempts)
        if verification.attempts >= 5:
            raise serializers.ValidationError({
                'verification_code': "Maximum verification attempts exceeded. Please request a new code."
            })
        
        # Verify code
        if verification.verification_code != verification_code:
            verification.attempts += 1
            verification.save()
            raise serializers.ValidationError({
                'verification_code': f"Invalid verification code. {5 - verification.attempts} attempts remaining."
            })
        
        # Mark as verified
        verification.is_verified = True
        verification.verified_at = timezone.now()
        verification.save()
        
        # Mark user's phone as verified
        user.is_phone_verified = True
        user.save()
        
        attrs['verification'] = verification
        attrs['user'] = user
        
        return attrs


class ResendVerificationCodeSerializer(serializers.Serializer):
    """
    Serializer for resending verification code
    """
    phone_number = serializers.CharField(required=True)
    
    def validate_phone_number(self, value):
        """
        Validate phone number exists and is not already verified
        """
        try:
            user = User.objects.get(phone_number=value)
            if user.is_phone_verified:
                raise serializers.ValidationError("Phone number is already verified.")
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this phone number does not exist.")
        return value


class RegionSerializer(serializers.ModelSerializer):
    """
    Serializer for Region model
    """
    class Meta:
        model = Region
        fields = ['id', 'name', 'code']


class UniversitySerializer(serializers.ModelSerializer):
    """
    Serializer for University model
    """
    region_name = serializers.CharField(source='region.name', read_only=True)
    
    class Meta:
        model = University
        fields = ['id', 'name', 'region', 'region_name']


class ProfileInformationSerializer(serializers.ModelSerializer):
    """
    Serializer for profile information phase (Phase 2)
    """
    # User type selection
    user_type = serializers.ChoiceField(
        choices=User.USER_TYPE_CHOICES,
        required=True
    )
    
    # Personal information
    first_name = serializers.CharField(required=True, max_length=30)
    last_name = serializers.CharField(required=True, max_length=30)
    date_of_birth = serializers.DateField(required=True)
    
    # Location information
    region = serializers.CharField(required=True, max_length=100)
    country = serializers.CharField(read_only=True, default='Tanzania')
    
    # Conditional fields based on user type
    registration_number = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=50
    )
    university = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=200
    )
    company_name = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
        max_length=200
    )
    
    class Meta:
        model = User
        fields = [
            'user_type', 'first_name', 'last_name', 'date_of_birth',
            'region', 'country', 'registration_number', 'university', 'company_name'
        ]
    
    def validate_date_of_birth(self, value):
        """
        Validate that user is at least 18 years old
        """
        from datetime import date
        today = date.today()
        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))
        if age < 18:
            raise serializers.ValidationError("User must be at least 18 years old.")
        return value
    
    def validate(self, attrs):
        """
        Validate conditional fields based on user type
        """
        user_type = attrs.get('user_type')
        
        # Validate student fields
        if user_type == 'student':
            if not attrs.get('registration_number'):
                raise serializers.ValidationError({
                    'registration_number': "Registration number is required for students."
                })
            if not attrs.get('university'):
                raise serializers.ValidationError({
                    'university': "University is required for students."
                })
            # Clear employee fields if present
            attrs['company_name'] = None
        
        # Validate employee fields
        elif user_type == 'employee':
            if not attrs.get('company_name'):
                raise serializers.ValidationError({
                    'company_name': "Company name is required for employees."
                })
            # Clear student fields if present
            attrs['registration_number'] = None
            attrs['university'] = None
        
        return attrs
    
    def update(self, instance, validated_data):
        """
        Update user profile information
        """
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

