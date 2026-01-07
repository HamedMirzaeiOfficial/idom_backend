from django.contrib import admin
from .models import (
    DashboardSettings,
    Notification,
    ActivityLog,
    DashboardStatistics,
    DashboardWidget,
    UserProfile
)
from organization.models import Company, CompanyOwner, CompanyUser, Employee, Team, Site
from .camera_models import Camera, AbnormalBehavior, AbnormalBehaviorSummary, NVR, NVR
from .event_models import Event, ExceptionRequest


@admin.register(DashboardSettings)
class DashboardSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'maintenance_mode', 'contact_email', 'updated_at']
    list_filter = ['maintenance_mode', 'created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['message', 'notification_type', 'action_type', 'company', 'user', 'author', 'is_read', 'created_at']
    list_filter = ['notification_type', 'action_type', 'is_read', 'company', 'created_at']
    search_fields = ['title', 'message', 'user__username', 'author__username']
    readonly_fields = ['created_at', 'time_ago']
    date_hierarchy = 'created_at'


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action_type', 'model_name', 'object_repr', 'created_at']
    list_filter = ['action_type', 'model_name', 'created_at']
    search_fields = ['user__username', 'model_name', 'object_repr', 'description']
    readonly_fields = ['user', 'action_type', 'model_name', 'object_id', 'object_repr', 
                      'description', 'ip_address', 'user_agent', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(DashboardStatistics)
class DashboardStatisticsAdmin(admin.ModelAdmin):
    list_display = ['total_articles', 'total_samples', 'total_plans', 'total_requests', 
                   'total_contacts', 'last_updated']
    readonly_fields = ['total_articles', 'total_samples', 'total_plans', 'total_requests',
                      'total_contacts', 'total_team_members', 'pending_requests', 
                      'pending_contacts', 'last_updated']


@admin.register(DashboardWidget)
class DashboardWidgetAdmin(admin.ModelAdmin):
    list_display = ['title', 'widget_type', 'user', 'position', 'is_visible', 'created_at']
    list_filter = ['widget_type', 'is_visible', 'created_at']
    search_fields = ['title']
    ordering = ['position', 'created_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'language', 'theme', 'created_at']
    list_filter = ['language', 'theme', 'created_at']
    search_fields = ['user__username', 'phone_number']
    readonly_fields = ['created_at', 'updated_at']


# Multi-tenant Models
@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'database_name', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug', 'database_name']
    readonly_fields = ['slug', 'database_name', 'created_at', 'updated_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CompanyOwner)
class CompanyOwnerAdmin(admin.ModelAdmin):
    list_display = ['company', 'user', 'created_at']
    search_fields = ['company__name', 'user__username']
    readonly_fields = ['created_at']


@admin.register(CompanyUser)
class CompanyUserAdmin(admin.ModelAdmin):
    list_display = ['company', 'user', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'company', 'created_at']
    search_fields = ['company__name', 'user__username']
    readonly_fields = ['created_at', 'updated_at']


# Employee Models
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_code', 'employee_doc_no', 'first_name', 'last_name', 'company', 'department', 'status', 'date_of_joining']
    list_filter = ['status', 'company', 'department', 'gender', 'marital_status', 'contract_type', 'date_of_joining']
    search_fields = ['employee_code', 'employee_doc_no', 'first_name', 'last_name', 'email', 'phone_number', 'national_id']
    readonly_fields = ['employee_code', 'created_at', 'updated_at']
    date_hierarchy = 'date_of_joining'
    fieldsets = (
        ('Employee Code', {
            'fields': ('employee_code', 'employee_doc_no')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone_number', 'national_id', 'gender', 
                      'date_of_birth', 'nationality', 'marital_status', 'religion', 'blood_group', 'visa_designation', 'photo')
        }),
        ('Job & Employment', {
            'fields': ('company', 'team', 'site', 'department', 'working_company', 'company_wps', 'designation',
                      'job_category', 'grade', 'division', 'reporting_to', 'reporting_manager', 'contract_type',
                      'employee_shift', 'working_location', 'project', 'pay_group', 'date_of_joining',
                      'training_months', 'probation_start_on', 'probation_months', 'confirmation_date', 'notice_period_months')
        }),
        ('Status & Notes', {
            'fields': ('status', 'address', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'attendance_date', 'check_in_time', 'check_out_time', 'status', 'total_work_hours']
    list_filter = ['status', 'company', 'attendance_date']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'attendance_date'


@admin.register(PerformanceMetrics)
class PerformanceMetricsAdmin(admin.ModelAdmin):
    list_display = ['employee', 'metric_date', 'avg_presence', 'avg_lateness', 'attendance_rate']
    list_filter = ['company', 'metric_date']
    search_fields = ['employee__first_name', 'employee__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'metric_date'


@admin.register(TimeAttendanceSummary)
class TimeAttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_employees', 'present_count', 'absent_count', 'attendance_rate']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Camera Models
@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ['name', 'camera_id', 'nvr', 'brand', 'channel_number', 'company', 'camera_type', 'status', 'location', 'is_recording', 'is_enabled']
    list_filter = ['status', 'camera_type', 'company', 'is_recording', 'is_enabled', 'nvr', 'brand']
    search_fields = ['name', 'camera_id', 'ip_address', 'location', 'brand', 'nvr__name']
    readonly_fields = ['created_at', 'updated_at', 'last_seen']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'nvr', 'name', 'camera_id', 'camera_type', 'brand', 'channel_number')
        }),
        ('اطلاعات شبکه', {
            'fields': ('ip_address', 'port', 'rtsp_url')
        }),
        ('موقعیت', {
            'fields': ('location', 'latitude', 'longitude')
        }),
        ('وضعیت', {
            'fields': ('status', 'is_recording', 'is_enabled', 'last_seen')
        }),
        ('یادداشت‌ها', {
            'fields': ('notes',)
        }),
    )


@admin.register(AbnormalBehavior)
class AbnormalBehaviorAdmin(admin.ModelAdmin):
    list_display = ['behavior_type', 'camera', 'employee', 'detected_at', 'severity', 'status']
    list_filter = ['behavior_type', 'severity', 'status', 'company', 'detected_at']
    search_fields = ['camera__name', 'employee__first_name', 'employee__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'detected_at'


@admin.register(AbnormalBehaviorSummary)
class AbnormalBehaviorSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'time_slot', 'total_count', 'unauthorized_entry_count', 'smoking_count', 'no_mask_count']
    list_filter = ['company', 'summary_date', 'time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


@admin.register(NVR)
class NVRAdmin(admin.ModelAdmin):
    list_display = ['name', 'model', 'connection_method', 'status', 'location', 'total_channels', 'connected_cameras_count', 'last_seen', 'created_at']
    list_filter = ['status', 'company', 'model', 'connection_method']
    search_fields = ['name', 'model', 'ip_address', 'serial_number', 'location', 'rtsp_url']
    readonly_fields = ['connected_cameras_count', 'last_seen', 'created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'name', 'model', 'status', 'location', 'connection_method')
        }),
        ('اتصال با Username & Password', {
            'fields': ('ip_address', 'port', 'username', 'password'),
            'classes': ('collapse',)
        }),
        ('اتصال با RTSP Link', {
            'fields': ('rtsp_url',),
            'classes': ('collapse',)
        }),
        ('مشخصات فنی', {
            'fields': ('total_channels', 'connected_cameras_count', 'firmware_version', 'serial_number')
        }),
        ('وضعیت', {
            'fields': ('last_seen', 'notes')
        }),
    )


# Event Models
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'event_type', 'severity', 'status', 'start_date', 'end_date', 'camera', 'employee']
    list_filter = ['event_type', 'status', 'severity', 'company', 'start_date']
    search_fields = ['title', 'description', 'location', 'employee__first_name', 'employee__last_name', 'camera__name']
    readonly_fields = ['created_at', 'updated_at', 'resolved_at']
    date_hierarchy = 'start_date'
    filter_horizontal = ['attendees']


@admin.register(ExceptionRequest)
class ExceptionRequestAdmin(admin.ModelAdmin):
    list_display = ['employee', 'exception_type', 'request_date', 'status', 'requested_by', 'approved_by']
    list_filter = ['exception_type', 'status', 'company', 'request_date']
    search_fields = ['employee__first_name', 'employee__last_name', 'reason']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'request_date'


# Analytics Models
from .analytics_models import (
    Team, Site, DetectionLog, TeamAttendanceComparison,
    SiteAttendanceComparison, AttendanceBehaviorHeatmap, DailyAttendanceSummary,
    ShiftCompliance, AttendanceTrend, WeeklyTrend, ClockInFunnel
)
from .search_models import SearchTag, SearchHistory, SavedSearch
from .export_models import ExportLog
from .liveness_models import LivenessVerification, LivenessSummary, LocationLivenessRate
from .employee_models import (
    EmployeeCategory, TenureGroup, DepartmentActivity, CheckInPattern, 
    AbsenceReason, AbsenceTimeline, EmployeeDocument, EmployeeFamily,
    EmployeeEducation, EmployeeExperience, EmployeePhoto
)
from .camera_models import EmployeeAbnormality, AbnormalitySummary, NVR
from .shift_models import ActiveShift, ShiftTiming, RoleDistribution, AttendanceHealthTrend
from .camera_status_models import CameraStatus, CameraIssue, SiteCameraDistribution, CameraConnectionSummary
from .error_models import DetectedError, ErrorFrequency, ErrorTrend, ErrorSummary
from .late_arrival_models import LateArrival, LateArrivalReason, LateArrivalSummary, DepartmentLateArrival
from .photo_models import PhotoApproval, PhotoApprovalSummary
from .event_models import EventAssignment, EventNote, EventFilter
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


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'company', 'manager', 'is_active', 'created_at']
    list_filter = ['is_active', 'company', 'created_at']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'company', 'is_active', 'created_at']
    list_filter = ['is_active', 'company', 'created_at']
    search_fields = ['name', 'code', 'address']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(DetectionLog)
class DetectionLogAdmin(admin.ModelAdmin):
    list_display = ['company', 'detection_time', 'detected_count', 'time_slot', 'site']
    list_filter = ['company', 'site', 'detection_time']
    search_fields = ['time_slot']
    readonly_fields = ['created_at']
    date_hierarchy = 'detection_time'


@admin.register(TeamAttendanceComparison)
class TeamAttendanceComparisonAdmin(admin.ModelAdmin):
    list_display = ['team', 'comparison_date', 'on_time_count', 'late_arrival_count', 'absent_count', 'total_employees']
    list_filter = ['company', 'team', 'comparison_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'comparison_date'


@admin.register(SiteAttendanceComparison)
class SiteAttendanceComparisonAdmin(admin.ModelAdmin):
    list_display = ['site', 'comparison_date', 'on_time_count', 'late_arrival_count', 'absent_count', 'total_employees']
    list_filter = ['company', 'site', 'comparison_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'comparison_date'


@admin.register(AttendanceBehaviorHeatmap)
class AttendanceBehaviorHeatmapAdmin(admin.ModelAdmin):
    list_display = ['company', 'behavior_type', 'date', 'day_of_week', 'time_slot', 'count', 'intensity_level']
    list_filter = ['behavior_type', 'company', 'date', 'day_of_week']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(DailyAttendanceSummary)
class DailyAttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_late_arrival', 'total_absence', 
                   'late_arrival_change', 'absence_change']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


@admin.register(ShiftCompliance)
class ShiftComplianceAdmin(admin.ModelAdmin):
    list_display = ['company', 'compliance_date', 'time_slot', 'late_arrival_count', 
                   'on_time_count', 'off_shift_count', 'total_count']
    list_filter = ['company', 'compliance_date', 'time_slot']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'compliance_date'


@admin.register(AttendanceTrend)
class AttendanceTrendAdmin(admin.ModelAdmin):
    list_display = ['company', 'trend_date', 'day_of_week', 'trend_type', 'count', 'hours']
    list_filter = ['trend_type', 'company', 'trend_date', 'day_of_week']
    search_fields = ['trend_type']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'trend_date'


@admin.register(WeeklyTrend)
class WeeklyTrendAdmin(admin.ModelAdmin):
    list_display = ['company', 'week_number', 'week_start_date', 'trend_type', 'value', 
                   'lateness_hours', 'overtime_hours']
    list_filter = ['trend_type', 'company', 'week_number']
    search_fields = ['week_number']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['week_number']


@admin.register(ClockInFunnel)
class ClockInFunnelAdmin(admin.ModelAdmin):
    list_display = ['company', 'funnel_date', 'clock_in_attempts', 'successful_clock_ins', 
                   'manual_approvals_required', 'success_rate', 'approval_rate']
    list_filter = ['company', 'funnel_date']
    readonly_fields = ['success_rate', 'approval_rate', 'created_at', 'updated_at']
    date_hierarchy = 'funnel_date'


# Search Models
@admin.register(SearchTag)
class SearchTagAdmin(admin.ModelAdmin):
    list_display = ['name', 'tag_type', 'company', 'hint_text', 'search_field', 'is_active', 'order']
    list_filter = ['tag_type', 'is_active', 'company']
    search_fields = ['name', 'hint_text', 'search_field']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['order', 'tag_type']


@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ['search_query', 'search_type', 'company', 'user', 'result_count', 'is_successful', 'created_at']
    list_filter = ['search_type', 'is_successful', 'company', 'tag', 'created_at']
    search_fields = ['search_query', 'user__user__username']
    readonly_fields = ['created_at', 'ip_address', 'user_agent']
    date_hierarchy = 'created_at'


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'user', 'is_shared', 'created_at', 'updated_at']
    list_filter = ['is_shared', 'company', 'created_at']
    search_fields = ['name', 'search_query', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


# Export Models
@admin.register(ExportLog)
class ExportLogAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'export_format', 'export_content', 'company', 'user', 'is_successful', 'created_at']
    list_filter = ['export_format', 'export_content', 'is_successful', 'company', 'created_at']
    search_fields = ['file_name', 'user__user__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


# Employee Detail Models
@admin.register(EmployeeCategory)
class EmployeeCategoryAdmin(admin.ModelAdmin):
    list_display = ['category_type', 'count', 'company', 'date']
    list_filter = ['category_type', 'company', 'date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(TenureGroup)
class TenureGroupAdmin(admin.ModelAdmin):
    list_display = ['tenure_type', 'count', 'company', 'date']
    list_filter = ['tenure_type', 'company', 'date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(DepartmentActivity)
class DepartmentActivityAdmin(admin.ModelAdmin):
    list_display = ['department', 'activity_count', 'change_vs_yesterday', 'change_percent', 'company', 'activity_date']
    list_filter = ['department', 'company', 'activity_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'activity_date'


@admin.register(CheckInPattern)
class CheckInPatternAdmin(admin.ModelAdmin):
    list_display = ['time_slot', 'check_in_count', 'is_peak_time', 'company', 'pattern_date']
    list_filter = ['is_peak_time', 'company', 'pattern_date']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'pattern_date'


@admin.register(AbsenceReason)
class AbsenceReasonAdmin(admin.ModelAdmin):
    list_display = ['reason_type', 'count', 'is_most_common', 'company', 'absence_date']
    list_filter = ['reason_type', 'is_most_common', 'company', 'absence_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'absence_date'


@admin.register(AbsenceTimeline)
class AbsenceTimelineAdmin(admin.ModelAdmin):
    list_display = ['time_slot', 'absence_count', 'company', 'timeline_date']
    list_filter = ['company', 'timeline_date']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'timeline_date'


# Liveness Models
@admin.register(LivenessVerification)
class LivenessVerificationAdmin(admin.ModelAdmin):
    list_display = ['employee', 'status', 'attempt_number', 'location', 'verification_time', 'company']
    list_filter = ['status', 'location', 'company', 'verification_time']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['created_at']
    date_hierarchy = 'verification_time'


@admin.register(LivenessSummary)
class LivenessSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_attempts', 'successful_attempts', 'success_rate', 'single_attempt_success_rate']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


@admin.register(LocationLivenessRate)
class LocationLivenessRateAdmin(admin.ModelAdmin):
    list_display = ['location', 'success_rate', 'total_attempts', 'successful_attempts', 'company', 'rate_date']
    list_filter = ['location', 'company', 'rate_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'rate_date'


# Employee Abnormality Models
@admin.register(EmployeeAbnormality)
class EmployeeAbnormalityAdmin(admin.ModelAdmin):
    list_display = ['employee', 'abnormality_type', 'severity', 'status', 'detected_at', 'company']
    list_filter = ['abnormality_type', 'severity', 'status', 'company', 'detected_at']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id', 'description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'detected_at'


@admin.register(AbnormalitySummary)
class AbnormalitySummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_abnormalities', 'employees_involved', 'high_severity_count', 'unresolved_count']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Shift Models
@admin.register(ActiveShift)
class ActiveShiftAdmin(admin.ModelAdmin):
    list_display = ['shift_name', 'shift_date', 'start_time', 'end_time', 'status', 'total_employees', 'shift_coverage', 'company']
    list_filter = ['status', 'company', 'shift_date']
    search_fields = ['shift_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'shift_date'


@admin.register(ShiftTiming)
class ShiftTimingAdmin(admin.ModelAdmin):
    list_display = ['shift', 'timing_type', 'count', 'company', 'timing_date']
    list_filter = ['timing_type', 'company', 'timing_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'timing_date'


@admin.register(RoleDistribution)
class RoleDistributionAdmin(admin.ModelAdmin):
    list_display = ['role_name', 'count', 'shift', 'company', 'distribution_date']
    list_filter = ['role_name', 'company', 'distribution_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'distribution_date'


@admin.register(AttendanceHealthTrend)
class AttendanceHealthTrendAdmin(admin.ModelAdmin):
    list_display = ['trend_type', 'rate_value', 'change_vs_yesterday', 'time_slot', 'company', 'trend_date']
    list_filter = ['trend_type', 'company', 'trend_date']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'trend_date'


# Camera Status Models
@admin.register(CameraStatus)
class CameraStatusAdmin(admin.ModelAdmin):
    list_display = ['camera', 'status_type', 'connection_stability', 'company', 'status_date']
    list_filter = ['status_type', 'company', 'status_date']
    search_fields = ['camera__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'status_date'


@admin.register(CameraIssue)
class CameraIssueAdmin(admin.ModelAdmin):
    list_display = ['camera', 'issue_type', 'status', 'detected_at', 'company']
    list_filter = ['issue_type', 'status', 'company', 'detected_at']
    search_fields = ['camera__name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'detected_at'


@admin.register(SiteCameraDistribution)
class SiteCameraDistributionAdmin(admin.ModelAdmin):
    list_display = ['site', 'building_name', 'camera_count', 'company', 'distribution_date']
    list_filter = ['site', 'company', 'distribution_date']
    search_fields = ['building_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'distribution_date'


@admin.register(CameraConnectionSummary)
class CameraConnectionSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_cameras', 'connected_cameras', 'online_count', 'offline_count', 'connection_stability']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Error Models
@admin.register(DetectedError)
class DetectedErrorAdmin(admin.ModelAdmin):
    list_display = ['error_type', 'severity', 'status', 'employee', 'camera', 'location', 'detected_at', 'company']
    list_filter = ['error_type', 'severity', 'status', 'company', 'detected_at']
    search_fields = ['employee__first_name', 'employee__last_name', 'camera__name', 'location', 'description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'detected_at'


@admin.register(ErrorFrequency)
class ErrorFrequencyAdmin(admin.ModelAdmin):
    list_display = ['error_type', 'error_count', 'time_slot', 'company', 'frequency_date']
    list_filter = ['error_type', 'company', 'frequency_date']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'frequency_date'


@admin.register(ErrorTrend)
class ErrorTrendAdmin(admin.ModelAdmin):
    list_display = ['trend_date', 'time_slot', 'error_count', 'change_vs_yesterday', 'company']
    list_filter = ['company', 'trend_date']
    search_fields = ['time_slot']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'trend_date'


@admin.register(ErrorSummary)
class ErrorSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_errors', 'critical_errors', 'resolved_errors', 'unresolved_errors', 'change_vs_yesterday']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Late Arrival Models
@admin.register(LateArrival)
class LateArrivalAdmin(admin.ModelAdmin):
    list_display = ['employee', 'arrival_date', 'scheduled_time', 'actual_time', 'delay_minutes', 'reason', 'company']
    list_filter = ['company', 'arrival_date', 'reason']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'arrival_date'


@admin.register(LateArrivalReason)
class LateArrivalReasonAdmin(admin.ModelAdmin):
    list_display = ['reason_type', 'count', 'change_vs_yesterday', 'company', 'reason_date']
    list_filter = ['reason_type', 'company', 'reason_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'reason_date'


@admin.register(LateArrivalSummary)
class LateArrivalSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'total_late_arrivals', 'average_delay_duration', 'most_frequent_count', 'highest_delay_minutes']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


@admin.register(DepartmentLateArrival)
class DepartmentLateArrivalAdmin(admin.ModelAdmin):
    list_display = ['department', 'late_people_count', 'company', 'summary_date']
    list_filter = ['department', 'company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Photo Models
@admin.register(PhotoApproval)
class PhotoApprovalAdmin(admin.ModelAdmin):
    list_display = ['employee', 'camera', 'source', 'status', 'captured_at', 'company']
    list_filter = ['status', 'company', 'camera', 'captured_at']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id', 'source', 'camera__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'captured_at'


@admin.register(PhotoApprovalSummary)
class PhotoApprovalSummaryAdmin(admin.ModelAdmin):
    list_display = ['company', 'summary_date', 'pending_count', 'approved_count', 'rejected_count', 'total_count']
    list_filter = ['company', 'summary_date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'summary_date'


# Event Management Models
@admin.register(EventAssignment)
class EventAssignmentAdmin(admin.ModelAdmin):
    list_display = ['event', 'assignment_type', 'assigned_to', 'assigned_by', 'is_active', 'assigned_at', 'company']
    list_filter = ['assignment_type', 'is_active', 'company', 'assigned_at']
    search_fields = ['event__title', 'assigned_to__user__username', 'assigned_by__user__username']
    readonly_fields = ['assigned_at', 'created_at', 'updated_at']
    date_hierarchy = 'assigned_at'


@admin.register(EventNote)
class EventNoteAdmin(admin.ModelAdmin):
    list_display = ['event', 'created_by', 'is_internal', 'created_at', 'company']
    list_filter = ['is_internal', 'company', 'created_at']
    search_fields = ['event__title', 'note_text', 'created_by__user__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


@admin.register(EventFilter)
class EventFilterAdmin(admin.ModelAdmin):
    list_display = ['filter_name', 'event_type', 'status', 'severity', 'is_saved', 'company', 'created_by']
    list_filter = ['event_type', 'status', 'severity', 'is_saved', 'company', 'created_at']
    search_fields = ['filter_name', 'location', 'camera__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'


# Camera Settings Models
@admin.register(CameraSettings)
class CameraSettingsAdmin(admin.ModelAdmin):
    list_display = ['camera', 'camera__nvr', 'camera__channel_number', 'camera__brand', 'resolution', 'frame_rate', 'quality', 'recording_enabled', 'is_default', 'company']
    list_filter = ['resolution', 'frame_rate', 'quality', 'is_default', 'recording_enabled', 'company', 'camera__nvr', 'camera__brand']
    search_fields = ['camera__name', 'camera__camera_id', 'camera__brand', 'camera__nvr__name']
    readonly_fields = ['created_at', 'updated_at', 'effective_resolution', 'effective_frame_rate']
    fieldsets = (
        ('اطلاعات اصلی (Camera Settings Modal)', {
            'fields': ('company', 'camera', 'is_default'),
            'description': 'Camera Name, Channel Number, Camera Type (Brand), Status از مدل Camera می‌آید'
        }),
        ('تنظیمات تصویر (Camera Settings Modal)', {
            'fields': ('resolution', 'custom_resolution_width', 'custom_resolution_height', 
                      'frame_rate', 'custom_frame_rate', 'effective_resolution', 'effective_frame_rate'),
            'description': 'Resolution: 1080p (1920*1080), Frame Rate: 30 FPS'
        }),
        ('کیفیت و Bitrate', {
            'fields': ('quality', 'bitrate')
        }),
        ('تنظیمات رنگ و نور', {
            'fields': ('brightness', 'contrast', 'saturation')
        }),
        ('ویژگی‌ها', {
            'fields': ('auto_focus', 'night_vision', 'motion_detection', 
                      'audio_enabled', 'recording_enabled')
        }),
    )


@admin.register(VideoSettings)
class VideoSettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'playback_quality', 'playback_speed', 'autoplay', 'default_volume', 'company']
    list_filter = ['playback_quality', 'playback_speed', 'autoplay', 'company']
    search_fields = ['user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user')
        }),
        ('تنظیمات پخش', {
            'fields': ('playback_quality', 'playback_speed', 'autoplay', 'loop', 'muted', 'default_volume')
        }),
        ('نمایش', {
            'fields': ('show_controls', 'show_timeline', 'enable_fullscreen', 'enable_picture_in_picture')
        }),
    )


@admin.register(CameraPreset)
class CameraPresetAdmin(admin.ModelAdmin):
    list_display = ['name', 'resolution', 'frame_rate', 'quality', 'is_default', 'is_shared', 'company', 'created_by']
    list_filter = ['resolution', 'frame_rate', 'quality', 'is_default', 'is_shared', 'company']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'name', 'description', 'is_default', 'is_shared', 'created_by')
        }),
        ('تنظیمات', {
            'fields': ('resolution', 'frame_rate', 'quality', 'brightness', 'contrast', 'saturation')
        }),
    )


@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = ['employee', 'document_type', 'description', 'document_number', 'issue_date', 'expiry_date', 'issued_at_country', 'is_verified', 'created_at']
    list_filter = ['document_type', 'is_verified', 'company', 'issue_date', 'expiry_date', 'issued_at_country']
    search_fields = ['employee__first_name', 'employee__last_name', 'title', 'description', 'document_number', 'issued_at_country', 'remarks']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'issue_date'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'document_type', 'title', 'description')
        }),
        ('اطلاعات سند', {
            'fields': ('document_number', 'document_file', 'issue_date', 'expiry_date', 'issued_at_country', 'issue_authority')
        }),
        ('وضعیت و تأیید', {
            'fields': ('is_verified', 'verified_by', 'verified_at')
        }),
        ('یادداشت‌ها', {
            'fields': ('remarks', 'notes')
        }),
    )


@admin.register(EmployeeFamily)
class EmployeeFamilyAdmin(admin.ModelAdmin):
    list_display = ['employee', 'relationship_type', 'full_name', 'description', 'date_of_birth', 'nationality', 'is_dependent', 'created_at']
    list_filter = ['relationship_type', 'is_dependent', 'company', 'nationality']
    search_fields = ['employee__first_name', 'employee__last_name', 'full_name', 'description', 'passport_number', 'visa_number']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'relationship_type', 'full_name', 'description')
        }),
        ('اطلاعات شخصی', {
            'fields': ('date_of_birth', 'nationality', 'is_dependent')
        }),
        ('اطلاعات تماس', {
            'fields': ('phone_number', 'email', 'address')
        }),
        ('اطلاعات سفر', {
            'fields': ('passport_number', 'visa_number', 'visa_expiry_date')
        }),
        ('یادداشت‌ها', {
            'fields': ('notes',)
        }),
    )


@admin.register(EmployeeEducation)
class EmployeeEducationAdmin(admin.ModelAdmin):
    list_display = ['employee', 'education_type', 'education_level', 'institution_name', 'country', 'start_date', 'end_date', 'is_verified', 'created_at']
    list_filter = ['education_type', 'education_level', 'is_verified', 'company', 'country']
    search_fields = ['employee__first_name', 'employee__last_name', 'institution_name', 'field_of_study', 'degree_name', 'description', 'country']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'start_date'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'education_type', 'education_level', 'description')
        }),
        ('مؤسسه و محل', {
            'fields': ('institution_name', 'country', 'field_of_study', 'degree_name')
        }),
        ('تاریخ‌ها', {
            'fields': ('start_date', 'end_date', 'completion_date')
        }),
        ('نمرات و گواهینامه', {
            'fields': ('grade', 'gpa', 'certificate_file', 'remarks')
        }),
        ('وضعیت', {
            'fields': ('is_verified', 'notes')
        }),
    )


@admin.register(EmployeeExperience)
class EmployeeExperienceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'company_name', 'position', 'place', 'start_date', 'end_date', 'gross_salary', 'net_salary', 'is_current_job', 'created_at']
    list_filter = ['is_current_job', 'company', 'start_date']
    search_fields = ['employee__first_name', 'employee__last_name', 'company_name', 'position', 'place', 'supervisor_name']
    readonly_fields = ['duration', 'created_at', 'updated_at']
    date_hierarchy = 'start_date'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'company_name', 'position', 'place', 'location')
        }),
        ('تاریخ‌ها', {
            'fields': ('start_date', 'end_date', 'is_current_job', 'duration_months')
        }),
        ('حقوق', {
            'fields': ('gross_salary', 'net_salary', 'salary')
        }),
        ('جزئیات', {
            'fields': ('job_description', 'remarks', 'reason_for_leaving')
        }),
        ('اطلاعات تماس', {
            'fields': ('supervisor_name', 'supervisor_contact', 'reference_letter')
        }),
        ('یادداشت‌ها', {
            'fields': ('notes',)
        }),
    )


@admin.register(EmployeeLanguage)
class EmployeeLanguageAdmin(admin.ModelAdmin):
    list_display = ['employee', 'language_name', 'proficiency_level', 'is_native', 'certificate_name', 'created_at']
    list_filter = ['proficiency_level', 'is_native', 'company']
    search_fields = ['employee__first_name', 'employee__last_name', 'language_name', 'certificate_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'language_name', 'is_native')
        }),
        ('سطح تسلط', {
            'fields': ('proficiency_level', 'reading_level', 'writing_level', 'speaking_level', 'listening_level')
        }),
        ('گواهینامه', {
            'fields': ('certificate_name', 'certificate_file', 'certificate_date')
        }),
        ('یادداشت‌ها', {
            'fields': ('remarks', 'notes')
        }),
    )


@admin.register(EmployeePhoto)
class EmployeePhotoAdmin(admin.ModelAdmin):
    list_display = ['employee', 'photo_type', 'face_side', 'is_primary', 'is_approved', 'is_for_face_recognition', 'file_size', 'upload_progress', 'taken_at', 'created_at']
    list_filter = ['photo_type', 'face_side', 'is_primary', 'is_approved', 'is_for_face_recognition', 'company']
    search_fields = ['employee__first_name', 'employee__last_name', 'camera_id']
    readonly_fields = ['file_size', 'created_at', 'updated_at']
    date_hierarchy = 'taken_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'employee', 'photo_type', 'face_side', 'photo', 'thumbnail')
        }),
        ('اطلاعات فایل', {
            'fields': ('file_size', 'upload_progress', 'order_index')
        }),
        ('وضعیت و تأیید', {
            'fields': ('is_primary', 'is_approved', 'is_for_face_recognition', 'face_recognition_quality_score', 
                      'approved_by', 'approved_at')
        }),
        ('اطلاعات ثبت', {
            'fields': ('taken_at', 'camera_id', 'notes')
        }),
    )


@admin.register(EmployeeEmergencyContact)
class EmployeeEmergencyContactAdmin(admin.ModelAdmin):
    list_display = ['employee', 'person_name', 'relationship', 'mobile_number', 'email_id', 'is_primary', 'created_at']
    list_filter = ['relationship', 'is_primary', 'company']
    search_fields = ['employee__first_name', 'employee__last_name', 'person_name', 'mobile_number', 'email_id']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(EmployeeDetails)
class EmployeeDetailsAdmin(admin.ModelAdmin):
    list_display = ['employee', 'salary_method', 'disbursement_method', 'time_attendance_required', 'created_at']
    list_filter = ['salary_method', 'disbursement_method', 'stop_salary_processing', 'employee_with_overtime', 'time_attendance_required', 'company']
    search_fields = ['employee__first_name', 'employee__last_name', 'personal_email', 'office_email', 'wps_personal_number']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Local Contact Details', {
            'fields': ('personal_phone', 'office_phone', 'direct_extension_number', 'residence_phone_number',
                      'personal_email', 'office_email', 'local_address', 'residence_contact_full_name', 'spouse_phone_number')
        }),
        ('Home Country Contact Details', {
            'fields': ('home_country_phone', 'home_country_mobile', 'home_country_spouse_phone', 'home_country_address')
        }),
        ('Wage Protection System (WPS)', {
            'fields': ('wps_personal_number',)
        }),
        ('Salary Options', {
            'fields': ('salary_method', 'disbursement_method')
        }),
        ('Job Costing', {
            'fields': ('labor_hourly_cost_rate',)
        }),
        ('Overtime Percentages', {
            'fields': ('normal_ot_percentage', 'holiday_ot_percentage')
        }),
        ('Employee Bank Account Details', {
            'fields': ('company_bank', 'employee_bank', 'employee_bank_account')
        }),
        ('Options', {
            'fields': ('stop_salary_processing', 'employee_with_overtime', 'time_attendance_required')
        }),
        ('Integration With Financials', {
            'fields': ('gl_code',)
        }),
    )


# AI Assistant Models
@admin.register(ChatCategory)
class ChatCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'company', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'company']
    search_fields = ['name', 'slug', 'description']
    readonly_fields = ['created_at', 'updated_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'message_type', 'status', 'input_method', 'is_voice_message', 'category', 'created_at']
    list_filter = ['message_type', 'status', 'input_method', 'is_voice_message', 'company', 'category', 'created_at']
    search_fields = ['query_text', 'response_text', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at', 'processing_time', 'tokens_used']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'category', 'message_type', 'status', 'input_method')
        }),
        ('محتوای پیام', {
            'fields': ('query_text', 'response_text')
        }),
        ('پیام صوتی', {
            'fields': ('is_voice_message', 'voice_file', 'waveform_data')
        }),
        ('ضمیمه‌ها', {
            'fields': ('attachments', 'metadata')
        }),
        ('آمار', {
            'fields': ('processing_time', 'tokens_used')
        }),
    )


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'message_count', 'is_pinned', 'is_archived', 'last_message_at', 'created_at']
    list_filter = ['is_pinned', 'is_archived', 'category', 'company', 'created_at']
    search_fields = ['title', 'summary', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'category', 'title', 'summary')
        }),
        ('آمار', {
            'fields': ('message_count', 'last_message_at')
        }),
        ('وضعیت', {
            'fields': ('is_pinned', 'is_archived')
        }),
    )


@admin.register(SafetyReport)
class SafetyReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'report_type', 'report_date', 'total_events', 'status', 'user', 'generated_at', 'created_at']
    list_filter = ['report_type', 'status', 'company', 'report_date']
    search_fields = ['title', 'summary', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at', 'generated_at']
    date_hierarchy = 'report_date'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'report_type', 'report_date', 'title', 'status')
        }),
        ('خلاصه گزارش', {
            'fields': ('summary', 'detailed_breakdown')
        }),
        ('آمار رویدادها', {
            'fields': ('total_events', 'employees_without_safety_glasses', 'unauthorized_entries', 
                      'unusual_movements', 'emergency_alerts')
        }),
        ('فایل گزارش', {
            'fields': ('report_file', 'generated_at')
        }),
    )


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'total_messages', 'total_tokens', 'is_active', 'last_activity_at', 'created_at']
    list_filter = ['is_active', 'category', 'company', 'created_at']
    search_fields = ['title', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at', 'last_activity_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'category', 'title', 'is_active')
        }),
        ('محتوا', {
            'fields': ('context',)
        }),
        ('آمار', {
            'fields': ('total_messages', 'total_tokens', 'last_activity_at')
        }),
    )


@admin.register(AIQuery)
class AIQueryAdmin(admin.ModelAdmin):
    list_display = ['query_type', 'user', 'intent', 'confidence_score', 'is_voice_query', 'processing_time', 'created_at']
    list_filter = ['query_type', 'is_voice_query', 'company', 'created_at']
    search_fields = ['query_text', 'response_text', 'intent', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at', 'processing_time']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'conversation', 'query_type', 'is_voice_query')
        }),
        ('پرسش و پاسخ', {
            'fields': ('query_text', 'response_text')
        }),
        ('تحلیل', {
            'fields': ('intent', 'confidence_score', 'entities_extracted')
        }),
        ('آمار', {
            'fields': ('processing_time',)
        }),
    )


# Live Map Models
@admin.register(Map)
class MapAdmin(admin.ModelAdmin):
    list_display = ['name', 'map_type', 'area', 'company', 'is_active', 'is_default', 'created_at']
    list_filter = ['map_type', 'is_active', 'is_default', 'company', 'area', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Add New Map Modal)', {
            'fields': ('company', 'area', 'name', 'description', 'map_type', 'is_active', 'is_default'),
            'description': 'Select Area dropdown در Add New Map Modal'
        }),
        ('Upload File (Add New Map Modal)', {
            'fields': ('floor_plan_image', 'floor_plan_svg'),
            'description': 'Supported formats: PNG, JPG, ...'
        }),
        ('ابعاد و مقیاس', {
            'fields': ('width', 'height', 'scale')
        }),
    )


@admin.register(MapArea)
class MapAreaAdmin(admin.ModelAdmin):
    list_display = ['name', 'map', 'order', 'company', 'is_active', 'created_at']
    list_filter = ['is_active', 'company', 'map', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['order', 'name']


@admin.register(MapCamera)
class MapCameraAdmin(admin.ModelAdmin):
    list_display = ['camera', 'map', 'area', 'x_position', 'y_position', 'rotation', 'view_range', 'assignment_status', 'icon_color', 'is_visible', 'created_at']
    list_filter = ['is_visible', 'icon_color', 'assignment_status', 'company', 'map', 'area', 'created_at']
    search_fields = ['camera__name', 'camera__camera_id', 'map__name', 'area__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Drag cameras to the map)', {
            'fields': ('company', 'map', 'area', 'camera', 'assignment_status'),
            'description': 'Unassigned cameras در Drag cameras to the map panel'
        }),
        ('موقعیت', {
            'fields': ('x_position', 'y_position', 'icon_color')
        }),
        ('Camera Rotation & Range Modal', {
            'fields': ('rotation', 'view_range', 'view_range_min', 'view_range_max', 'field_of_view_angle'),
            'description': 'Rotation: 0°-360°, View Range: 5m-20m'
        }),
        ('نمایش', {
            'fields': ('is_visible', 'notes')
        }),
    )


@admin.register(MapPerson)
class MapPersonAdmin(admin.ModelAdmin):
    list_display = ['employee', 'person_type', 'unknown_person_id', 'map', 'area', 'x_position', 'y_position', 'icon_color', 'status', 'detected_at', 'last_seen']
    list_filter = ['person_type', 'status', 'icon_color', 'company', 'map', 'area', 'detected_at']
    search_fields = ['employee__first_name', 'employee__last_name', 'employee__employee_id', 'unknown_person_id', 'map__name']
    readonly_fields = ['created_at', 'updated_at', 'last_seen']
    date_hierarchy = 'detected_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'map', 'area', 'person_type', 'employee', 'unknown_person_id', 'camera_detected_by'),
            'description': 'Person Type: Known Employee یا Unknown People'
        }),
        ('موقعیت', {
            'fields': ('x_position', 'y_position', 'icon_color', 'status')
        }),
        ('زمان‌بندی', {
            'fields': ('detected_at', 'last_seen')
        }),
    )


@admin.register(MapFilter)
class MapFilterAdmin(admin.ModelAdmin):
    list_display = ['filter_type', 'person_filter_type', 'user', 'is_active', 'company', 'created_at']
    list_filter = ['filter_type', 'person_filter_type', 'is_active', 'company', 'created_at']
    search_fields = ['user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'filter_type', 'is_active')
        }),
        ('فیلتر Person (Filters Modal)', {
            'fields': ('person_filter_type', 'filter_value'),
            'description': 'Person Filter: All Employees, Specific Employee, Employee Group, Unknown People'
        }),
        ('مقدار فیلتر', {
            'fields': ('filter_value',)
        }),
    )


@admin.register(MapViewSettings)
class MapViewSettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'map', 'view_type', 'show_cameras', 'show_persons', 'zoom_level', 'company']
    list_filter = ['view_type', 'show_cameras', 'show_persons', 'company']
    search_fields = ['user__user__username', 'map__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'map', 'view_type')
        }),
        ('نمایش', {
            'fields': ('show_cameras', 'show_persons', 'show_labels', 'show_grid')
        }),
        ('Zoom و موقعیت', {
            'fields': ('zoom_level', 'center_x', 'center_y')
        }),
        ('تنظیمات اضافی', {
            'fields': ('settings_json',)
        }),
    )


@admin.register(MapLayer)
class MapLayerAdmin(admin.ModelAdmin):
    list_display = ['name', 'map', 'layer_type', 'order', 'is_visible', 'is_locked', 'opacity', 'company']
    list_filter = ['layer_type', 'is_visible', 'is_locked', 'company', 'map']
    search_fields = ['name', 'map__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['order', 'name']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'map', 'name', 'layer_type', 'order')
        }),
        ('نمایش', {
            'fields': ('is_visible', 'is_locked', 'opacity')
        }),
        ('داده‌ها', {
            'fields': ('data',)
        }),
    )


# Exceptions & Approvals Models
@admin.register(ApprovalCategory)
class ApprovalCategoryAdmin(admin.ModelAdmin):
    list_display = ['category_type', 'count', 'company', 'is_active', 'order', 'created_at']
    list_filter = ['category_type', 'is_active', 'company', 'created_at']
    search_fields = ['category_type']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['order', 'category_type']


@admin.register(ImageApproval)
class ImageApprovalAdmin(admin.ModelAdmin):
    list_display = ['doc_no', 'docno', 'name', 'designation', 'employee', 'camera', 'working_location', 'accuracy', 'quality', 'date_time', 'status', 'confirmed_by', 'created_at']
    list_filter = ['status', 'company', 'working_location', 'camera', 'designation', 'created_at']
    search_fields = ['doc_no', 'docno', 'name', 'designation', 'employee__first_name', 'employee__last_name', 'employee__employee_id', 'working_location', 'camera__name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at', 'confirmed_at', 'rejected_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی (Exceptions & Approvals Table)', {
            'fields': ('company', 'employee', 'doc_no', 'docno', 'name', 'designation', 'working_location', 'status'),
            'description': 'Columns: Doc No, Name, Designation, Working Location'
        }),
        ('تصاویر (دو ستون Image)', {
            'fields': ('image', 'image_url', 'image_second', 'image_url_second'),
            'description': 'Columns: Image (دو ستون)'
        }),
        ('دوربین و کیفیت', {
            'fields': ('camera', 'accuracy', 'quality'),
            'description': 'Columns: Camera, Accuracy (%), Quality (%)'
        }),
        ('زمان‌بندی', {
            'fields': ('first_login_time', 'last_login_time', 'date_time'),
            'description': 'Columns: First, Last, Date Time'
        }),
        ('آمار تصاویر', {
            'fields': ('data_set_count', 'pending_image_count', 'approved_count'),
            'description': 'Columns: Data Set Count, Pending Image, Approved Count'
        }),
        ('تأیید/رد (Unconfirmed/Confirmed/Inactive Images)', {
            'fields': ('approved_by', 'approved_at', 'confirmed_by', 'confirmed_at', 'rejected_by', 'rejected_at', 'notes'),
            'description': 'Confirmed By column در Confirmed Images'
        }),
    )


@admin.register(UnknownRemain)
class UnknownRemainAdmin(admin.ModelAdmin):
    list_display = ['doc_no', 'similar_employee', 'camera', 'accuracy', 'quality', 'borderline', 'date_time', 'docno', 'is_approved', 'is_rejected', 'created_at']
    list_filter = ['is_approved', 'is_rejected', 'company', 'camera', 'date_time']
    search_fields = ['doc_no', 'docno', 'similar_employee__first_name', 'similar_employee__last_name', 'camera__name']
    readonly_fields = ['created_at', 'updated_at', 'approved_at', 'rejected_at']
    date_hierarchy = 'date_time'
    fieldsets = (
        ('اطلاعات اصلی (Unknown Remains Table)', {
            'fields': ('company', 'doc_no', 'docno', 'similar_employee', 'camera'),
            'description': 'Columns: Doc No, Image, Similar Employee, Camera'
        }),
        ('کیفیت و دقت', {
            'fields': ('accuracy', 'quality', 'borderline'),
            'description': 'Columns: Accuracy (%), Quality (%), Borderline'
        }),
        ('زمان و تصویر', {
            'fields': ('date_time', 'image', 'image_url'),
            'description': 'Column: Date Time'
        }),
        ('تأیید/رد', {
            'fields': ('is_approved', 'approved_by', 'approved_at', 'is_rejected', 'rejected_by', 'rejected_at', 'notes')
        }),
    )


@admin.register(ImageFilter)
class ImageFilterAdmin(admin.ModelAdmin):
    list_display = ['filter_category', 'filter_name', 'user', 'is_active', 'company', 'created_at']
    list_filter = ['filter_category', 'is_active', 'company', 'created_at']
    search_fields = ['filter_name', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'user', 'filter_category', 'filter_name', 'is_active')
        }),
        ('مقدار فیلتر', {
            'fields': ('filter_value',)
        }),
    )


@admin.register(AppearanceFilter)
class AppearanceFilterAdmin(admin.ModelAdmin):
    list_display = ['filter_type', 'user', 'is_active', 'company', 'created_at']
    list_filter = ['is_active', 'company', 'created_at']
    search_fields = ['filter_type', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Appearance Filters)', {
            'fields': ('company', 'user', 'filter_type', 'is_active')
        }),
        ('مقدار فیلتر', {
            'fields': ('filter_value',)
        }),
    )


@admin.register(ClothingFilter)
class ClothingFilterAdmin(admin.ModelAdmin):
    list_display = ['color', 'custom_color_hex', 'user', 'is_selected', 'is_active', 'company', 'created_at']
    list_filter = ['color', 'is_selected', 'is_active', 'company', 'created_at']
    search_fields = ['custom_color_hex', 'user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Clothing Filters)', {
            'fields': ('company', 'user', 'color', 'is_selected', 'is_active'),
            'description': 'Options: Black, White, Blue, Red, Custom Color Picker'
        }),
        ('رنگ سفارشی (Custom Color Picker)', {
            'fields': ('custom_color_hex', 'custom_color_r', 'custom_color_g', 'custom_color_b'),
            'description': 'Custom Color Picker: Hex (#E89623), R (232), G (150), B (35)'
        }),
    )


@admin.register(AccessoriesFilter)
class AccessoriesFilterAdmin(admin.ModelAdmin):
    list_display = ['accessory_type', 'user', 'is_selected', 'is_active', 'company', 'created_at']
    list_filter = ['accessory_type', 'is_selected', 'is_active', 'company', 'created_at']
    search_fields = ['user__user__username']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Accessories Filters)', {
            'fields': ('company', 'user', 'accessory_type', 'is_selected', 'is_active'),
            'description': 'Options: Mask, Without Mask, Glasses, Helmet, Hat / Cap'
        }),
    )


# Reports & Analytics Models
@admin.register(ReportCategory)
class ReportCategoryAdmin(admin.ModelAdmin):
    list_display = ['category_type', 'name', 'company', 'order', 'is_active', 'created_at']
    list_filter = ['category_type', 'is_active', 'company', 'created_at']
    search_fields = ['name', 'category_type']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['order', 'category_type']


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['report_id', 'name', 'category', 'report_type', 'is_active', 'order', 'company', 'created_at']
    list_filter = ['category', 'report_type', 'is_active', 'company', 'created_at']
    search_fields = ['report_id', 'name', 'description', 'report_type', 'view_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Report Library)', {
            'fields': ('company', 'report_id', 'name', 'description', 'category', 'report_type', 'is_active', 'order'),
            'description': 'Report Library: 58 - Employees Attendance Summary, 59 - Daily Attendance Report, 60 - Late Arrival Report, etc.'
        }),
        ('تنظیمات فنی', {
            'fields': ('view_name',)
        }),
    )


@admin.register(ReportFilter)
class ReportFilterAdmin(admin.ModelAdmin):
    list_display = ['filter_type', 'report', 'is_active', 'order', 'company', 'created_at']
    list_filter = ['filter_type', 'is_active', 'company', 'created_at']
    search_fields = ['report__name', 'report__report_id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Filters در گزارش‌ها)', {
            'fields': ('company', 'report', 'filter_type', 'is_active', 'order'),
            'description': 'Filters: Departments, Working Company, Company(WPS), Designation, Visa Designation, Nationality, Religion, Grade, Reporting To, Contract Type, Category, Job Category, Employee Shift, Working Location, Project, Pay Group, JDID/Vacancy, Disbursement, Employee Code, Full name, From Date, To Date'
        }),
        ('مقدار فیلتر', {
            'fields': ('filter_value',)
        }),
    )


@admin.register(ReportExecution)
class ReportExecutionAdmin(admin.ModelAdmin):
    list_display = ['report', 'user', 'status', 'execution_time', 'started_at', 'completed_at', 'company', 'created_at']
    list_filter = ['status', 'company', 'report', 'created_at']
    search_fields = ['report__name', 'report__report_id', 'user__user__username', 'error_message']
    readonly_fields = ['created_at', 'updated_at', 'started_at', 'completed_at', 'execution_time']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'report', 'user', 'status')
        }),
        ('پارامترهای اجرا', {
            'fields': ('parameters',),
            'description': 'مثال: {"from_date": "2023-05-17", "to_date": "2023-05-17", "employee_code": "JY5595", "full_name": ""}'
        }),
        ('نتایج', {
            'fields': ('result_data', 'result_file', 'error_message', 'execution_time')
        }),
        ('زمان‌بندی', {
            'fields': ('started_at', 'completed_at')
        }),
    )


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'report', 'template_type', 'is_default', 'is_active', 'company', 'created_at']
    list_filter = ['template_type', 'is_default', 'is_active', 'company', 'created_at']
    search_fields = ['name', 'report__name', 'template_type']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'report', 'name', 'template_type', 'is_default', 'is_active')
        }),
        ('محتوای قالب', {
            'fields': ('template_content',)
        }),
    )


@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ['name', 'report', 'schedule_type', 'next_run_at', 'last_run_at', 'is_active', 'company', 'created_at']
    list_filter = ['schedule_type', 'is_active', 'company', 'created_at']
    search_fields = ['name', 'report__name', 'cron_expression']
    readonly_fields = ['created_at', 'updated_at', 'last_run_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'report', 'name', 'schedule_type', 'is_active')
        }),
        ('زمان‌بندی', {
            'fields': ('cron_expression', 'next_run_at', 'last_run_at'),
            'description': 'برای زمان‌بندی سفارشی از Cron Expression استفاده کنید'
        }),
    )


# Rules Management Models
@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'rule_type', 'status', 'is_active', 'company', 'created_at']
    list_filter = ['category', 'rule_type', 'status', 'is_active', 'company', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Rules Table)', {
            'fields': ('company', 'name', 'rule_type', 'category', 'description', 'status', 'is_active'),
            'description': 'Columns: Rule Name, Category (Attendance, Safety, Cameras, Events), Status'
        }),
    )


@admin.register(RuleCondition)
class RuleConditionAdmin(admin.ModelAdmin):
    list_display = ['rule', 'condition_type', 'threshold_value', 'threshold_unit', 'repetitive_count', 'repetitive_period', 'created_at']
    list_filter = ['condition_type', 'company', 'created_at']
    search_fields = ['rule__name', 'condition_type']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Conditions Step)', {
            'fields': ('company', 'rule', 'condition_type'),
            'description': 'Step 2: Conditions'
        }),
        ('آستانه‌ها (Attendance Rule)', {
            'fields': ('threshold_value', 'threshold_unit'),
            'description': 'Late Arrival Threshold (Minutes Late), Early Leave Threshold (Minutes Late)'
        }),
        ('هشدار رفتار تکراری (Repetitive Behavior Alert)', {
            'fields': ('repetitive_count', 'repetitive_period'),
            'description': 'Trigger If Occurs More Than X Times Per (Day/Week/Month)'
        }),
        ('داده‌های اضافی', {
            'fields': ('condition_data',)
        }),
    )


@admin.register(RuleTarget)
class RuleTargetAdmin(admin.ModelAdmin):
    list_display = ['rule', 'target_type', 'employee', 'employee_group', 'department', 'unknown_person_id', 'created_at']
    list_filter = ['target_type', 'company', 'created_at']
    search_fields = ['rule__name', 'employee__first_name', 'employee__last_name', 'employee_group__name', 'department__name', 'unknown_person_id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Target Person, Employees)', {
            'fields': ('company', 'rule', 'target_type'),
            'description': 'Target Person: All Employees, Specific Employee, Person, Employee, Person Group (مثال: Sales Group), Unknown People'
        }),
        ('انتخاب هدف', {
            'fields': ('employee', 'employee_group', 'department', 'unknown_person_id', 'target_data'),
            'description': 'برای Specific Employee, Person Group (مثال: Sales Group), Department, Unknown People'
        }),
    )


@admin.register(RuleSafetyItem)
class RuleSafetyItemAdmin(admin.ModelAdmin):
    list_display = ['rule', 'safety_item_type', 'is_required', 'created_at']
    list_filter = ['safety_item_type', 'is_required', 'company', 'created_at']
    search_fields = ['rule__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Safety Items)', {
            'fields': ('company', 'rule', 'safety_item_type', 'is_required'),
            'description': 'Safety Items: Helmet, Mask, Safety Glasses, Safety Vest'
        }),
    )


@admin.register(RuleAlertChannel)
class RuleAlertChannelAdmin(admin.ModelAdmin):
    list_display = ['rule', 'channel_type', 'is_enabled', 'company', 'created_at']
    list_filter = ['channel_type', 'is_enabled', 'company', 'created_at']
    search_fields = ['rule__name', 'recipients']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Alert Delivery Channels)', {
            'fields': ('company', 'rule', 'channel_type', 'is_enabled'),
            'description': 'Step 3: Alert Delivery - In-Panel Alert, Email, WhatsApp, Telegram, All Channel'
        }),
        ('گیرندگان', {
            'fields': ('recipients',),
            'description': 'مثال: ["admin@company.com", "hr@company.com"] برای Email'
        }),
    )


@admin.register(RuleMessageTemplate)
class RuleMessageTemplateAdmin(admin.ModelAdmin):
    list_display = ['rule', 'created_at']
    list_filter = ['company', 'created_at']
    search_fields = ['rule__name', 'template_text']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Message Template)', {
            'fields': ('company', 'rule'),
            'description': 'Step 3: Alert Delivery - Message Template'
        }),
        ('قالب پیام', {
            'fields': ('template_text', 'placeholders'),
            'description': 'مثال: {{EmployeeName}} Was Late By {{LateMinutes}} Minutes At {{EventTime}}'
        }),
    )


@admin.register(RuleTrigger)
class RuleTriggerAdmin(admin.ModelAdmin):
    list_display = ['rule', 'trigger_text', 'order', 'created_at']
    list_filter = ['company', 'created_at']
    search_fields = ['rule__name', 'trigger_text']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Triggers Column)', {
            'fields': ('company', 'rule', 'condition', 'trigger_text', 'order'),
            'description': 'Triggers: Late >15min, 3 times per week, etc.'
        }),
    )


@admin.register(RuleCamera)
class RuleCameraAdmin(admin.ModelAdmin):
    list_display = ['rule', 'nvr', 'camera', 'is_all_nvrs', 'is_all_cameras', 'display_name', 'created_at']
    list_filter = ['is_all_nvrs', 'is_all_cameras', 'company', 'nvr', 'created_at']
    search_fields = ['rule__name', 'nvr__name', 'camera__name', 'display_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Select Nvrs,Cameras - Camera-Based & Event-Based Rules)', {
            'fields': ('company', 'rule', 'nvr', 'camera', 'is_all_nvrs', 'is_all_cameras', 'display_name'),
            'description': 'Select Cameras To Monitor: All NVRs, Main Building NVR, DS-7616NI-K2 - Front Entrance, All Cameras. Display: Front Door: R1-594238'
        }),
    )


@admin.register(RuleEventType)
class RuleEventTypeAdmin(admin.ModelAdmin):
    list_display = ['rule', 'event_type', 'created_at']
    list_filter = ['event_type', 'company', 'created_at']
    search_fields = ['rule__name', 'event_type']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Select Event Type - Event-Based Alert Rule)', {
            'fields': ('company', 'rule', 'event_type'),
            'description': 'Select Event Type: Fire Detection, Smoke Detection, Unauthorized Access, Person Fall Detection, Crowd Detection. Description: Instant alerts for critical events like fire, smoke, or unauthorized access detected by cameras - no repetition required!'
        }),
    )


@admin.register(RuleExecution)
class RuleExecutionAdmin(admin.ModelAdmin):
    list_display = ['rule', 'employee', 'camera', 'event', 'status', 'triggered_at', 'sent_at', 'company']
    list_filter = ['status', 'company', 'rule', 'triggered_at']
    search_fields = ['rule__name', 'employee__first_name', 'employee__last_name', 'message_sent']
    readonly_fields = ['created_at', 'updated_at', 'triggered_at']
    date_hierarchy = 'triggered_at'
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('company', 'rule', 'employee', 'camera', 'event', 'status')
        }),
        ('پیام و کانال‌ها', {
            'fields': ('message_sent', 'channels_used')
        }),
        ('داده‌های اجرا', {
            'fields': ('execution_data',)
        }),
        ('زمان‌بندی', {
            'fields': ('triggered_at', 'sent_at')
        }),
    )


@admin.register(VisionCapabilityCategory)
class VisionCapabilityCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('name', 'slug', 'description', 'icon', 'order', 'is_active')
        }),
    )


@admin.register(VisionCapability)
class VisionCapabilityAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'category', 'is_enabled', 'is_recommended', 'order', 'created_at']
    list_filter = ['is_enabled', 'is_recommended', 'category', 'company', 'created_at']
    search_fields = ['name', 'description', 'short_description', 'company__name']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Tools & Vision Capabilities)', {
            'fields': ('company', 'category', 'name', 'slug', 'description', 'short_description'),
            'description': 'Explore Capabilities: Select the capabilities you want to include in your plan. Categories: Worker Safety, Emergency Events, Area Controls, Vehicle Controls, Behavioral Safety, Hazard Monitoring, Compliance, Productivity, Workplace Safety, Construction Safety, Manufacturing Safety, Retail Safety, Alert Systems'
        }),
        ('محتوای بصری', {
            'fields': ('image', 'video_url')
        }),
        ('تنظیمات', {
            'fields': ('is_enabled', 'is_recommended', 'order', 'tags', 'metadata'),
            'description': 'Toggle switch برای فعال/غیرفعال کردن قابلیت. Read More > link برای نمایش جزئیات.'
        }),
    )


@admin.register(CameraConfiguration)
class CameraConfigurationAdmin(admin.ModelAdmin):
    list_display = ['company', 'liveness_threshold', 'resolution', 'frame_rate', 'alert_method', 'alert_trigger_delay', 'updated_at']
    list_filter = ['resolution', 'frame_rate', 'alert_method', 'alert_trigger_delay']
    search_fields = ['company__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Camera Configuration)', {
            'fields': ('company',),
            'description': 'Configuration > Camera Tab'
        }),
        ('Liveness Threshold', {
            'fields': ('liveness_threshold',),
            'description': 'Drag the slider or type a precise percentage (0-100%)'
        }),
        ('Camera Resolution', {
            'fields': ('resolution',),
            'description': 'Select the video capture quality: Full HD (1920x1080), HD (1280x720), SD (640x480)'
        }),
        ('Frame Rate (FPS)', {
            'fields': ('frame_rate',),
            'description': 'Adjust capture smoothness: 60 FPS, 30 FPS, 15 FPS'
        }),
        ('Alert Method', {
            'fields': ('alert_method',),
            'description': 'Choose how alerts are presented: Email, SMS, Push Alert'
        }),
        ('Alert Trigger Delay', {
            'fields': ('alert_trigger_delay', 'custom_delay_seconds'),
            'description': 'Time before sending an alert: 10 Sec, 30 Sec, 1 Min, Custom Duration'
        }),
    )


@admin.register(ReportingPreferences)
class ReportingPreferencesAdmin(admin.ModelAdmin):
    list_display = ['company', 'report_view_mode', 'data_refresh_interval', 'export_format', 'updated_at']
    list_filter = ['report_view_mode', 'data_refresh_interval', 'export_format']
    search_fields = ['company__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Reporting Preferences)', {
            'fields': ('company',),
            'description': 'Configuration > Reporting Preferences Tab'
        }),
        ('Report View Mode', {
            'fields': ('report_view_mode',),
            'description': 'Selects how data visuals are displayed: Summary View, Detailed View, Graph-Focused View'
        }),
        ('Data Refresh Interval', {
            'fields': ('data_refresh_interval',),
            'description': 'Sets the frequency of data updates: Real-Time, Every 1 Min, Every 5 Min'
        }),
        ('Export Format', {
            'fields': ('export_format',),
            'description': 'Chooses the file type for data export: PDF, Excel, CSV'
        }),
    )


@admin.register(RoleMaster)
class RoleMasterAdmin(admin.ModelAdmin):
    list_display = ['name', 'role_type', 'company', 'is_active', 'created_at']
    list_filter = ['role_type', 'is_active', 'company', 'created_at']
    search_fields = ['name', 'description', 'company__name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Role Master)', {
            'fields': ('company', 'name', 'role_type', 'description', 'is_active'),
            'description': 'Role (ERP) و Role (Add-In App) - Add New button برای ایجاد نقش جدید'
        }),
    )


@admin.register(UserMaster)
class UserMasterAdmin(admin.ModelAdmin):
    list_display = ['code', 'login_id', 'full_name', 'role_erp', 'email', 'is_active', 'company', 'created_at']
    list_filter = ['is_active', 'is_stop_inactive', 'role_erp', 'role_addin_app', 'company', 'created_at']
    search_fields = ['code', 'login_id', 'full_name', 'email', 'employee__employee_id', 'employee__first_name', 'employee__last_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (General - Add New User)', {
            'fields': ('company', 'code', 'login_id', 'full_name', 'arabic_name', 'short_name', 'email', 'designation', 'role_erp', 'role_addin_app', 'employee', 'photo'),
            'description': 'General Section: Username/Login ID, Full Name, Arabic Name, Short Name, Email, Designation, Role (ERP), Role (Add-In App), Photo (Browse, Take Photo)'
        }),
        ('Login Password', {
            'fields': ('login_password',),
            'description': 'Password و Re-Enter با eye icon برای toggle visibility'
        }),
        ('Password To Edit/Delete Documents', {
            'fields': ('document_password',),
            'description': 'Password و Re-Enter با eye icon برای toggle visibility'
        }),
        ('Password Policy', {
            'fields': ('must_change_password_next_login', 'cannot_change_password', 'password_expires', 'enforce_strong_passwords'),
            'description': 'User must change password at next login, User cannot change password at all, Password expires as per company security policy, Enforce strong passwords as per company security policy'
        }),
        ('وضعیت کاربر', {
            'fields': ('is_active', 'is_stop_inactive', 'posted_by', 'user_created_date'),
            'description': 'User Is On STOP / INACTIVE, Posted By, User-Created date'
        }),
    )


@admin.register(UserPermission)
class UserPermissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'can_add', 'can_edit', 'can_delete', 'can_print', 'can_approve', 'can_view_results', 'created_at']
    list_filter = ['can_add', 'can_edit', 'can_delete', 'can_print', 'can_approve', 'can_view_results']
    search_fields = ['user__full_name', 'user__login_id', 'user__code']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (User Master List - Permissions)', {
            'fields': ('user',),
            'description': 'User Master List Table Columns: Add, Edit, Delete, Print, Approve, Results, CB4, LLBA'
        }),
        ('دسترسی‌های اصلی', {
            'fields': ('can_add', 'can_edit', 'can_delete', 'can_print', 'can_approve', 'can_view_results'),
            'description': 'Add: Yes/No, Edit: Yes/No, Delete: Yes/No, Print: Yes/No, Approve: Yes/No, Results: Yes/No'
        }),
        ('سایر فیلدها', {
            'fields': ('cb4', 'llba'),
            'description': 'CB4: -, LLBA: -'
        }),
    )


@admin.register(UserConfiguration)
class UserConfigurationAdmin(admin.ModelAdmin):
    list_display = ['user', 'document_scrolling_mode', 'window_layout', 'default_print_output_status', 'updated_at']
    list_filter = ['document_scrolling_mode', 'window_layout', 'default_print_output_status']
    search_fields = ['user__full_name', 'user__login_id', 'user__code']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['scrolling_users', 'scrolling_roles']
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': ('user',),
            'description': 'Configuration برای User Master'
        }),
        ('Toolbar Setup - Toolbar Buttons', {
            'fields': ('toolbar_document_refresh_list', 'toolbar_add', 'toolbar_new', 'toolbar_delete', 'toolbar_document_print', 'toolbar_results', 'toolbar_attachments', 'toolbar_layouts', 'toolbar_exports'),
            'description': 'Document Refresh List, Add, New, Delete, Document Print, Results, Attachments, Layouts, Exports'
        }),
        ('Toolbar Setup - Result Options', {
            'fields': ('result_accounts_entry', 'result_related_documents', 'result_documents_properties', 'result_document_forwarding', 'result_subsequent_document_allocation'),
            'description': 'Accounts Entry, Related Documents, Documents Properties, Document Forwarding, Subsequent Document Allocation'
        }),
        ('Toolbar Setup - Document Scrolling', {
            'fields': ('document_scrolling_mode', 'scrolling_users', 'scrolling_roles'),
            'description': 'All Documents, None, Users Created Only (Users dropdown), Roles Created Only (Roles dropdown)'
        }),
        ('Privileges & Restrictions - General Privileges', {
            'fields': ('allow_drill_down_from_enquiry_forms', 'modify_auto_document_number', 'allow_business_rules_violation', 'allow_changing_mandatory_fields_while_editing', 'allow_approval_cancellation', 'allow_single_login_session_only', 'track_user_actions_obsolete', 'edit_delete_own_documents_only', 'user_with_special_privileges', 'block_copy_paste_from_grid_control', 'user_with_safe_mode_privileges'),
            'description': 'Allow Drill Down From Enquiry Forms, Modify Auto Document Number, Allow Business Rules Violation, Allow Changing Of Mandatory Fields While Editing, Allow Approval Cancellation, Allow Single Login Session Only, Track User Actions (Obsolete), Edit/Delete Own Documents Only, User With Special Privileges, Block Copy Paste From Grid Control, User With SAFE MODE Privileges'
        }),
        ('Privileges & Restrictions - Module Privileges', {
            'fields': ('user_can_view_cost', 'user_can_view_salaries'),
            'description': 'Inventory Module: User Can View Cost. HR & Payroll Module: User Can View Salaries'
        }),
        ('Privileges & Restrictions - Dashboard Options', {
            'fields': ('show_kpi_tab', 'show_bi_tab', 'show_global_search_tab', 'show_workflow_approvals', 'show_todays_follow_ups', 'show_user_chat', 'show_collection_follow_ups'),
            'description': 'Show KPI Tab, Show Bi Tab, Show Global Search Tab, Show Workflow Approvals, Show Today\'s Follow Ups, Show User Chat, Show Collection Follow Ups'
        }),
        ('Privileges & Restrictions - Date Restrictions', {
            'fields': ('restrict_future_dated_transaction_days', 'restrict_past_dated_transaction_days'),
            'description': 'Restrict Future Dated Transaction For X Days, Restrict Past Dated Transaction For X Days'
        }),
        ('Privileges & Restrictions - Advanced Options', {
            'fields': ('prompt_before_closing_window', 'enable_one_step_ahead_option_in_list_view', 'assign_to_followup'),
            'description': 'Prompt Before Closing Window, Enable "One Step Ahead" Option In List View, Assign To FollowUp'
        }),
        ('Print/Output - Print/Output Status', {
            'fields': ('print_preview', 'print_print', 'print_zoom', 'print_graph', 'print_schedule_as_email', 'print_gantt_chart_view', 'print_pivots', 'print_gauges', 'print_screen', 'print_icon', 'print_calendar', 'print_tree', 'default_print_output_status'),
            'description': 'Preview, Print, Zoom, Graph, Schedule As Email, Gantt Chart View, Pivots, Gauges, Screen, Icon, Calendar, Tree. Default Print/Output Status dropdown'
        }),
        ('Print/Output - Export To', {
            'fields': ('export_excel', 'export_word', 'export_pdf', 'export_html', 'export_text_file'),
            'description': 'Excel, Word, PDF, HTML, Text File'
        }),
        ('Print/Output - Attach Email As', {
            'fields': ('attach_email_excel', 'attach_email_word', 'attach_email_pdf', 'attach_email_html', 'attach_email_text_file'),
            'description': 'Excel, Word, PDF, HTML, Text File'
        }),
        ('Print/Output - Publish To FTP As', {
            'fields': ('publish_ftp_pdf', 'publish_ftp_jpg'),
            'description': 'PDF, JPG (for eSignature etc.)'
        }),
        ('Defaults - User Defaults', {
            'fields': ('permitted_divisions', 'default_divisions', 'default_divisions_fixed', 'permitted_locations', 'default_location', 'default_location_fixed', 'salesman', 'employee_code', 'employee_code_fixed', 'rows_in_list', 'ui_culture', 'theme'),
            'description': 'Permitted Divisions (None For All), Default Divisions (Fixed checkbox), Permitted Locations (None For All), Default Location (Fixed checkbox), Salesman, Employee Code (Fixed checkbox), Rows In List (1,000,000), UI Culture (English), Theme (Silver)'
        }),
        ('Defaults - Footer Tool Bar Buttons', {
            'fields': ('show_customer_layer_help_for_the_form', 'show_factory_layer_help_for_the_form', 'show_simple_note_about_functional_purpose_of_this_form', 'show_context_help_for_each_field', 'allow_to_context_help_for_each_field_in_this_form', 'customize_forms'),
            'description': 'Show Customer Layer Help For The Form, Show Factory Layer Help For The Form, Show Simple Note About Functional Purpose Of This Form, Show Context Help For Each Field, Allow To Context Help For Each Field In This Form, Customize Forms'
        }),
        ('Defaults - Footer Tool Bar Options For Master List Only', {
            'fields': ('show_excel_export_button', 'show_grid_print_screen_button', 'show_cell_value_in_another_text_box'),
            'description': 'Show Excel Export Button, Show Grid Print (Screen) Button, Show Cell Value In Another Text Box'
        }),
        ('Defaults - Share Buttons', {
            'fields': ('share_plain_text_email', 'share_sms'),
            'description': 'Plain Text Email, SMS'
        }),
        ('Defaults - Window Layout', {
            'fields': ('window_layout',),
            'description': 'Tabbed Document, MDI Environment'
        }),
        ('Defaults - Options', {
            'fields': ('set_enter_key_as_navigation_key',),
            'description': 'Set ENTER Key As Navigation Key (Instead Of TAB Key)'
        }),
        ('Defaults - Social Media (Under R&D)', {
            'fields': ('social_whatsapp', 'social_facebook'),
            'description': 'WhatsApp, Facebook'
        }),
        ('Reminders, Constants, User Defined', {
            'fields': ('reminders_config', 'constants_config', 'user_defined_config'),
            'description': 'Reminders, Constants, User Defined (stored as JSON for flexibility)'
        }),
    )


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ['code', 'description', 'group_name', 'order', 'right_panel', 'user', 'company', 'is_active', 'created_at']
    list_filter = ['is_active', 'right_panel', 'group_name', 'company', 'created_at']
    search_fields = ['code', 'description', 'group_name', 'grouping_field', 'user__full_name', 'user__login_id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Reminders Section)', {
            'fields': ('company', 'user', 'code', 'description', 'group_name', 'order', 'right_panel', 'grouping_field', 'is_active'),
            'description': 'Reminders Section: Code, Description, Group Name, Order, Right Panel, Grouping Field. Add, Edit, Delete, Sort By buttons'
        }),
    )


@admin.register(Constant)
class ConstantAdmin(admin.ModelAdmin):
    list_display = ['name', 'value', 'user', 'company', 'is_active', 'created_at']
    list_filter = ['is_active', 'company', 'created_at']
    search_fields = ['name', 'value', 'user__full_name', 'user__login_id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Constants Section)', {
            'fields': ('company', 'user', 'name', 'value', 'is_active'),
            'description': 'Constants Section: Name, Value. Add, Edit, Delete, Sort By buttons'
        }),
    )


@admin.register(UserDefinedField)
class UserDefinedFieldAdmin(admin.ModelAdmin):
    list_display = ['user', 'label_number', 'label_text', 'value', 'company', 'created_at']
    list_filter = ['label_number', 'company', 'created_at']
    search_fields = ['label_text', 'value', 'user__full_name', 'user__login_id']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (User Defined Section)', {
            'fields': ('company', 'user', 'label_number', 'label_text', 'value'),
            'description': 'User Defined Section: UD Label 1 تا UD Label 10. هر label یک input field دارد'
        }),
    )


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'company', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'parent', 'company', 'created_at']
    search_fields = ['name', 'description', 'slug', 'company__name']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Menu Master)', {
            'fields': ('company', 'parent', 'name', 'slug', 'description', 'icon', 'order', 'is_active'),
            'description': 'Menu Master: Events (Full Event Access, Media Playback & Export, Incident Annotation, Task Delegation, Status & Resolution Control, Event Rules & Audit Logs), Employees, Cameras, Talk To Cameras, Live Map, Exceptions & Approvals, Reports & Analytics'
        }),
    )


@admin.register(RoleModule)
class RoleModuleAdmin(admin.ModelAdmin):
    list_display = ['role', 'module', 'order', 'is_default', 'company', 'created_at']
    list_filter = ['is_default', 'role', 'module', 'company', 'created_at']
    search_fields = ['role__name', 'module__name', 'module__description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Role Master - Selected Modules)', {
            'fields': ('company', 'role', 'module', 'order', 'is_default'),
            'description': 'Role Master: Roles dropdown (Admin), Selected Modules (Drag or Add modules here), Set Default Modules button. Manage Roles: Delete Selected Role, Save Role As, Save Changes, Create New Role buttons'
        }),
    )


@admin.register(ResourceCategory)
class ResourceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'parent', 'company', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'parent', 'company', 'created_at']
    search_fields = ['name', 'description', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Resources - Categories)', {
            'fields': ('company', 'parent', 'name', 'slug', 'description', 'icon', 'order', 'is_active'),
            'description': 'Resources: Articles, Privacy & Policy, Legal, Terms And Conditions, License, Documentation, Scenarios. Breadcrumb: Resources / Articles / Employees / How To Add Cameras'
        }),
    )


@admin.register(ResourceArticle)
class ResourceArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'section', 'target_audience', 'author', 'is_published', 'view_count', 'published_date', 'created_at']
    list_filter = ['is_published', 'target_audience', 'category', 'section', 'company', 'published_date', 'created_at']
    search_fields = ['title', 'short_description', 'content', 'keywords', 'author__username']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['view_count', 'created_at', 'last_updated']
    date_hierarchy = 'published_date'
    fieldsets = (
        ('اطلاعات اصلی (Resources - Articles)', {
            'fields': ('company', 'category', 'section', 'title', 'slug', 'short_description', 'content', 'keywords'),
            'description': 'Resources > Articles: How To Add Cameras. Topics cards with title, short description, Read More > link'
        }),
        ('اطلاعات تکمیلی', {
            'fields': ('author', 'target_audience', 'is_published', 'published_date', 'view_count'),
            'description': 'Target Audience: All, Employees, Admins, Managers'
        }),
    )


@admin.register(ResourceFAQ)
class ResourceFAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'article', 'order', 'is_expanded', 'view_count', 'created_at']
    list_filter = ['is_expanded', 'article', 'created_at']
    search_fields = ['question', 'answer', 'article__title']
    readonly_fields = ['view_count', 'created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Resources - FAQ)', {
            'fields': ('article', 'question', 'answer', 'order', 'is_expanded'),
            'description': 'FAQ Section: How do I add a new NVR? با accordion (expanded/collapsed) و chevron icon. پاسخ شامل دستورالعمل‌های شماره‌گذاری شده'
        }),
    )


@admin.register(ResourceSearchLog)
class ResourceSearchLogAdmin(admin.ModelAdmin):
    list_display = ['search_query', 'company', 'user', 'result_count', 'is_successful', 'created_at']
    list_filter = ['is_successful', 'company', 'created_at']
    search_fields = ['search_query', 'user__username']
    readonly_fields = ['created_at', 'ip_address', 'user_agent']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی (Resources - Search Log)', {
            'fields': ('company', 'user', 'search_query', 'result_count', 'is_successful', 'ip_address', 'user_agent'),
            'description': 'Search bar در Resources: "How Can We Help?" header با search bar و placeholder "Search"'
        }),
    )


@admin.register(SupportTicketCategory)
class SupportTicketCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'company', 'created_at']
    search_fields = ['name', 'description', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('اطلاعات اصلی (Support - Category)', {
            'fields': ('company', 'name', 'slug', 'description', 'icon', 'order', 'is_active'),
            'description': 'Support > Create New Ticket: Category dropdown (Select a category). مثال: Technical Issue'
        }),
    )


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_id', 'subject', 'user', 'category', 'status', 'priority', 'unread_count', 'assigned_to', 'last_updated', 'created_at']
    list_filter = ['status', 'priority', 'category', 'is_resolved', 'company', 'assigned_to', 'created_at', 'last_updated']
    search_fields = ['ticket_id', 'subject', 'description', 'user__username', 'user__email']
    readonly_fields = ['ticket_id', 'unread_count', 'last_updated', 'created_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی (Support Tickets)', {
            'fields': ('company', 'user', 'ticket_id', 'subject', 'category', 'description', 'status', 'priority'),
            'description': 'Support Tickets: Your Support Tickets, View and manage your support tickets. Filters: All, Open, Pending, Closed. Showing X of X tickets'
        }),
        ('وضعیت و اختصاص', {
            'fields': ('assigned_to', 'is_resolved', 'resolved_at', 'resolved_by', 'closed_at', 'closed_by', 'unread_count'),
            'description': 'Status: Open (light green), Pending (light orange), Closed (light gray). Unread count (مثال: 2)'
        }),
    )


@admin.register(SupportTicketMessage)
class SupportTicketMessageAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'sender', 'message_type', 'content_preview', 'is_read', 'created_at']
    list_filter = ['message_type', 'is_read', 'created_at']
    search_fields = ['content', 'ticket__ticket_id', 'ticket__subject', 'sender__username']
    readonly_fields = ['created_at', 'read_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی (Support Ticket Chat)', {
            'fields': ('ticket', 'sender', 'message_type', 'content', 'is_read', 'read_at'),
            'description': 'Support Ticket Chat: User messages (right side), Support replies (left side). Timestamps (مثال: 12:40 pm). Today separator. Type Your Message... input with paperclip icon و send button'
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(SupportTicketAttachment)
class SupportTicketAttachmentAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'ticket', 'message', 'file_type', 'file_size', 'is_uploaded', 'created_at']
    list_filter = ['file_type', 'is_uploaded', 'created_at']
    search_fields = ['file_name', 'ticket__ticket_id', 'ticket__subject']
    readonly_fields = ['file_size', 'file_type', 'created_at']
    fieldsets = (
        ('اطلاعات اصلی (Support Ticket Attachments)', {
            'fields': ('ticket', 'message', 'file', 'file_name', 'file_size', 'file_type', 'is_uploaded'),
            'description': 'Create New Ticket: Attachments section. Drag & drop or choose files to upload. Supported formats: Images, PDF, Word (max 10MB). File display: login issue.png با checkmark (Ticket submitted successfully)'
        }),
    )


@admin.register(SupportTicketActivity)
class SupportTicketActivityAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'activity_type', 'user', 'description_preview', 'created_at']
    list_filter = ['activity_type', 'created_at']
    search_fields = ['ticket__ticket_id', 'ticket__subject', 'description', 'user__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('اطلاعات اصلی (Support Ticket Activities)', {
            'fields': ('ticket', 'user', 'activity_type', 'description', 'metadata'),
            'description': 'Ticket Actions: Mark As Resolved, Download Conversation, Print Ticket, Close Ticket, Delete Ticket. Header: Ticket ID: #887546652, Login Issue, 3 min ago, Technical Issue. Menu: expand icon, kebab menu (three dots), X icon'
        }),
    )

    def description_preview(self, obj):
        return obj.description[:50] + '...' if obj.description and len(obj.description) > 50 else (obj.description or '-')
    description_preview.short_description = 'Description Preview'

