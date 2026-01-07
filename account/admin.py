from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, VerificationCode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['phone', 'get_full_name', 'email', 'user_type', 'is_active', 'is_staff']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'user_type', 'gender', 'valid_phone', 'valid_email']
    search_fields = ['phone', 'email', 'first_name', 'last_name', 'username']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('phone', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'gender', 'date_of_birth', 'profile_image')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('User Type', {'fields': ('user_type',)}),
        ('Verification', {'fields': ('valid_phone', 'valid_email')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Other', {'fields': ('default_password',)}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone', 'password1', 'password2', 'first_name', 'last_name', 'email', 'user_type'),
        }),
    )


@admin.register(VerificationCode)
class VerificationCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'subject', 'user', 'status', 'attempts', 'created_at']
    list_filter = ['subject', 'status', 'created_at']
    search_fields = ['code', 'user__phone', 'user__email']
    readonly_fields = ['code', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('subject', 'code', 'user', 'status', 'attempts')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
