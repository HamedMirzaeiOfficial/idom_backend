from django.contrib import admin
from django.utils.html import format_html
from .models import Company, Employee, CompanyUser


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'updated_at']
    search_fields = ['name', 'email', 'phone', 'description']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'logo', 'is_active')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website', 'address')
        }),
        ('Owner', {
            'fields': ('owner',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('owner')


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_code', 'full_name', 'company', 'designation', 'status', 'user', 'date_of_joining']
    list_filter = ['status', 'gender', 'contract_type', 'company', 'date_of_joining', 'created_at']
    search_fields = ['employee_code', 'first_name', 'last_name', 'email', 'phone_number', 'national_id']
    readonly_fields = ['employee_code', 'created_at', 'updated_at']
    ordering = ['last_name', 'first_name']
    raw_id_fields = ['company', 'user', 'reporting_to']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'user', 'employee_code', 'employee_doc_no', 'status')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number', 'national_id', 
                      'gender', 'date_of_birth', 'nationality', 'photo')
        }),
        ('Personal Details', {
            'fields': ('marital_status', 'religion', 'blood_group', 'visa_designation'),
            'classes': ('collapse',)
        }),
        ('Job Information', {
            'fields': ('department', 'designation', 'job_category', 'grade', 'division',
                      'working_company', 'company_wps', 'reporting_to', 'reporting_manager')
        }),
        ('Contract Information', {
            'fields': ('contract_type', 'employee_shift', 'working_location', 'project', 'pay_group')
        }),
        ('Employment Dates', {
            'fields': ('date_of_joining', 'training_months', 'probation_start_on', 
                      'probation_months', 'confirmation_date', 'notice_period_months')
        }),
        ('Additional Information', {
            'fields': ('address', 'notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Full Name'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('company', 'user', 'reporting_to')


@admin.register(CompanyUser)
class CompanyUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'company', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'user__phone', 'company__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['company', 'role']
    raw_id_fields = ['company', 'user']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('company', 'user', 'role', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('company', 'user')

