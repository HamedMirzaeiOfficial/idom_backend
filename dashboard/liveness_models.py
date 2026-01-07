"""
مدل‌های مربوط به Liveness Verification
"""
from django.db import models
from organization.models import Company, Employee


class LivenessVerification(models.Model):
    """تأیید Liveness - برای Liveness Success"""
    class VerificationStatus(models.TextChoices):
        SUCCESS = 'success', 'موفق'
        FAILED = 'failed', 'ناموفق'
        PENDING = 'pending', 'در انتظار'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='liveness_verifications', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='liveness_verifications', 
                               null=True, blank=True, verbose_name='کارمند')
    verification_time = models.DateTimeField(verbose_name='زمان تأیید')
    status = models.CharField(max_length=20, choices=VerificationStatus.choices, default=VerificationStatus.PENDING, verbose_name='وضعیت')
    attempt_number = models.IntegerField(default=1, verbose_name='شماره تلاش')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان')  # مثل Head Office, Warehouse, Main Gate
    device_info = models.TextField(null=True, blank=True, verbose_name='اطلاعات دستگاه')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "تأیید Liveness"
        verbose_name_plural = "تأییدهای Liveness"
        ordering = ['-verification_time']
        indexes = [
            models.Index(fields=['company', 'verification_time']),
            models.Index(fields=['employee', 'verification_time']),
            models.Index(fields=['status', 'verification_time']),
            models.Index(fields=['location', 'verification_time']),
        ]

    def __str__(self):
        return f"{self.employee.full_name if self.employee else 'Unknown'} - {self.get_status_display()} - {self.verification_time}"


class LivenessSummary(models.Model):
    """خلاصه Liveness - برای نمایش در Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='liveness_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_attempts = models.IntegerField(default=0, verbose_name='تعداد کل تلاش‌ها')
    successful_attempts = models.IntegerField(default=0, verbose_name='تعداد موفق')
    failed_attempts = models.IntegerField(default=0, verbose_name='تعداد ناموفق')
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ موفقیت (%)')
    single_attempt_success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ موفقیت در یک تلاش (%)')
    multi_attempt_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ نیاز به تلاش مجدد (%)')
    average_retries_per_failed = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='میانگین تلاش مجدد برای ناموفق')
    most_common_retry_time = models.CharField(max_length=50, null=True, blank=True, verbose_name='زمان رایج تلاش مجدد')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه Liveness"
        verbose_name_plural = "خلاصه Liveness"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.success_rate}%"


class LocationLivenessRate(models.Model):
    """نرخ موفقیت Liveness بر اساس مکان"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='location_liveness_rates', verbose_name='شرکت')
    location = models.CharField(max_length=200, verbose_name='مکان')
    rate_date = models.DateField(verbose_name='تاریخ')
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ موفقیت (%)')
    total_attempts = models.IntegerField(default=0, verbose_name='تعداد کل تلاش‌ها')
    successful_attempts = models.IntegerField(default=0, verbose_name='تعداد موفق')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "نرخ Liveness مکان"
        verbose_name_plural = "نرخ‌های Liveness مکان"
        unique_together = ['company', 'location', 'rate_date']
        ordering = ['-rate_date', 'location']
        indexes = [
            models.Index(fields=['company', 'rate_date']),
            models.Index(fields=['location', 'rate_date']),
        ]

    def __str__(self):
        return f"{self.location} - {self.success_rate}% - {self.rate_date}"

