"""
مدل‌های مربوط به AI Camera Assistant و Chat History
"""
from django.db import models
from organization.models import Company


class ChatCategory(models.Model):
    """دسته‌بندی‌های چت - برای Chat History"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='chat_categories', verbose_name='شرکت')
    name = models.CharField(max_length=200, verbose_name='نام دسته')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته‌بندی چت"
        verbose_name_plural = "دسته‌بندی‌های چت"
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class ChatMessage(models.Model):
    """مدل پیام‌های چت - برای AI Camera Assistant"""
    class MessageType(models.TextChoices):
        USER = 'user', 'کاربر'
        ASSISTANT = 'assistant', 'دستیار'
        SYSTEM = 'system', 'سیستم'

    class MessageStatus(models.TextChoices):
        SENT = 'sent', 'ارسال شده'
        RECEIVED = 'received', 'دریافت شده'
        PENDING = 'pending', 'در انتظار'
        PROCESSING = 'processing', 'در حال پردازش'
        ERROR = 'error', 'خطا'

    class InputMethod(models.TextChoices):
        TEXT = 'text', 'متن'
        VOICE = 'voice', 'صوتی'
        FILE = 'file', 'فایل'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='chat_messages', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='chat_messages', verbose_name='کاربر')
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages', verbose_name='دسته‌بندی')
    message_type = models.CharField(max_length=20, choices=MessageType.choices, default=MessageType.USER, verbose_name='نوع پیام')
    status = models.CharField(max_length=20, choices=MessageStatus.choices, default=MessageStatus.SENT, verbose_name='وضعیت')
    input_method = models.CharField(max_length=20, choices=InputMethod.choices, default=InputMethod.TEXT, verbose_name='روش ورودی')
    query_text = models.TextField(verbose_name='متن پرسش')
    response_text = models.TextField(null=True, blank=True, verbose_name='متن پاسخ')
    is_voice_message = models.BooleanField(default=False, verbose_name='پیام صوتی')
    voice_file = models.FileField(upload_to='chat/voice/', null=True, blank=True, verbose_name='فایل صوتی')
    waveform_data = models.JSONField(null=True, blank=True, verbose_name='داده‌های Waveform')
    attachments = models.JSONField(null=True, blank=True, verbose_name='فایل‌های ضمیمه')
    metadata = models.JSONField(null=True, blank=True, verbose_name='اطلاعات اضافی')
    processing_time = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='زمان پردازش (ثانیه)')
    tokens_used = models.IntegerField(null=True, blank=True, verbose_name='تعداد Token استفاده شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "پیام چت"
        verbose_name_plural = "پیام‌های چت"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'message_type']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_message_type_display()} - {self.user.user.username if self.user else 'N/A'} - {self.created_at}"


class ChatHistory(models.Model):
    """تاریخچه چت - برای Chat History"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='chat_histories', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='chat_histories', verbose_name='کاربر')
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='histories', verbose_name='دسته‌بندی')
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name='عنوان')
    summary = models.TextField(null=True, blank=True, verbose_name='خلاصه')
    message_count = models.IntegerField(default=0, verbose_name='تعداد پیام‌ها')
    last_message_at = models.DateTimeField(null=True, blank=True, verbose_name='آخرین پیام')
    is_pinned = models.BooleanField(default=False, verbose_name='پین شده')
    is_archived = models.BooleanField(default=False, verbose_name='بایگانی شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تاریخچه چت"
        verbose_name_plural = "تاریخچه چت‌ها"
        ordering = ['-last_message_at', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'is_archived']),
            models.Index(fields=['is_pinned', '-last_message_at']),
        ]

    def __str__(self):
        return f"{self.title or 'بدون عنوان'} - {self.user.user.username if self.user else 'N/A'}"


class SafetyReport(models.Model):
    """گزارش امنیتی - برای Safety Reports در AI Assistant"""
    class ReportType(models.TextChoices):
        DAILY = 'daily', 'روزانه'
        WEEKLY = 'weekly', 'هفتگی'
        MONTHLY = 'monthly', 'ماهانه'
        CUSTOM = 'custom', 'سفارشی'

    class ReportStatus(models.TextChoices):
        GENERATING = 'generating', 'در حال تولید'
        COMPLETED = 'completed', 'تکمیل شده'
        FAILED = 'failed', 'ناموفق'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='safety_reports', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='requested_safety_reports', verbose_name='درخواست کننده')
    report_type = models.CharField(max_length=20, choices=ReportType.choices, default=ReportType.DAILY, verbose_name='نوع گزارش')
    report_date = models.DateField(verbose_name='تاریخ گزارش')
    title = models.CharField(max_length=200, verbose_name='عنوان گزارش')
    summary = models.TextField(verbose_name='خلاصه گزارش')
    detailed_breakdown = models.JSONField(null=True, blank=True, verbose_name='جزئیات تفکیک شده')
    total_events = models.IntegerField(default=0, verbose_name='تعداد کل رویدادها')
    employees_without_safety_glasses = models.IntegerField(default=0, verbose_name='کارمندان بدون عینک ایمنی')
    unauthorized_entries = models.IntegerField(default=0, verbose_name='ورودهای غیرمجاز')
    unusual_movements = models.IntegerField(default=0, verbose_name='حرکات غیرعادی')
    emergency_alerts = models.IntegerField(default=0, verbose_name='هشدارهای اضطراری')
    report_file = models.FileField(upload_to='reports/safety/', null=True, blank=True, verbose_name='فایل گزارش')
    status = models.CharField(max_length=20, choices=ReportStatus.choices, default=ReportStatus.GENERATING, verbose_name='وضعیت')
    generated_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان تولید')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "گزارش امنیتی"
        verbose_name_plural = "گزارش‌های امنیتی"
        ordering = ['-report_date', '-created_at']
        indexes = [
            models.Index(fields=['company', 'report_date']),
            models.Index(fields=['report_type', 'status']),
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.report_date}"


class AIConversation(models.Model):
    """مکالمه AI - برای مدیریت مکالمات کامل با AI Assistant"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='ai_conversations', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='ai_conversations', verbose_name='کاربر')
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name='عنوان مکالمه')
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversations', verbose_name='دسته‌بندی')
    context = models.JSONField(null=True, blank=True, verbose_name='متن مکالمه')
    total_messages = models.IntegerField(default=0, verbose_name='تعداد کل پیام‌ها')
    total_tokens = models.IntegerField(default=0, verbose_name='تعداد کل Token')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    last_activity_at = models.DateTimeField(null=True, blank=True, verbose_name='آخرین فعالیت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "مکالمه AI"
        verbose_name_plural = "مکالمات AI"
        ordering = ['-last_activity_at', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['last_activity_at']),
        ]

    def __str__(self):
        return f"{self.title or 'مکالمه بدون عنوان'} - {self.user.user.username if self.user else 'N/A'}"


class AIQuery(models.Model):
    """پرسش‌های AI - برای ذخیره پرسش‌های کاربران"""
    class QueryType(models.TextChoices):
        EMPLOYEE_LOCATION = 'employee_location', 'موقعیت کارمند'
        SAFETY_REPORT = 'safety_report', 'گزارش امنیتی'
        LATE_ARRIVAL = 'late_arrival', 'تأخیر در ورود'
        CAMERA_ACTIVITY = 'camera_activity', 'فعالیت دوربین'
        EVENT_QUERY = 'event_query', 'پرسش رویداد'
        GENERAL = 'general', 'عمومی'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='ai_queries', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='ai_queries', verbose_name='کاربر')
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='queries', null=True, blank=True, verbose_name='مکالمه')
    query_type = models.CharField(max_length=30, choices=QueryType.choices, default=QueryType.GENERAL, verbose_name='نوع پرسش')
    query_text = models.TextField(verbose_name='متن پرسش')
    response_text = models.TextField(null=True, blank=True, verbose_name='متن پاسخ')
    is_voice_query = models.BooleanField(default=False, verbose_name='پرسش صوتی')
    entities_extracted = models.JSONField(null=True, blank=True, verbose_name='موجودیت‌های استخراج شده')
    intent = models.CharField(max_length=100, null=True, blank=True, verbose_name='نیت')
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='امتیاز اطمینان')
    processing_time = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='زمان پردازش (ثانیه)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "پرسش AI"
        verbose_name_plural = "پرسش‌های AI"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['query_type', 'intent']),
            models.Index(fields=['conversation', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_query_type_display()} - {self.query_text[:50]}..."

