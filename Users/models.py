from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class CustomUser(AbstractUser):
    """
    Custom User model with phone number authentication and user type differentiation
    """
    USER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('employee', 'Employee'),
    ]
    
    phone_validator = RegexValidator(
        regex=r'^255\d{9}$',
        message="Phone number must be in format 255XXXXXXXXX (e.g., 255622330425)"
    )
    
    phone_number = models.CharField(
        max_length=15,
        unique=True,
        validators=[phone_validator],
        help_text="Phone number in format 255XXXXXXXXX"
    )
    email = models.EmailField(unique=True)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    is_phone_verified = models.BooleanField(default=False)
    terms_accepted = models.BooleanField(default=False)
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    
    # Student specific fields
    registration_number = models.CharField(max_length=50, null=True, blank=True)
    university = models.CharField(max_length=200, null=True, blank=True)
    
    # Employee specific fields
    company_name = models.CharField(max_length=200, null=True, blank=True)
    
    # Common location fields
    region = models.CharField(max_length=100, null=True, blank=True)
    country = models.CharField(max_length=100, default='Tanzania')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'phone_number']
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.email} - {self.get_user_type_display()}"


class PhoneVerification(models.Model):
    """
    Model to store phone verification codes
    """
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='phone_verifications')
    phone_number = models.CharField(max_length=15)
    verification_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Phone Verification'
        verbose_name_plural = 'Phone Verifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.phone_number} - {self.verification_code}"


class Region(models.Model):
    """
    Model to store regions in Tanzania
    """
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True, null=True, blank=True)
    
    class Meta:
        verbose_name = 'Region'
        verbose_name_plural = 'Regions'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class University(models.Model):
    """
    Model to store universities in Tanzania
    """
    name = models.CharField(max_length=200, unique=True)
    region = models.ForeignKey(Region, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name = 'University'
        verbose_name_plural = 'Universities'
        ordering = ['name']
    
    def __str__(self):
        return self.name