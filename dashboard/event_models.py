"""
مدل‌های مربوط به رویدادها
"""
from django.db import models
from organization.models import Company, Employee


class Event(models.Model):
    """مدل رویداد - برای Events List و Event Details"""
    class EventType(models.TextChoices):
        MEETING = 'meeting', 'جلسه'
        TRAINING = 'training', 'آموزش'
        HOLIDAY = 'holiday', 'تعطیل'
        EMERGENCY = 'emergency', 'اضطراری'
        MAINTENANCE = 'maintenance', 'تعمیرات'
        CELEBRATION = 'celebration', 'جشن'
        UNAUTHORIZED_AREA = 'unauthorized_area', 'منطقه غیرمجاز'
        MASK_MISSING = 'mask_missing', 'عدم وجود ماسک'
        NO_MASK_DETECTED = 'no_mask_detected', 'عدم تشخیص ماسک'
        ABNORMAL_BEHAVIOR = 'abnormal_behavior', 'رفتار غیرعادی'
        SECURITY_ALERT = 'security_alert', 'هشدار امنیتی'
        OTHER = 'other', 'سایر'

    class Status(models.TextChoices):
        UPCOMING = 'upcoming', 'آینده'
        ONGOING = 'ongoing', 'در حال انجام'
        COMPLETED = 'completed', 'تکمیل شده'
        CANCELLED = 'cancelled', 'لغو شده'
        RESOLVED = 'resolved', 'حل شده'
        PENDING = 'pending', 'در انتظار'
        IN_REVIEW = 'in_review', 'در حال بررسی'

    class Severity(models.TextChoices):
        INFO = 'info', 'اطلاعات'
        WARNING = 'warning', 'هشدار'
        CRITICAL = 'critical', 'بحرانی'
        LOW = 'low', 'کم'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='events', verbose_name='شرکت')
    title = models.CharField(max_length=200, verbose_name='عنوان')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    event_type = models.CharField(max_length=30, choices=EventType.choices, default=EventType.OTHER, verbose_name='نوع رویداد')
    start_date = models.DateTimeField(verbose_name='تاریخ شروع')
    end_date = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ پایان')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='وضعیت')
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.INFO, verbose_name='شدت')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='events', verbose_name='دوربین')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='events', verbose_name='کارمند')
    video_url = models.URLField(null=True, blank=True, verbose_name='لینک ویدیو')
    thumbnail_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر کوچک')
    image_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر')
    attendees = models.ManyToManyField('dashboard.Employee', related_name='attended_events', blank=True, verbose_name='شرکت‌کنندگان')
    created_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, 
                                  related_name='created_events', verbose_name='ایجاد کننده')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان حل')
    resolved_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='resolved_events', verbose_name='حل کننده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "رویداد"
        verbose_name_plural = "رویدادها"
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['company', 'start_date']),
            models.Index(fields=['event_type', 'status']),
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['camera', '-start_date']),
            models.Index(fields=['employee', '-start_date']),
        ]

    def __str__(self):
        return f"{self.title} - {self.start_date}"


class ExceptionRequest(models.Model):
    """مدل درخواست استثنا و تأیید"""
    class ExceptionType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'ورود دیرتر'
        EARLY_LEAVE = 'early_leave', 'خروج زودتر'
        ABSENCE = 'absence', 'غیبت'
        OVERTIME = 'overtime', 'اضافه کاری'
        LEAVE = 'leave', 'مرخصی'
        VACATION = 'vacation', 'تعطیلات'
        OTHER = 'other', 'سایر'

    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        APPROVED = 'approved', 'تأیید شده'
        REJECTED = 'rejected', 'رد شده'
        CANCELLED = 'cancelled', 'لغو شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='exception_requests', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='exception_requests', verbose_name='کارمند')
    exception_type = models.CharField(max_length=20, choices=ExceptionType.choices, verbose_name='نوع استثنا')
    request_date = models.DateField(verbose_name='تاریخ درخواست')
    start_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان شروع')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان پایان')
    reason = models.TextField(verbose_name='دلیل')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='وضعیت')
    requested_by = models.ForeignKey('CompanyUser', on_delete=models.SET_NULL, null=True,
                                   related_name='requested_exceptions', verbose_name='درخواست کننده')
    approved_by = models.ForeignKey('CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='approved_exceptions', verbose_name='تأیید کننده')
    approval_notes = models.TextField(null=True, blank=True, verbose_name='یادداشت تأیید')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "درخواست استثنا"
        verbose_name_plural = "درخواست‌های استثنا"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['employee', 'request_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_exception_type_display()} - {self.request_date}"


class EventAssignment(models.Model):
    """تخصیص رویداد - برای Assign کردن رویدادها به دپارتمان‌ها"""
    class AssignmentType(models.TextChoices):
        SECURITY = 'security', 'امنیت'
        HR = 'hr', 'منابع انسانی'
        MANAGER = 'manager', 'مدیر'
        SUPERVISOR = 'supervisor', 'ناظر'
        IT = 'it', 'فناوری اطلاعات'
        MAINTENANCE = 'maintenance', 'تعمیرات'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_assignments', verbose_name='شرکت')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='assignments', verbose_name='رویداد')
    assignment_type = models.CharField(max_length=30, choices=AssignmentType.choices, verbose_name='نوع تخصیص')
    assigned_to = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='assigned_events', verbose_name='تخصیص داده شده به')
    assigned_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True,
                                   related_name='assigned_events_by', verbose_name='تخصیص دهنده')
    assigned_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان تخصیص')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تخصیص رویداد"
        verbose_name_plural = "تخصیص رویدادها"
        ordering = ['-assigned_at']
        indexes = [
            models.Index(fields=['company', 'event', 'is_active']),
            models.Index(fields=['assignment_type', '-assigned_at']),
        ]

    def __str__(self):
        return f"{self.event.title} - {self.get_assignment_type_display()} - {self.assigned_at}"


class EventNote(models.Model):
    """یادداشت رویداد - برای Add Note در Event Details"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_notes', verbose_name='شرکت')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='notes', verbose_name='رویداد')
    note_text = models.TextField(verbose_name='متن یادداشت')
    created_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True,
                                  related_name='event_notes', verbose_name='ایجاد کننده')
    is_internal = models.BooleanField(default=False, verbose_name='داخلی')  # برای یادداشت‌های داخلی
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "یادداشت رویداد"
        verbose_name_plural = "یادداشت‌های رویداد"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'event', '-created_at']),
            models.Index(fields=['created_by', '-created_at']),
        ]

    def __str__(self):
        return f"{self.event.title} - {self.note_text[:50]} - {self.created_at}"


class EventFilter(models.Model):
    """فیلترهای رویداد - برای Events List"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_filters', verbose_name='شرکت')
    filter_name = models.CharField(max_length=100, verbose_name='نام فیلتر')
    event_type = models.CharField(max_length=30, null=True, blank=True, verbose_name='نوع رویداد')
    status = models.CharField(max_length=20, null=True, blank=True, verbose_name='وضعیت')
    severity = models.CharField(max_length=20, null=True, blank=True, verbose_name='شدت')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='event_filters', verbose_name='دوربین')
    date_from = models.DateField(null=True, blank=True, verbose_name='از تاریخ')
    date_to = models.DateField(null=True, blank=True, verbose_name='تا تاریخ')
    sort_by = models.CharField(max_length=50, default='newest', verbose_name='مرتب‌سازی بر اساس')
    is_saved = models.BooleanField(default=False, verbose_name='ذخیره شده')
    created_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True,
                                  related_name='saved_event_filters', verbose_name='ایجاد کننده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر رویداد"
        verbose_name_plural = "فیلترهای رویداد"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'is_saved']),
        ]

    def __str__(self):
        return f"{self.filter_name} - {self.company.name}"

