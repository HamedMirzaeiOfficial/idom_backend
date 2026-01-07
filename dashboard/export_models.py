"""
مدل‌های مربوط به Export و گزارش‌گیری
"""
from django.db import models
from organization.models import Company, CompanyUser


class ExportLog(models.Model):
    """لاگ Export - برای ذخیره تاریخچه exportها"""
    class ExportFormat(models.TextChoices):
        PDF = 'pdf', 'PDF'
        EXCEL = 'excel', 'Excel'
        CSV = 'csv', 'CSV'
        JSON = 'json', 'JSON'

    class ExportContent(models.TextChoices):
        ALL_DASHBOARD = 'all_dashboard', 'تمام آیتم‌های Dashboard'
        CHARTS = 'charts', 'نمودارها'
        TABLES = 'tables', 'جداول'
        REPORTS = 'reports', 'گزارش‌ها'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='export_logs', verbose_name='شرکت')
    user = models.ForeignKey(CompanyUser, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='export_logs', verbose_name='کاربر')
    export_format = models.CharField(max_length=20, choices=ExportFormat.choices, verbose_name='فرمت Export')
    export_content = models.CharField(max_length=30, choices=ExportContent.choices, default=ExportContent.ALL_DASHBOARD, verbose_name='محتوای Export')
    file_name = models.CharField(max_length=500, verbose_name='نام فایل')
    file_path = models.CharField(max_length=1000, null=True, blank=True, verbose_name='مسیر فایل')
    file_size = models.BigIntegerField(null=True, blank=True, verbose_name='حجم فایل (بایت)')
    is_successful = models.BooleanField(default=True, verbose_name='موفق')
    error_message = models.TextField(null=True, blank=True, verbose_name='پیام خطا')
    filters = models.JSONField(default=dict, null=True, blank=True, verbose_name='فیلترهای اعمال شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "لاگ Export"
        verbose_name_plural = "لاگ‌های Export"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', '-created_at']),
            models.Index(fields=['export_format', '-created_at']),
        ]

    def __str__(self):
        return f"{self.export_format.upper()} - {self.file_name} - {self.created_at}"

