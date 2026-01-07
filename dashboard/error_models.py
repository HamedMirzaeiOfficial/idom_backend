"""
مدل‌های مربوط به خطاها
"""
from django.db import models
from organization.models import Company, Employee
from .camera_models import Camera


class DetectedError(models.Model):
    """خطای شناسایی شده - برای Detected Errors Modal"""
    class ErrorType(models.TextChoices):
        CAMERA_OFFLINE = 'camera_offline', 'دوربین آفلاین'
        INVALID_SHIFT_ATTEMPT = 'invalid_shift_attempt', 'تلاش شیفت نامعتبر'
        FACE_MATCH_FAILED = 'face_match_failed', 'عدم تطابق چهره'
        NO_MASK_DETECTED = 'no_mask_detected', 'عدم تشخیص ماسک'
        SYSTEM_ERROR = 'system_error', 'خطای سیستم'
        NETWORK_ERROR = 'network_error', 'خطای شبکه'
        DATABASE_ERROR = 'database_error', 'خطای دیتابیس'
        AUTHENTICATION_ERROR = 'authentication_error', 'خطای احراز هویت'

    class ErrorSeverity(models.TextChoices):
        LOW = 'low', 'کم'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'
        CRITICAL = 'critical', 'بحرانی'

    class ErrorStatus(models.TextChoices):
        DETECTED = 'detected', 'شناسایی شده'
        IN_REVIEW = 'in_review', 'در حال بررسی'
        RESOLVED = 'resolved', 'حل شده'
        DISMISSED = 'dismissed', 'رد شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='detected_errors', verbose_name='شرکت')
    error_type = models.CharField(max_length=30, choices=ErrorType.choices, verbose_name='نوع خطا')
    severity = models.CharField(max_length=20, choices=ErrorSeverity.choices, default=ErrorSeverity.MEDIUM, verbose_name='شدت')
    status = models.CharField(max_length=20, choices=ErrorStatus.choices, default=ErrorStatus.DETECTED, verbose_name='وضعیت')
    detected_at = models.DateTimeField(verbose_name='زمان شناسایی')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان حل')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان')  # مثل West Gate, Main Entrance, Warehouse - Zone C
    employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='errors', verbose_name='کارمند')
    camera = models.ForeignKey(Camera, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='errors', verbose_name='دوربین')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    error_message = models.TextField(null=True, blank=True, verbose_name='پیام خطا')
    stack_trace = models.TextField(null=True, blank=True, verbose_name='Stack Trace')
    metadata = models.JSONField(default=dict, null=True, blank=True, verbose_name='اطلاعات اضافی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خطای شناسایی شده"
        verbose_name_plural = "خطاهای شناسایی شده"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'severity', 'status', '-detected_at']),
            models.Index(fields=['error_type', '-detected_at']),
            models.Index(fields=['employee', '-detected_at']),
            models.Index(fields=['camera', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.get_error_type_display()} - {self.detected_at}"


class ErrorFrequency(models.Model):
    """فراوانی خطا - برای Most Frequent Error chart"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='error_frequencies', verbose_name='شرکت')
    error_type = models.CharField(max_length=30, choices=DetectedError.ErrorType.choices, verbose_name='نوع خطا')
    frequency_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00-10:00"
    error_count = models.IntegerField(default=0, verbose_name='تعداد خطا')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فراوانی خطا"
        verbose_name_plural = "فراوانی خطاها"
        unique_together = ['company', 'error_type', 'frequency_date', 'time_slot']
        ordering = ['-frequency_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'frequency_date']),
            models.Index(fields=['error_type', 'frequency_date']),
        ]

    def __str__(self):
        return f"{self.get_error_type_display()} - {self.error_count} - {self.frequency_date} - {self.time_slot}"


class ErrorTrend(models.Model):
    """روند خطا - برای Daily Error Trend"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='error_trends', verbose_name='شرکت')
    trend_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00", "10:00"
    error_count = models.IntegerField(default=0, verbose_name='تعداد خطا')
    change_vs_yesterday = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "روند خطا"
        verbose_name_plural = "روندهای خطا"
        unique_together = ['company', 'trend_date', 'time_slot']
        ordering = ['trend_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'trend_date']),
            models.Index(fields=['trend_date', 'time_slot']),
        ]

    def __str__(self):
        return f"{self.trend_date} - {self.time_slot} - {self.error_count} errors"


class ErrorSummary(models.Model):
    """خلاصه خطاها - برای Detected Errors Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='error_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_errors = models.IntegerField(default=0, verbose_name='تعداد کل خطاها')
    critical_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای بحرانی')
    high_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای بالا')
    medium_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای متوسط')
    low_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای کم')
    resolved_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای حل شده')
    unresolved_errors = models.IntegerField(default=0, verbose_name='تعداد خطاهای حل نشده')
    change_vs_yesterday = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه خطا"
        verbose_name_plural = "خلاصه خطاها"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.total_errors} errors"

