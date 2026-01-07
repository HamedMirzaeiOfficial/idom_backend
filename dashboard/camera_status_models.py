"""
مدل‌های مربوط به وضعیت دوربین‌ها
"""
from django.db import models
from organization.models import Company, Site
from .camera_models import Camera


class CameraStatus(models.Model):
    """وضعیت دوربین - برای Connected Cameras Modal"""
    class StatusType(models.TextChoices):
        ONLINE = 'online', 'آنلاین'
        OFFLINE = 'offline', 'آفلاین'
        LOW_QUALITY_STREAM = 'low_quality_stream', 'جریان کم کیفیت'
        MAINTENANCE = 'maintenance', 'در حال تعمیر'
        CONNECTING = 'connecting', 'در حال اتصال'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_statuses', verbose_name='شرکت')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='statuses', verbose_name='دوربین')
    status_type = models.CharField(max_length=30, choices=StatusType.choices, verbose_name='نوع وضعیت')
    status_date = models.DateField(verbose_name='تاریخ')
    connection_stability = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='پایداری اتصال (%)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "وضعیت دوربین"
        verbose_name_plural = "وضعیت دوربین‌ها"
        unique_together = ['company', 'camera', 'status_date']
        ordering = ['-status_date', 'camera']
        indexes = [
            models.Index(fields=['company', 'status_date']),
            models.Index(fields=['status_type', 'status_date']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_status_type_display()} - {self.status_date}"


class CameraIssue(models.Model):
    """مشکلات دوربین - برای Recent Issues"""
    class IssueType(models.TextChoices):
        STREAM_LOST = 'stream_lost', 'از دست رفتن جریان'
        LOW_RESOLUTION = 'low_resolution', 'رزولوشن پایین'
        CONNECTION_FAILED = 'connection_failed', 'خطا در اتصال'
        CAMERA_OFFLINE = 'camera_offline', 'دوربین آفلاین'
        POOR_QUALITY = 'poor_quality', 'کیفیت پایین'
        HARDWARE_ERROR = 'hardware_error', 'خطای سخت‌افزاری'

    class IssueStatus(models.TextChoices):
        DETECTED = 'detected', 'شناسایی شده'
        IN_PROGRESS = 'in_progress', 'در حال بررسی'
        RESOLVED = 'resolved', 'حل شده'
        AUTO_RECONNECTED = 'auto_reconnected', 'اتصال خودکار مجدد'
        TECHNICIAN_REQUIRED = 'technician_required', 'نیاز به تکنسین'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_issues', verbose_name='شرکت')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='issues', verbose_name='دوربین')
    issue_type = models.CharField(max_length=30, choices=IssueType.choices, verbose_name='نوع مشکل')
    status = models.CharField(max_length=30, choices=IssueStatus.choices, default=IssueStatus.DETECTED, verbose_name='وضعیت')
    detected_at = models.DateTimeField(verbose_name='زمان شناسایی')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان حل')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    auto_reconnect_attempted = models.BooleanField(default=False, verbose_name='تلاش اتصال خودکار')
    technician_notified = models.BooleanField(default=False, verbose_name='تکنسین اطلاع داده شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "مشکل دوربین"
        verbose_name_plural = "مشکلات دوربین"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'status', '-detected_at']),
            models.Index(fields=['camera', '-detected_at']),
            models.Index(fields=['issue_type', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_issue_type_display()} - {self.detected_at}"


class SiteCameraDistribution(models.Model):
    """توزیع دوربین‌ها در سایت‌ها - برای Site & Building Distribution"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='site_camera_distributions', verbose_name='شرکت')
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='camera_distributions', verbose_name='سایت')
    building_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام ساختمان')  # مثل Headquarters, Warehouse, Production Zone
    camera_count = models.IntegerField(default=0, verbose_name='تعداد دوربین')
    distribution_date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "توزیع دوربین سایت"
        verbose_name_plural = "توزیع دوربین‌های سایت"
        unique_together = ['company', 'site', 'building_name', 'distribution_date']
        ordering = ['-distribution_date', 'site']
        indexes = [
            models.Index(fields=['company', 'distribution_date']),
            models.Index(fields=['site', 'distribution_date']),
        ]

    def __str__(self):
        return f"{self.site.name} - {self.building_name or 'N/A'} - {self.camera_count} cameras - {self.distribution_date}"


class CameraConnectionSummary(models.Model):
    """خلاصه اتصال دوربین‌ها - برای Connected Cameras Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_connection_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_cameras = models.IntegerField(default=0, verbose_name='تعداد کل دوربین‌ها')
    connected_cameras = models.IntegerField(default=0, verbose_name='تعداد دوربین‌های متصل')
    online_count = models.IntegerField(default=0, verbose_name='تعداد آنلاین')
    offline_count = models.IntegerField(default=0, verbose_name='تعداد آفلاین')
    low_quality_stream_count = models.IntegerField(default=0, verbose_name='تعداد جریان کم کیفیت')
    connection_stability = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='پایداری اتصال (%)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه اتصال دوربین"
        verbose_name_plural = "خلاصه اتصال دوربین‌ها"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.connected_cameras}/{self.total_cameras}"

