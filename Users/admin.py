from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import CustomUser, PhoneVerification, Region, University


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """
    Admin interface for Custom User model
    """
    list_display = ['email', 'phone_number', 'user_type', 'is_phone_verified', 'region', 'country', 'is_active', 'date_joined']
    list_filter = ['user_type', 'is_phone_verified', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['email', 'phone_number', 'registration_number', 'company_name', 'university']
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal Information', {
            'fields': ('phone_number', 'first_name', 'last_name')
        }),
        ('User Type & Details', {
            'fields': ('user_type', 'registration_number', 'university', 'company_name')
        }),
        ('Location', {
            'fields': ('region', 'country')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
        ('Verification', {
            'fields': ('is_phone_verified', 'terms_accepted', 'terms_accepted_at')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'phone_number', 'password1', 'password2', 'user_type'),
        }),
    )
    
    readonly_fields = ['date_joined', 'last_login', 'terms_accepted_at']
    ordering = ['-date_joined']


@admin.register(PhoneVerification)
class PhoneVerificationAdmin(admin.ModelAdmin):
    """
    Admin interface for Phone Verification model
    """
    list_display = ['phone_number', 'user_email', 'verification_code', 'is_verified', 'attempts', 'created_at', 'verified_at']
    list_filter = ['is_verified', 'created_at', 'verified_at']
    search_fields = ['phone_number', 'user__email', 'verification_code']
    readonly_fields = ['created_at', 'verified_at']
    
    def user_email(self, obj):
        return obj.user.email if obj.user else '-'
    user_email.short_description = 'User Email'
    
    ordering = ['-created_at']


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    """
    Admin interface for Region model
    """
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    """
    Admin interface for University model
    """
    list_display = ['name', 'region']
    list_filter = ['region']
    search_fields = ['name', 'region__name']
    ordering = ['name']