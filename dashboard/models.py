from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class DashboardSettings(models.Model):
    """تنظیمات کلی داشبورد"""
    site_name = models.CharField(max_length=200, verbose_name='نام سایت', default='iDOM')
    site_logo = models.ImageField(upload_to='settings/', null=True, blank=True, verbose_name='لوگو سایت')
    site_favicon = models.ImageField(upload_to='settings/', null=True, blank=True, verbose_name='فاوآیکون')
    maintenance_mode = models.BooleanField(default=False, verbose_name='حالت تعمیرات')
    maintenance_message = models.TextField(null=True, blank=True, verbose_name='پیام تعمیرات')
    contact_email = models.EmailField(verbose_name='ایمیل تماس', null=True, blank=True)
    contact_phone = models.CharField(max_length=20, verbose_name='شماره تماس', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        app_label = 'dashboard'
        verbose_name = "تنظیمات داشبورد"
        verbose_name_plural = "تنظیمات داشبورد"

    def __str__(self):
        return f"تنظیمات - {self.site_name}"

    def save(self, *args, **kwargs):
        # فقط یک رکورد تنظیمات وجود داشته باشد
        if not self.pk and DashboardSettings.objects.exists():
            return
        super().save(*args, **kwargs)


class Notification(models.Model):
    """سیستم اعلان‌ها برای داشبورد"""
    class NotificationType(models.TextChoices):
        INFO = 'info', 'اطلاعات'
        SUCCESS = 'success', 'موفقیت'
        WARNING = 'warning', 'هشدار'
        ERROR = 'error', 'خطا'
        NEW_REQUEST = 'new_request', 'درخواست جدید'
        NEW_CONTACT = 'new_contact', 'تماس جدید'
        NEW_ARTICLE = 'new_article', 'مقاله جدید'
        NEW_EMPLOYEE = 'new_employee', 'کارمند جدید'
        NEW_ATTENDANCE = 'new_attendance', 'حضور جدید'
        ATTENDANCE_ALERT = 'attendance_alert', 'هشدار حضور'
        SYSTEM_UPDATE = 'system_update', 'به‌روزرسانی سیستم'

    class ActionType(models.TextChoices):
        ADDED = 'added', 'اضافه شد'
        UPDATED = 'updated', 'بروزرسانی شد'
        DELETED = 'deleted', 'حذف شد'
        APPROVED = 'approved', 'تأیید شد'
        REJECTED = 'rejected', 'رد شد'
        REMINDER = 'reminder', 'یادآوری'
        ALERT = 'alert', 'هشدار'

    company = models.ForeignKey('dashboard.Company', on_delete=models.CASCADE, related_name='notifications',
                               null=True, blank=True, verbose_name='شرکت')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', 
                            null=True, blank=True, verbose_name='کاربر')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='authored_notifications', verbose_name='نویسنده')
    title = models.CharField(max_length=200, verbose_name='عنوان', null=True, blank=True)
    message = models.TextField(verbose_name='پیام')
    notification_type = models.CharField(max_length=30, choices=NotificationType.choices, 
                                        default=NotificationType.INFO, verbose_name='نوع اعلان')
    action_type = models.CharField(max_length=20, choices=ActionType.choices, null=True, blank=True,
                                  verbose_name='نوع عملیات')
    action_object_type = models.CharField(max_length=100, null=True, blank=True, verbose_name='نوع شیء')  # مثل 'Employee', 'Attendance'
    action_object_id = models.IntegerField(null=True, blank=True, verbose_name='آیدی شیء')
    avatar_text = models.CharField(max_length=2, null=True, blank=True, verbose_name='متن آواتار')  # مثل 'A'
    avatar_color = models.CharField(max_length=20, null=True, blank=True, verbose_name='رنگ آواتار')  # مثل 'yellow', 'green', 'blue'
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')
    link = models.URLField(null=True, blank=True, verbose_name='لینک مرتبط')
    metadata = models.JSONField(default=dict, null=True, blank=True, verbose_name='اطلاعات اضافی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "اعلان"
        verbose_name_plural = "اعلان‌ها"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', '-created_at']),
            models.Index(fields=['user', 'is_read', '-created_at']),
            models.Index(fields=['notification_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.message[:50]} - {self.get_notification_type_display()}"

    @property
    def time_ago(self):
        """محاسبه زمان گذشته از ایجاد اعلان"""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - self.created_at
        
        if diff < timedelta(minutes=1):
            return "همین الان"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f"{minutes} دقیقه پیش"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"{hours} ساعت پیش"
        else:
            days = diff.days
            return f"{days} روز پیش"


class ActivityLog(models.Model):
    """لاگ فعالیت‌های کاربران در داشبورد"""
    class ActionType(models.TextChoices):
        CREATE = 'create', 'ایجاد'
        UPDATE = 'update', 'بروزرسانی'
        DELETE = 'delete', 'حذف'
        VIEW = 'view', 'مشاهده'
        LOGIN = 'login', 'ورود'
        LOGOUT = 'logout', 'خروج'
        EXPORT = 'export', 'خروجی'
        IMPORT = 'import', 'ورودی'

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activity_logs', 
                            verbose_name='کاربر')
    action_type = models.CharField(max_length=20, choices=ActionType.choices, verbose_name='نوع عملیات')
    model_name = models.CharField(max_length=100, verbose_name='نام مدل')
    object_id = models.IntegerField(null=True, blank=True, verbose_name='آیدی شیء')
    object_repr = models.CharField(max_length=200, null=True, blank=True, verbose_name='نمایش شیء')
    description = models.TextField(verbose_name='توضیحات')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP')
    user_agent = models.TextField(null=True, blank=True, verbose_name='User Agent')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "لاگ فعالیت"
        verbose_name_plural = "لاگ فعالیت‌ها"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['action_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.user.username if self.user else 'Unknown'} - {self.get_action_type_display()} - {self.model_name}"


class DashboardStatistics(models.Model):
    """آمار و اطلاعات داشبورد"""
    total_articles = models.IntegerField(default=0, verbose_name='تعداد کل مقالات')
    total_samples = models.IntegerField(default=0, verbose_name='تعداد کل نمونه کارها')
    total_plans = models.IntegerField(default=0, verbose_name='تعداد کل پلن‌ها')
    total_requests = models.IntegerField(default=0, verbose_name='تعداد کل درخواست‌ها')
    total_contacts = models.IntegerField(default=0, verbose_name='تعداد کل تماس‌ها')
    total_team_members = models.IntegerField(default=0, verbose_name='تعداد کل اعضای تیم')
    pending_requests = models.IntegerField(default=0, verbose_name='درخواست‌های در انتظار')
    pending_contacts = models.IntegerField(default=0, verbose_name='تماس‌های در انتظار')
    last_updated = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')

    class Meta:
        verbose_name = "آمار داشبورد"
        verbose_name_plural = "آمار داشبورد"

    def __str__(self):
        return f"آمار - {self.last_updated.strftime('%Y-%m-%d %H:%M')}"

    def update_statistics(self):
        """بروزرسانی خودکار آمار"""
        from home.models import Article, Sample, Plane, PlaneRequest, ContactUs, TeamMember
        
        self.total_articles = Article.objects.count()
        self.total_samples = Sample.objects.count()
        self.total_plans = Plane.objects.count()
        self.total_requests = PlaneRequest.objects.count()
        self.total_contacts = ContactUs.objects.count()
        self.total_team_members = TeamMember.objects.count()
        # می‌توانید منطق pending را بر اساس نیاز اضافه کنید
        self.save()


class DashboardWidget(models.Model):
    """ویجت‌های قابل تنظیم داشبورد"""
    class WidgetType(models.TextChoices):
        STATS = 'stats', 'آمار'
        CHART = 'chart', 'نمودار'
        TABLE = 'table', 'جدول'
        LIST = 'list', 'لیست'
        CALENDAR = 'calendar', 'تقویم'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dashboard_widgets', 
                            null=True, blank=True, verbose_name='کاربر')
    title = models.CharField(max_length=200, verbose_name='عنوان')
    widget_type = models.CharField(max_length=20, choices=WidgetType.choices, verbose_name='نوع ویجت')
    position = models.IntegerField(default=0, verbose_name='موقعیت')
    is_visible = models.BooleanField(default=True, verbose_name='قابل مشاهده')
    config = models.JSONField(default=dict, verbose_name='تنظیمات')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ویجت داشبورد"
        verbose_name_plural = "ویجت‌های داشبورد"
        ordering = ['position', 'created_at']

    def __str__(self):
        return f"{self.title} - {self.get_widget_type_display()}"


class UserProfile(models.Model):
    """پروفایل کاربر برای داشبورد"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='کاربر')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='آواتار')
    phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن')
    bio = models.TextField(null=True, blank=True, verbose_name='بیوگرافی')
    language = models.CharField(max_length=10, default='fa', verbose_name='زبان')
    theme = models.CharField(max_length=20, default='light', verbose_name='تم')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "پروفایل کاربر"
        verbose_name_plural = "پروفایل‌های کاربران"

    def __str__(self):
        return f"پروفایل {self.user.username}"


# Import مدل‌های Multi-tenant و Dashboard
from organization.models import Company, CompanyOwner, CompanyUser, Employee, Team, Site
from .employee_models import (
    Attendance, PerformanceMetrics, TimeAttendanceSummary,
    EmployeeCategory, TenureGroup, DepartmentActivity, CheckInPattern,
    AbsenceReason, AbsenceTimeline, EmployeeDocument, EmployeeFamily,
    EmployeeEducation, EmployeeExperience, EmployeeLanguage, EmployeePhoto, EmployeeEmergencyContact,
    EmployeeDetails
)
from .camera_models import (
    Camera, AbnormalBehavior, AbnormalBehaviorSummary,
    EmployeeAbnormality, AbnormalitySummary, NVR
)
from .event_models import Event, ExceptionRequest, EventAssignment, EventNote, EventFilter
from .analytics_models import (
    DetectionLog, TeamAttendanceComparison,
    SiteAttendanceComparison, AttendanceBehaviorHeatmap, DailyAttendanceSummary,
    ShiftCompliance, AttendanceTrend, WeeklyTrend, ClockInFunnel
)
from .search_models import SearchTag, SearchHistory, SavedSearch
from .export_models import ExportLog
from .liveness_models import LivenessVerification, LivenessSummary, LocationLivenessRate
from .shift_models import ActiveShift, ShiftTiming, RoleDistribution, AttendanceHealthTrend
from .camera_status_models import CameraStatus, CameraIssue, SiteCameraDistribution, CameraConnectionSummary
from .error_models import DetectedError, ErrorFrequency, ErrorTrend, ErrorSummary
from .late_arrival_models import LateArrival, LateArrivalReason, LateArrivalSummary, DepartmentLateArrival
from .photo_models import PhotoApproval, PhotoApprovalSummary
from .camera_settings_models import CameraSettings, VideoSettings, CameraPreset
from .ai_assistant_models import (
    ChatCategory, ChatMessage, ChatHistory, SafetyReport,
    AIConversation, AIQuery
)
from .live_map_models import (
    Map, MapArea, MapCamera, MapPerson, MapFilter,
    MapViewSettings, MapLayer
)
from .approval_models import (
    ApprovalCategory, ImageApproval, UnknownRemain,
    ImageFilter, AppearanceFilter, ClothingFilter, AccessoriesFilter
)
from .report_models import (
    ReportCategory, Report, ReportFilter, ReportExecution,
    ReportTemplate, ReportSchedule
)
from .rule_models import (
    Rule, RuleCondition, RuleTarget, RuleSafetyItem,
    RuleAlertChannel, RuleMessageTemplate, RuleTrigger, RuleExecution,
    RuleCamera, RuleEventType
)
from .configuration_models import (
    VisionCapabilityCategory, VisionCapability,
    CameraConfiguration, ReportingPreferences
)
from .user_master_models import (
    RoleMaster, UserMaster, UserPermission, UserConfiguration,
    Reminder, Constant, UserDefinedField, Module, RoleModule
)
from .resources_models import (
    ResourceCategory, ResourceArticle, ResourceFAQ, ResourceSearchLog
)
from .support_models import (
    SupportTicketCategory, SupportTicket, SupportTicketMessage,
    SupportTicketAttachment, SupportTicketActivity
)

