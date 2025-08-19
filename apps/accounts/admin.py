from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, EmailVerification, PhoneVerification, PasswordReset


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'profile_name', 'is_email_verified', 'is_phone_verified', 'token_balance', 'is_active')
    list_filter = ('is_email_verified', 'is_phone_verified', 'is_active', 'is_staff', 'created_at')
    search_fields = ('email', 'username', 'profile_name', 'phone_number')
    ordering = ('-created_at',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Profile Information', {'fields': ('profile_picture', 'profile_picture_url', 'profile_name', 'phone_number', 
                                            'country', 'two_mfa_enabled', 'token_balance')}),
        ('Verification Status', {'fields': ('is_email_verified', 'is_phone_verified')}),
        ('OAuth Information', {'fields': ('google_id', 'facebook_id')}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Profile Information', {'fields': ('profile_picture', 'profile_name', 
                                            'phone_number', 'country', 'two_mfa_enabled')}),
    )


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'code', 'is_used', 'expires_at', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__email', 'email', 'code')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(PhoneVerification)
class PhoneVerificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'code', 'is_used', 'expires_at', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__email', 'phone_number', 'code')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(PasswordReset)
class PasswordResetAdmin(admin.ModelAdmin):
    list_display = ('user', 'token', 'is_used', 'expires_at', 'created_at')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__email', 'token')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',) 