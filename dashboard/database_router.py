"""
Database Router برای Multi-tenant
هر شرکت یک دیتابیس جداگانه دارد
"""
from django.conf import settings


class CompanyDatabaseRouter:
    """
    Router برای هدایت مدل‌های مربوط به شرکت‌ها به دیتابیس مناسب
    """
    
    # مدل‌هایی که باید در دیتابیس اصلی (default) باشند
    main_db_models = {
        'company',
        'companyowner',
        'companyuser',
        'dashboardsettings',
        'notification',
        'activitylog',
        'dashboardstatistics',
        'dashboardwidget',
        'userprofile',
    }
    
    # مدل‌هایی که باید در دیتابیس شرکت‌ها باشند
    tenant_db_models = {
        'employee',
        'attendance',
        'performancemetrics',
        'timeattendancesummary',
        'camera',
        'abnormalbehavior',
        'abnormalbehaviorsummary',
        'event',
        'exceptionrequest',
    }

    def db_for_read(self, model, **hints):
        """تعیین دیتابیس برای خواندن"""
        if model._meta.app_label == 'dashboard':
            model_name = model._meta.model_name.lower()
            if model_name in self.main_db_models:
                return 'default'
            elif model_name in self.tenant_db_models:
                # در اینجا باید دیتابیس شرکت را از context دریافت کنیم
                # برای مثال از request یا thread-local storage
                return self.get_company_db(hints)
        return None

    def db_for_write(self, model, **hints):
        """تعیین دیتابیس برای نوشتن"""
        if model._meta.app_label == 'dashboard':
            model_name = model._meta.model_name.lower()
            if model_name in self.main_db_models:
                return 'default'
            elif model_name in self.tenant_db_models:
                return self.get_company_db(hints)
        return None

    def allow_relation(self, obj1, obj2, **hints):
        """اجازه ارتباط بین مدل‌ها"""
        # اگر هر دو در یک دیتابیس باشند، اجازه ارتباط بده
        db_set = {'default', self.get_company_db(hints)}
        if obj1._state.db in db_set and obj2._state.db in db_set:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """تعیین اینکه migration در کدام دیتابیس اجرا شود"""
        if app_label == 'dashboard':
            if model_name:
                model_name = model_name.lower()
                if model_name in self.main_db_models:
                    return db == 'default'
                elif model_name in self.tenant_db_models:
                    # Migration برای مدل‌های tenant باید در همه دیتابیس‌های شرکت اجرا شود
                    # این نیاز به مدیریت دستی دارد
                    return db != 'default'
            else:
                # برای migration کلی
                return True
        return None

    def get_company_db(self, hints):
        """
        دریافت نام دیتابیس شرکت از hints
        hints می‌تواند شامل 'instance' یا 'company' باشد
        """
        # اگر instance در hints باشد
        if 'instance' in hints:
            instance = hints['instance']
            if hasattr(instance, 'company'):
                company = instance.company
                if hasattr(company, 'database_name'):
                    return company.database_name
        
        # اگر company مستقیماً در hints باشد
        if 'company' in hints:
            company = hints['company']
            if hasattr(company, 'database_name'):
                return company.database_name
        
        # استفاده از thread-local storage از middleware
        from .middleware import get_current_company_db
        company_db = get_current_company_db()
        if company_db and company_db != 'default':
            return company_db
        
        # پیش‌فرض: دیتابیس اصلی
        return 'default'

