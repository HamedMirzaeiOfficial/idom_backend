"""
مدل‌های مربوط به Reports & Analytics و Report Library
"""
from django.db import models
from organization.models import Company


class ReportCategory(models.Model):
    """دسته‌بندی‌های گزارش‌ها در Report Library"""
    class CategoryType(models.TextChoices):
        ATTENDANCE = 'attendance', 'Attendance'
        EVENTS = 'events', 'Events'
        EMPLOYEES = 'employees', 'Employees'
        CAMERAS = 'cameras', 'Cameras'
        SAFETY = 'safety', 'Safety'
        EXCEPTIONS = 'exceptions', 'Exceptions'
        PERFORMANCE = 'performance', 'Performance'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='report_categories', verbose_name='شرکت')
    category_type = models.CharField(max_length=30, choices=CategoryType.choices, verbose_name='نوع دسته')
    name = models.CharField(max_length=200, verbose_name='نام دسته')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته‌بندی گزارش"
        verbose_name_plural = "دسته‌بندی‌های گزارش"
        unique_together = ['company', 'category_type']
        ordering = ['order', 'category_type']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['category_type']),
        ]

    def __str__(self):
        return f"{self.get_category_type_display()} - {self.company.name}"


class Report(models.Model):
    """مدل گزارش‌ها در Report Library"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='reports', verbose_name='شرکت')
    report_id = models.CharField(max_length=50, verbose_name='شناسه گزارش', help_text='مثال: 58, 59, 60')
    name = models.CharField(max_length=200, verbose_name='نام گزارش')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات گزارش')
    category = models.ForeignKey(ReportCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='reports', verbose_name='دسته‌بندی')
    report_type = models.CharField(max_length=30, null=True, blank=True, verbose_name='نوع گزارش',
                                  help_text='برای شناسایی نوع گزارش در کد')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.IntegerField(default=0, verbose_name='ترتیب نمایش')
    view_name = models.CharField(max_length=100, null=True, blank=True, verbose_name='نام View',
                                help_text='نام Django view یا API endpoint برای این گزارش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "گزارش"
        verbose_name_plural = "گزارش‌ها"
        unique_together = ['company', 'report_id']
        ordering = ['category', 'order', 'name']
        indexes = [
            models.Index(fields=['company', 'category', 'is_active']),
            models.Index(fields=['report_id']),
            models.Index(fields=['report_type']),
        ]

    def __str__(self):
        return f"{self.report_id} - {self.name} ({self.category.get_category_type_display() if self.category else 'No Category'})"


class ReportFilter(models.Model):
    """فیلترهای گزارش - برای Filters در گزارش‌ها"""
    class FilterType(models.TextChoices):
        DEPARTMENTS = 'departments', 'Departments'
        WORKING_COMPANY = 'working_company', 'Working Company'
        COMPANY_WPS = 'company_wps', 'Company(WPS)'
        DESIGNATION = 'designation', 'Designation'
        VISA_DESIGNATION = 'visa_designation', 'Visa Designation'
        NATIONALITY = 'nationality', 'Nationality'
        RELIGION = 'religion', 'Religion'
        GRADE = 'grade', 'Grade'
        REPORTING_TO = 'reporting_to', 'Reporting To'
        CONTRACT_TYPE = 'contract_type', 'Contract Type'
        CATEGORY = 'category', 'Category'
        JOB_CATEGORY = 'job_category', 'Job Category'
        EMPLOYEE_SHIFT = 'employee_shift', 'Employee Shift'
        WORKING_LOCATION = 'working_location', 'Working Location'
        PROJECT = 'project', 'Project'
        PAY_GROUP = 'pay_group', 'Pay Group'
        JDID_VACANCY = 'jdid_vacancy', 'JDID/Vacancy'
        DISBURSEMENT = 'disbursement', 'Disbursement'
        EMPLOYEE_CODE = 'employee_code', 'Employee Code'
        FULL_NAME = 'full_name', 'Full name'
        DATE_RANGE = 'date_range', 'Date Range'
        FROM_DATE = 'from_date', 'From Date'
        TO_DATE = 'to_date', 'To Date'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='report_filters', verbose_name='شرکت')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='filters', null=True, blank=True,
                               verbose_name='گزارش')
    filter_type = models.CharField(max_length=30, choices=FilterType.choices, verbose_name='نوع فیلتر')
    filter_value = models.JSONField(null=True, blank=True, verbose_name='مقدار فیلتر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر گزارش"
        verbose_name_plural = "فیلترهای گزارش"
        indexes = [
            models.Index(fields=['company', 'report', 'filter_type']),
            models.Index(fields=['is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_filter_type_display()} - {self.report.name if self.report else 'Global'}"


class ReportExecution(models.Model):
    """اجرای گزارش - برای ذخیره پارامترهای اجرا و نتایج"""
    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        RUNNING = 'running', 'در حال اجرا'
        COMPLETED = 'completed', 'تکمیل شده'
        FAILED = 'failed', 'ناموفق'
        CANCELLED = 'cancelled', 'لغو شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='report_executions', verbose_name='شرکت')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='executions', verbose_name='گزارش')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='executed_reports', verbose_name='کاربر اجرا کننده')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='وضعیت')
    parameters = models.JSONField(default=dict, null=True, blank=True, verbose_name='پارامترهای اجرا',
                                 help_text='مثال: {"from_date": "2023-05-17", "to_date": "2023-05-17", "employee_code": "JY5595"}')
    result_data = models.JSONField(null=True, blank=True, verbose_name='داده‌های نتیجه')
    result_file = models.FileField(upload_to='reports/results/', null=True, blank=True, verbose_name='فایل نتیجه')
    error_message = models.TextField(null=True, blank=True, verbose_name='پیام خطا')
    execution_time = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True,
                                        verbose_name='زمان اجرا (ثانیه)')
    started_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان شروع')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان تکمیل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "اجرای گزارش"
        verbose_name_plural = "اجراهای گزارش"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'report', 'status', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status', 'started_at']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.get_status_display()} - {self.created_at}"


class ReportTemplate(models.Model):
    """قالب‌های گزارش - برای سفارشی‌سازی نمایش گزارش‌ها"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='report_templates', verbose_name='شرکت')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='templates', verbose_name='گزارش')
    name = models.CharField(max_length=200, verbose_name='نام قالب')
    template_type = models.CharField(max_length=50, verbose_name='نوع قالب',
                                     help_text='مثال: pdf, excel, html, json')
    template_content = models.TextField(null=True, blank=True, verbose_name='محتوای قالب')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "قالب گزارش"
        verbose_name_plural = "قالب‌های گزارش"
        indexes = [
            models.Index(fields=['company', 'report', 'is_default']),
            models.Index(fields=['template_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.name} ({self.template_type})"


class ReportSchedule(models.Model):
    """زمان‌بندی گزارش‌ها - برای اجرای خودکار گزارش‌ها"""
    class ScheduleType(models.TextChoices):
        DAILY = 'daily', 'روزانه'
        WEEKLY = 'weekly', 'هفتگی'
        MONTHLY = 'monthly', 'ماهانه'
        CUSTOM = 'custom', 'سفارشی'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='report_schedules', verbose_name='شرکت')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='schedules', verbose_name='گزارش')
    name = models.CharField(max_length=200, verbose_name='نام زمان‌بندی')
    schedule_type = models.CharField(max_length=20, choices=ScheduleType.choices, verbose_name='نوع زمان‌بندی')
    cron_expression = models.CharField(max_length=100, null=True, blank=True, verbose_name='عبارت Cron',
                                       help_text='برای زمان‌بندی سفارشی')
    next_run_at = models.DateTimeField(null=True, blank=True, verbose_name='اجرای بعدی در')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    last_run_at = models.DateTimeField(null=True, blank=True, verbose_name='آخرین اجرا در')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "زمان‌بندی گزارش"
        verbose_name_plural = "زمان‌بندی‌های گزارش"
        indexes = [
            models.Index(fields=['company', 'report', 'is_active']),
            models.Index(fields=['next_run_at', 'is_active']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.get_schedule_type_display()}"

