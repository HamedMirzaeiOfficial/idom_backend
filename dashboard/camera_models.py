"""
مدل‌های مربوط به دوربین‌ها و نظارت
"""
from django.db import models
from organization.models import Company


class Camera(models.Model):
    """مدل دوربین - متصل به NVR با کانال و برند"""
    class Status(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        INACTIVE = 'inactive', 'غیرفعال'
        ONLINE = 'online', 'آنلاین'
        OFFLINE = 'offline', 'آفلاین'
        MAINTENANCE = 'maintenance', 'در حال تعمیر'

    class CameraType(models.TextChoices):
        INDOOR = 'indoor', 'داخلی'
        OUTDOOR = 'outdoor', 'خارجی'
        PTZ = 'ptz', 'چرخشی (PTZ)'
        DOME = 'dome', 'گنبدی'
        BULLET = 'bullet', 'گلوله‌ای'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='cameras', verbose_name='شرکت')
    nvr = models.ForeignKey('NVR', on_delete=models.SET_NULL, null=True, blank=True, related_name='cameras', verbose_name='NVR')
    name = models.CharField(max_length=200, verbose_name='نام دوربین')
    camera_id = models.CharField(max_length=100, unique=True, verbose_name='شناسه دوربین')
    camera_type = models.CharField(max_length=20, choices=CameraType.choices, default=CameraType.INDOOR, verbose_name='نوع دوربین')
    brand = models.CharField(max_length=100, null=True, blank=True, verbose_name='برند', help_text='مثال: Hikvision')
    channel_number = models.IntegerField(null=True, blank=True, verbose_name='شماره کانال', help_text='مثال: 1')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP')
    port = models.IntegerField(default=80, null=True, blank=True, verbose_name='پورت')
    rtsp_url = models.URLField(null=True, blank=True, verbose_name='آدرس RTSP')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='موقعیت')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name='عرض جغرافیایی')
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name='طول جغرافیایی')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, verbose_name='وضعیت')
    is_recording = models.BooleanField(default=False, verbose_name='در حال ضبط')
    is_enabled = models.BooleanField(default=True, verbose_name='فعال')
    last_seen = models.DateTimeField(null=True, blank=True, verbose_name='آخرین مشاهده')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دوربین"
        verbose_name_plural = "دوربین‌ها"
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['camera_id']),
            models.Index(fields=['nvr', 'channel_number']),
            models.Index(fields=['nvr', 'status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.camera_id})"


class AbnormalBehavior(models.Model):
    """مدل رفتارهای غیرعادی شناسایی شده"""
    class BehaviorType(models.TextChoices):
        UNAUTHORIZED_ENTRY = 'unauthorized_entry', 'ورود غیرمجاز'
        SMOKING = 'smoking', 'سیگار کشیدن'
        NO_MASK = 'no_mask', 'نداشتن ماسک'
        LOITERING = 'loitering', 'پرسه زدن'
        FIGHTING = 'fighting', 'درگیری'
        TRESPASSING = 'trespassing', 'تجاوز'
        SUSPICIOUS_ACTIVITY = 'suspicious_activity', 'فعالیت مشکوک'
        VIOLENCE = 'violence', 'خشونت'
        THEFT = 'theft', 'دزدی'
        VANDALISM = 'vandalism', 'تخریب'

    class Severity(models.TextChoices):
        LOW = 'low', 'کم'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'
        CRITICAL = 'critical', 'بحرانی'

    class Status(models.TextChoices):
        DETECTED = 'detected', 'شناسایی شده'
        REVIEWED = 'reviewed', 'بررسی شده'
        CONFIRMED = 'confirmed', 'تأیید شده'
        FALSE_ALARM = 'false_alarm', 'هشدار کاذب'
        RESOLVED = 'resolved', 'حل شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormal_behaviors', verbose_name='شرکت')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='abnormal_behaviors', verbose_name='دوربین')
    behavior_type = models.CharField(max_length=30, choices=BehaviorType.choices, verbose_name='نوع رفتار')
    detected_at = models.DateTimeField(verbose_name='زمان شناسایی')
    time_slot = models.CharField(max_length=50, null=True, blank=True, verbose_name='بازه زمانی')  # مثل "08:00-10:00"
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM, verbose_name='شدت')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DETECTED, verbose_name='وضعیت')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    image_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر')
    video_url = models.URLField(null=True, blank=True, verbose_name='لینک ویدیو')
    employee = models.ForeignKey('Employee', on_delete=models.SET_NULL, null=True, blank=True, 
                               related_name='abnormal_behaviors', verbose_name='کارمند مرتبط')
    reviewed_by = models.ForeignKey('CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='reviewed_behaviors', verbose_name='بررسی کننده')
    review_notes = models.TextField(null=True, blank=True, verbose_name='یادداشت بررسی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "رفتار غیرعادی"
        verbose_name_plural = "رفتارهای غیرعادی"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'detected_at']),
            models.Index(fields=['camera', 'detected_at']),
            models.Index(fields=['behavior_type', 'detected_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.get_behavior_type_display()} - {self.detected_at}"


class AbnormalBehaviorSummary(models.Model):
    """خلاصه رفتارهای غیرعادی برای Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormal_behavior_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00-10:00"
    unauthorized_entry_count = models.IntegerField(default=0, verbose_name='تعداد ورود غیرمجاز')
    smoking_count = models.IntegerField(default=0, verbose_name='تعداد سیگار کشیدن')
    no_mask_count = models.IntegerField(default=0, verbose_name='تعداد بدون ماسک')
    total_count = models.IntegerField(default=0, verbose_name='مجموع')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه رفتار غیرعادی"
        verbose_name_plural = "خلاصه رفتارهای غیرعادی"
        unique_together = ['company', 'summary_date', 'time_slot']
        ordering = ['-summary_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.time_slot}"


class EmployeeAbnormality(models.Model):
    """رفتار غیرعادی کارمند - برای Abnormalities Modal"""
    class AbnormalityType(models.TextChoices):
        UNAUTHORIZED_ENTRY = 'unauthorized_entry', 'ورود غیرمجاز'
        MISSING_CLOCK_IN = 'missing_clock_in', 'عدم ثبت ورود'
        EARLY_EXIT = 'early_exit', 'خروج زودتر'
        EXTENDED_IDLE_TIME = 'extended_idle_time', 'زمان بیکاری طولانی'
        LONG_BREAKS = 'long_breaks', 'استراحت‌های طولانی'
        SMOKING = 'smoking', 'سیگار کشیدن'
        NO_MASK = 'no_mask', 'نداشتن ماسک'
        UNAUTHORIZED_ACCESS = 'unauthorized_access', 'دسترسی غیرمجاز'
        MULTIPLE_VIOLATIONS = 'multiple_violations', 'تخلفات متعدد'

    class Severity(models.TextChoices):
        LOW = 'low', 'کم'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'
        CRITICAL = 'critical', 'بحرانی'

    class Status(models.TextChoices):
        UNRESOLVED = 'unresolved', 'حل نشده'
        RESOLVED = 'resolved', 'حل شده'
        IN_REVIEW = 'in_review', 'در حال بررسی'
        DISMISSED = 'dismissed', 'رد شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_abnormalities', verbose_name='شرکت')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.CASCADE, related_name='abnormalities', verbose_name='کارمند')
    abnormality_type = models.CharField(max_length=30, choices=AbnormalityType.choices, verbose_name='نوع رفتار غیرعادی')
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM, verbose_name='شدت')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNRESOLVED, verbose_name='وضعیت')
    detected_at = models.DateTimeField(verbose_name='زمان شناسایی')
    start_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان شروع')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان پایان')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    image_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر')
    video_url = models.URLField(null=True, blank=True, verbose_name='لینک ویدیو')
    camera = models.ForeignKey(Camera, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='employee_abnormalities', verbose_name='دوربین')
    reviewed_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviewed_abnormalities', verbose_name='بررسی کننده')
    review_notes = models.TextField(null=True, blank=True, verbose_name='یادداشت بررسی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "رفتار غیرعادی کارمند"
        verbose_name_plural = "رفتارهای غیرعادی کارمندان"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'severity', 'status']),
            models.Index(fields=['employee', '-detected_at']),
            models.Index(fields=['abnormality_type', '-detected_at']),
            models.Index(fields=['status', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_abnormality_type_display()} - {self.detected_at}"


class AbnormalitySummary(models.Model):
    """خلاصه رفتارهای غیرعادی - برای Abnormalities Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormality_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_abnormalities = models.IntegerField(default=0, verbose_name='تعداد کل رفتارهای غیرعادی')
    employees_involved = models.IntegerField(default=0, verbose_name='تعداد کارمندان درگیر')
    unauthorized_entry_count = models.IntegerField(default=0, verbose_name='تعداد ورود غیرمجاز')
    missing_clock_in_count = models.IntegerField(default=0, verbose_name='تعداد عدم ثبت ورود')
    early_exit_count = models.IntegerField(default=0, verbose_name='تعداد خروج زودتر')
    extended_idle_time_count = models.IntegerField(default=0, verbose_name='تعداد زمان بیکاری طولانی')
    long_breaks_count = models.IntegerField(default=0, verbose_name='تعداد استراحت‌های طولانی')
    smoking_count = models.IntegerField(default=0, verbose_name='تعداد سیگار کشیدن')
    high_severity_count = models.IntegerField(default=0, verbose_name='تعداد شدت بالا')
    medium_severity_count = models.IntegerField(default=0, verbose_name='تعداد شدت متوسط')
    low_severity_count = models.IntegerField(default=0, verbose_name='تعداد شدت کم')
    unresolved_count = models.IntegerField(default=0, verbose_name='تعداد حل نشده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه رفتارهای غیرعادی"
        verbose_name_plural = "خلاصه رفتارهای غیرعادی"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.total_abnormalities} abnormalities"


class NVR(models.Model):
    """مدل NVR (Network Video Recorder) - برای مدیریت NVRها (Username & Password یا RTSP Link)"""
    class Status(models.TextChoices):
        ENABLED = 'enabled', 'فعال'
        DISABLED = 'disabled', 'غیرفعال'
        MAINTENANCE = 'maintenance', 'در حال تعمیر'
        OFFLINE = 'offline', 'آفلاین'

    class ConnectionMethod(models.TextChoices):
        USERNAME_PASSWORD = 'username_password', 'Username & Password'
        RTSP_LINK = 'rtsp_link', 'RTSP Link'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='nvrs', verbose_name='شرکت')
    name = models.CharField(max_length=200, verbose_name='نام NVR', help_text='مثال: Main Building NVR')
    model = models.CharField(max_length=200, verbose_name='مدل NVR', help_text='مثال: DS-7616NI-K2')
    connection_method = models.CharField(max_length=20, choices=ConnectionMethod.choices, default=ConnectionMethod.USERNAME_PASSWORD, verbose_name='روش اتصال')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP', help_text='مثال: 192.168.1.100')
    port = models.IntegerField(default=8000, null=True, blank=True, verbose_name='پورت', help_text='مثال: 554')
    username = models.CharField(max_length=100, null=True, blank=True, verbose_name='نام کاربری', help_text='Admin username')
    password = models.CharField(max_length=100, null=True, blank=True, verbose_name='رمز عبور', help_text='Admin password')
    rtsp_url = models.URLField(null=True, blank=True, verbose_name='لینک RTSP', help_text='مثال: rtsp://...')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ENABLED, verbose_name='وضعیت')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='موقعیت')
    total_channels = models.IntegerField(default=16, verbose_name='تعداد کانال', help_text='مثال: 16')
    connected_cameras_count = models.IntegerField(default=0, verbose_name='تعداد دوربین‌های متصل')
    firmware_version = models.CharField(max_length=50, null=True, blank=True, verbose_name='نسخه Firmware')
    serial_number = models.CharField(max_length=100, null=True, blank=True, verbose_name='شماره سریال')
    last_seen = models.DateTimeField(null=True, blank=True, verbose_name='آخرین مشاهده')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "NVR"
        verbose_name_plural = "NVRها"
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['model']),
        ]

    def __str__(self):
        return f"{self.name} ({self.model})"

    @property
    def is_active(self):
        """بررسی اینکه آیا NVR فعال است یا نه"""
        return self.status == self.Status.ENABLED

