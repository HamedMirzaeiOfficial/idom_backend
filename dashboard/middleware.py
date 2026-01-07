"""
Middleware برای مدیریت دیتابیس شرکت‌ها در Multi-tenant
"""
from threading import local
from django.utils.deprecation import MiddlewareMixin
from django.db import OperationalError
try:
    from organization.models import Company
except (ImportError, OperationalError):
    Company = None

_thread_locals = local()


def get_current_company():
    """دریافت شرکت فعلی از thread-local storage"""
    return getattr(_thread_locals, 'company', None)


def set_current_company(company):
    """تنظیم شرکت فعلی در thread-local storage"""
    _thread_locals.company = company
    if company:
        _thread_locals.company_db = company.database_name
    else:
        _thread_locals.company_db = None


def get_current_company_db():
    """دریافت نام دیتابیس شرکت فعلی"""
    return getattr(_thread_locals, 'company_db', 'default')


class CompanyMiddleware(MiddlewareMixin):
    """
    Middleware برای تشخیص و تنظیم شرکت فعلی از request
    می‌تواند از subdomain، header، یا parameter استفاده کند
    """
    
    def process_request(self, request):
        """پردازش request و تشخیص شرکت"""
        company = None
        
        # روش 1: از subdomain (مثلاً company1.example.com)
        host = request.get_host()
        subdomain = host.split('.')[0] if '.' in host else None
        
        if subdomain and subdomain != 'www' and Company:
            try:
                company = Company.objects.get(slug=subdomain, is_active=True)
            except (Company.DoesNotExist, OperationalError):
                pass
        
        # روش 2: از header (X-Company-Slug)
        if not company and Company:
            company_slug = request.headers.get('X-Company-Slug')
            if company_slug:
                try:
                    company = Company.objects.get(slug=company_slug, is_active=True)
                except (Company.DoesNotExist, OperationalError):
                    pass
        
        # روش 3: از query parameter (?company=slug)
        if not company and Company:
            company_slug = request.GET.get('company')
            if company_slug:
                try:
                    company = Company.objects.get(slug=company_slug, is_active=True)
                except (Company.DoesNotExist, OperationalError):
                    pass
        
        # روش 4: از user (اگر کاربر عضو یک شرکت باشد)
        if not company and request.user.is_authenticated:
            try:
                from organization.models import CompanyUser
                company_user = CompanyUser.objects.filter(
                    user=request.user,
                    is_active=True
                ).select_related('company').first()
                if company_user:
                    company = company_user.company
            except (ImportError, OperationalError, AttributeError):
                pass
        
        # تنظیم شرکت در thread-local
        set_current_company(company)
        
        # اضافه کردن company به request برای استفاده در views
        request.company = company
    
    def process_response(self, request, response):
        """پاک کردن thread-local بعد از response"""
        set_current_company(None)
        return response

