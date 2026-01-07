from django.db import models
from organization.models import Company


class VisionCapabilityCategory(models.Model):
    """دسته‌بندی قابلیت‌های Vision (Worker Safety, Emergency Events, etc.)"""
    name = models.CharField(max_length=100, verbose_name='نام دسته')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته قابلیت Vision"
        verbose_name_plural = "دسته‌های قابلیت Vision"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class VisionCapability(models.Model):
    """قابلیت‌های Vision (PPE Compliance, Slip And Fall, etc.)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='vision_capabilities',
                               verbose_name='شرکت')
    category = models.ForeignKey(VisionCapabilityCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='capabilities', verbose_name='دسته')
    name = models.CharField(max_length=200, verbose_name='نام قابلیت',
                           help_text='مثال: PPE Compliance, Slip And Fall')
    slug = models.SlugField(max_length=200, verbose_name='Slug')
    description = models.TextField(verbose_name='توضیحات',
                                   help_text='توضیحات کامل قابلیت')
    short_description = models.CharField(max_length=500, null=True, blank=True,
                                        verbose_name='توضیحات کوتاه',
                                        help_text='برای نمایش در کارت')
    image = models.ImageField(upload_to='capabilities/', null=True, blank=True,
                             verbose_name='تصویر',
                             help_text='تصویر کارت قابلیت')
    video_url = models.URLField(null=True, blank=True, verbose_name='لینک ویدیو')
    is_enabled = models.BooleanField(default=False, verbose_name='فعال',
                                    help_text='Toggle switch برای فعال/غیرفعال کردن')
    is_recommended = models.BooleanField(default=False, verbose_name='پیشنهادی',
                                        help_text='برای فیلتر Recommended')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    tags = models.JSONField(default=list, null=True, blank=True,
                           verbose_name='تگ‌ها',
                           help_text='لیست تگ‌ها برای فیلتر')
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='اطلاعات اضافی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "قابلیت Vision"
        verbose_name_plural = "قابلیت‌های Vision"
        unique_together = ['company', 'slug']
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'is_enabled']),
            models.Index(fields=['category', 'is_enabled']),
            models.Index(fields=['is_recommended']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class CameraConfiguration(models.Model):
    """تنظیمات Camera در Configuration"""
    class ResolutionChoice(models.TextChoices):
        FULL_HD = 'full_hd', 'Full HD (1920x1080)'
        HD = 'hd', 'HD (1280x720)'
        SD = 'sd', 'SD (640x480)'

    class FrameRateChoice(models.TextChoices):
        FPS_60 = '60', '60 FPS'
        FPS_30 = '30', '30 FPS'
        FPS_15 = '15', '15 FPS'

    class AlertMethodChoice(models.TextChoices):
        EMAIL = 'email', 'Email'
        SMS = 'sms', 'SMS'
        PUSH_ALERT = 'push_alert', 'Push Alert'

    class AlertDelayChoice(models.TextChoices):
        SEC_10 = '10_sec', '10 Sec'
        SEC_30 = '30_sec', '30 Sec'
        MIN_1 = '1_min', '1 Min'
        CUSTOM = 'custom', 'Custom Duration'

    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='camera_config',
                                   verbose_name='شرکت')
    liveness_threshold = models.IntegerField(default=50, verbose_name='Liveness Threshold',
                                            help_text='Drag the slider or type a precise percentage (0-100%)')
    resolution = models.CharField(max_length=20, choices=ResolutionChoice.choices,
                                 default=ResolutionChoice.FULL_HD, verbose_name='Camera Resolution',
                                 help_text='Select the video capture quality')
    frame_rate = models.CharField(max_length=10, choices=FrameRateChoice.choices,
                                 default=FrameRateChoice.FPS_60, verbose_name='Frame Rate (FPS)',
                                 help_text='Adjust capture smoothness')
    alert_method = models.CharField(max_length=20, choices=AlertMethodChoice.choices,
                                   default=AlertMethodChoice.EMAIL, verbose_name='Alert Method',
                                   help_text='Choose how alerts are presented')
    alert_trigger_delay = models.CharField(max_length=20, choices=AlertDelayChoice.choices,
                                          default=AlertDelayChoice.SEC_10, verbose_name='Alert Trigger Delay',
                                          help_text='Time before sending an alert')
    custom_delay_seconds = models.IntegerField(null=True, blank=True, verbose_name='Custom Delay (Seconds)',
                                              help_text='برای Custom Duration (مثال: 25 Sec)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات Camera"
        verbose_name_plural = "تنظیمات Camera"

    def __str__(self):
        return f"Camera Config - {self.company.name}"


class ReportingPreferences(models.Model):
    """تنظیمات Reporting Preferences در Configuration"""
    class ReportViewModeChoice(models.TextChoices):
        SUMMARY = 'summary', 'Summary View'
        DETAILED = 'detailed', 'Detailed View'
        GRAPH_FOCUSED = 'graph_focused', 'Graph-Focused View'

    class DataRefreshIntervalChoice(models.TextChoices):
        REAL_TIME = 'real_time', 'Real-Time'
        EVERY_1_MIN = '1_min', 'Every 1 Min'
        EVERY_5_MIN = '5_min', 'Every 5 Min'

    class ExportFormatChoice(models.TextChoices):
        PDF = 'pdf', 'PDF'
        EXCEL = 'excel', 'Excel'
        CSV = 'csv', 'CSV'

    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='reporting_preferences',
                                  verbose_name='شرکت')
    report_view_mode = models.CharField(max_length=20, choices=ReportViewModeChoice.choices,
                                       default=ReportViewModeChoice.SUMMARY, verbose_name='Report View Mode',
                                       help_text='Selects how data visuals are displayed')
    data_refresh_interval = models.CharField(max_length=20, choices=DataRefreshIntervalChoice.choices,
                                            default=DataRefreshIntervalChoice.REAL_TIME,
                                            verbose_name='Data Refresh Interval',
                                            help_text='Sets the frequency of data updates')
    export_format = models.CharField(max_length=20, choices=ExportFormatChoice.choices,
                                    default=ExportFormatChoice.PDF, verbose_name='Export Format',
                                    help_text='Chooses the file type for data export')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات Reporting Preferences"
        verbose_name_plural = "تنظیمات Reporting Preferences"

    def __str__(self):
        return f"Reporting Preferences - {self.company.name}"

