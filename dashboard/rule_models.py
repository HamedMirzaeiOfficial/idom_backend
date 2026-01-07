"""
مدل‌های مربوط به Rules Management
"""
from django.db import models
from organization.models import Company


class Rule(models.Model):
    """مدل اصلی برای قوانین - Rules Management"""
    class RuleType(models.TextChoices):
        ATTENDANCE_TIME_BASED = 'attendance_time_based', 'Attendance - Time Based'
        SAFETY_PERSON_BASED = 'safety_person_based', 'Safety - Person Based'
        CAMERAS_CAMERA_BASED = 'cameras_camera_based', 'Cameras - Camera Based'
        EVENTS_EVENT_BASED = 'events_event_based', 'Events - Event Based'

    class Category(models.TextChoices):
        ATTENDANCE = 'attendance', 'Attendance'
        SAFETY = 'safety', 'Safety'
        CAMERAS = 'cameras', 'Cameras'
        EVENTS = 'events', 'Events'

    class Status(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        INACTIVE = 'inactive', 'غیرفعال'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rules', verbose_name='شرکت')
    name = models.CharField(max_length=200, verbose_name='Rule Name', help_text='مثال: Late Arrival Alert, No Helmet Alert')
    rule_type = models.CharField(max_length=30, choices=RuleType.choices, verbose_name='نوع قانون')
    category = models.CharField(max_length=20, choices=Category.choices, verbose_name='Category')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, verbose_name='Status')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "قانون"
        verbose_name_plural = "قوانین"
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['company', 'category', 'status']),
            models.Index(fields=['rule_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_category_display()}"


class RuleCondition(models.Model):
    """شرایط قانون - برای Conditions step"""
    class ConditionType(models.TextChoices):
        LATE_ARRIVAL_THRESHOLD = 'late_arrival_threshold', 'Late Arrival Threshold'
        EARLY_LEAVE_THRESHOLD = 'early_leave_threshold', 'Early Leave Threshold'
        REPETITIVE_BEHAVIOR = 'repetitive_behavior', 'Repetitive Behavior Alert'
        SAFETY_ITEM_MISSING = 'safety_item_missing', 'Safety Item Missing'
        CAMERA_ZONE_VIOLATION = 'camera_zone_violation', 'Camera Zone Violation'
        EVENT_TYPE = 'event_type', 'Event Type'

    class RepetitivePeriod(models.TextChoices):
        DAY = 'day', 'Day'
        WEEK = 'week', 'Week'
        MONTH = 'month', 'Month'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_conditions', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='conditions', verbose_name='قانون')
    condition_type = models.CharField(max_length=30, choices=ConditionType.choices, verbose_name='نوع شرط')
    threshold_value = models.IntegerField(null=True, blank=True, verbose_name='مقدار آستانه',
                                          help_text='مثال: 15 برای Late >15min')
    threshold_unit = models.CharField(max_length=20, null=True, blank=True, verbose_name='واحد آستانه',
                                      help_text='مثال: Minutes Late')
    repetitive_count = models.IntegerField(null=True, blank=True, default=0,
                                          verbose_name='تعداد تکرار',
                                          help_text='مثال: 3 برای 3 times per week')
    repetitive_period = models.CharField(max_length=20, choices=RepetitivePeriod.choices, null=True, blank=True,
                                        verbose_name='دوره تکرار',
                                        help_text='مثال: Week برای Times Per Week')
    condition_data = models.JSONField(null=True, blank=True, verbose_name='داده‌های شرط')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "شرط قانون"
        verbose_name_plural = "شرایط قانون"
        indexes = [
            models.Index(fields=['company', 'rule', 'condition_type']),
        ]

    def __str__(self):
        if self.condition_type == self.ConditionType.LATE_ARRIVAL_THRESHOLD:
            return f"Late >{self.threshold_value}min"
        elif self.condition_type == self.ConditionType.REPETITIVE_BEHAVIOR:
            return f"{self.repetitive_count} times per {self.get_repetitive_period_display() if self.repetitive_period else 'period'}"
        return f"{self.get_condition_type_display()} - {self.rule.name}"


class RuleTarget(models.Model):
    """اهداف قانون - برای Target Person, Employees"""
    class TargetType(models.TextChoices):
        ALL_EMPLOYEES = 'all_employees', 'All Employees'
        SPECIFIC_EMPLOYEE = 'specific_employee', 'Specific Employee, Person'
        EMPLOYEE_GROUP = 'employee_group', 'Employee, Person Group'
        UNKNOWN_PEOPLE = 'unknown_people', 'Unknown People'
        DEPARTMENT = 'department', 'Department'
        ALL_CHANNEL = 'all_channel', 'All Channel'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_targets', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='targets', verbose_name='قانون')
    target_type = models.CharField(max_length=30, choices=TargetType.choices, verbose_name='نوع هدف')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.CASCADE, null=True, blank=True,
                                 related_name='targeted_rules', verbose_name='کارمند')
    employee_group = models.ForeignKey('dashboard.EmployeeCategory', on_delete=models.SET_NULL, null=True, blank=True,
                                      related_name='targeted_rules', verbose_name='گروه کارمند',
                                      help_text='مثال: Sales Group')
    department = models.ForeignKey('dashboard.Department', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='targeted_rules', verbose_name='دپارتمان')
    unknown_person_id = models.CharField(max_length=100, null=True, blank=True, verbose_name='شناسه فرد ناشناس',
                                         help_text='برای Unknown People')
    target_data = models.JSONField(null=True, blank=True, verbose_name='داده‌های هدف')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "هدف قانون"
        verbose_name_plural = "اهداف قانون"
        indexes = [
            models.Index(fields=['company', 'rule', 'target_type']),
            models.Index(fields=['employee', 'rule']),
        ]

    def __str__(self):
        if self.target_type == self.TargetType.ALL_EMPLOYEES:
            return f"All Employees - {self.rule.name}"
        elif self.target_type == self.TargetType.SPECIFIC_EMPLOYEE and self.employee:
            return f"{self.employee.full_name} - {self.rule.name}"
        elif self.target_type == self.TargetType.EMPLOYEE_GROUP and self.employee_group:
            return f"{self.employee_group.name} - {self.rule.name}"
        elif self.target_type == self.TargetType.UNKNOWN_PEOPLE:
            return f"Unknown People - {self.rule.name}"
        return f"{self.get_target_type_display()} - {self.rule.name}"


class RuleSafetyItem(models.Model):
    """آیتم‌های ایمنی مورد نیاز - برای Safety Items"""
    class SafetyItemType(models.TextChoices):
        HELMET = 'helmet', 'Helmet'
        MASK = 'mask', 'Mask'
        SAFETY_GLASSES = 'safety_glasses', 'Safety Glasses'
        SAFETY_VEST = 'safety_vest', 'Safety Vest'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_safety_items', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='safety_items', verbose_name='قانون')
    safety_item_type = models.CharField(max_length=30, choices=SafetyItemType.choices, verbose_name='نوع آیتم ایمنی')
    is_required = models.BooleanField(default=True, verbose_name='الزامی است')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "آیتم ایمنی قانون"
        verbose_name_plural = "آیتم‌های ایمنی قانون"
        unique_together = ['rule', 'safety_item_type']
        indexes = [
            models.Index(fields=['company', 'rule', 'safety_item_type']),
        ]

    def __str__(self):
        return f"{self.get_safety_item_type_display()} - {self.rule.name}"


class RuleAlertChannel(models.Model):
    """کانال‌های ارسال هشدار - برای Alert Delivery Channels"""
    class ChannelType(models.TextChoices):
        IN_PANEL = 'in_panel', 'In-Panel Alert'
        EMAIL = 'email', 'Email'
        WHATSAPP = 'whatsapp', 'WhatsApp'
        TELEGRAM = 'telegram', 'Telegram'
        ALL_CHANNEL = 'all_channel', 'All Channel'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_alert_channels', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='alert_channels', verbose_name='قانون')
    channel_type = models.CharField(max_length=20, choices=ChannelType.choices, verbose_name='نوع کانال')
    is_enabled = models.BooleanField(default=True, verbose_name='فعال')
    recipients = models.JSONField(null=True, blank=True, verbose_name='گیرندگان',
                                  help_text='مثال: ["admin@company.com", "hr@company.com"] برای Email')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "کانال هشدار قانون"
        verbose_name_plural = "کانال‌های هشدار قانون"
        unique_together = ['rule', 'channel_type']
        indexes = [
            models.Index(fields=['company', 'rule', 'channel_type', 'is_enabled']),
        ]

    def __str__(self):
        return f"{self.get_channel_type_display()} - {self.rule.name}"


class RuleMessageTemplate(models.Model):
    """قالب پیام هشدار - برای Message Template"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_message_templates', verbose_name='شرکت')
    rule = models.OneToOneField(Rule, on_delete=models.CASCADE, related_name='message_template', verbose_name='قانون')
    template_text = models.TextField(verbose_name='متن قالب',
                                     help_text='مثال: {{EmployeeName}} Was Late By {{LateMinutes}} Minutes At {{EventTime}}')
    placeholders = models.JSONField(null=True, blank=True, verbose_name='Placeholderها',
                                   help_text='لیست placeholderهای موجود در قالب')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "قالب پیام قانون"
        verbose_name_plural = "قالب‌های پیام قانون"
        indexes = [
            models.Index(fields=['company', 'rule']),
        ]

    def __str__(self):
        return f"Template - {self.rule.name}"


class RuleTrigger(models.Model):
    """تریگرهای قانون - برای نمایش در جدول Triggers"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_triggers', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='triggers', verbose_name='قانون')
    condition = models.ForeignKey(RuleCondition, on_delete=models.CASCADE, null=True, blank=True,
                                  related_name='triggers', verbose_name='شرط')
    trigger_text = models.CharField(max_length=200, verbose_name='متن تریگر',
                                   help_text='مثال: Late >15min, 3 times per week')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تریگر قانون"
        verbose_name_plural = "تریگرهای قانون"
        ordering = ['order', 'trigger_text']
        indexes = [
            models.Index(fields=['company', 'rule', 'order']),
        ]

    def __str__(self):
        return f"{self.trigger_text} - {self.rule.name}"


class RuleCamera(models.Model):
    """دوربین‌ها و NVRهای انتخاب شده برای Camera-Based Rules"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_cameras', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='cameras', verbose_name='قانون')
    nvr = models.ForeignKey('dashboard.NVR', on_delete=models.CASCADE, null=True, blank=True,
                           related_name='rule_cameras', verbose_name='NVR',
                           help_text='مثال: Main Building NVR')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='rule_cameras', verbose_name='دوربین',
                              help_text='مثال: DS-7616NI-K2 - Front Entrance')
    is_all_cameras = models.BooleanField(default=False, verbose_name='همه دوربین‌ها',
                                        help_text='برای "All Cameras"')
    display_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام نمایش',
                                   help_text='مثال: Front Door: R1-594238')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دوربین قانون"
        verbose_name_plural = "دوربین‌های قانون"
        indexes = [
            models.Index(fields=['company', 'rule', 'nvr', 'camera']),
            models.Index(fields=['is_all_nvrs', 'is_all_cameras']),
        ]

    def __str__(self):
        if self.is_all_nvrs:
            return f"All NVRs - {self.rule.name}"
        elif self.is_all_cameras:
            return f"All Cameras - {self.rule.name}"
        elif self.display_name:
            return f"{self.display_name} - {self.rule.name}"
        elif self.camera:
            return f"{self.camera.name} - {self.rule.name}"
        elif self.nvr:
            return f"{self.nvr.name} - {self.rule.name}"
        return f"Camera - {self.rule.name}"


class RuleEventType(models.Model):
    """انواع رویدادها برای Event-Based Rules"""
    class EventType(models.TextChoices):
        FIRE_DETECTION = 'fire_detection', 'Fire Detection'
        SMOKE_DETECTION = 'smoke_detection', 'Smoke Detection'
        UNAUTHORIZED_ACCESS = 'unauthorized_access', 'Unauthorized Access'
        PERSON_FALL_DETECTION = 'person_fall_detection', 'Person Fall Detection'
        CROWD_DETECTION = 'crowd_detection', 'Crowd Detection'
        SECURITY_BREACH = 'security_breach', 'Security Breach'
        EMERGENCY_ALERT = 'emergency_alert', 'Emergency Alert'
        OTHER = 'other', 'Other'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_event_types', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='event_types', verbose_name='قانون')
    event_type = models.CharField(max_length=30, choices=EventType.choices, verbose_name='نوع رویداد')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "نوع رویداد قانون"
        verbose_name_plural = "انواع رویداد قانون"
        unique_together = ['rule', 'event_type']
        indexes = [
            models.Index(fields=['company', 'rule', 'event_type']),
        ]

    def __str__(self):
        return f"{self.get_event_type_display()} - {self.rule.name}"


class RuleExecution(models.Model):
    """اجرای قانون - برای ذخیره اجراهای قانون و هشدارهای ارسال شده"""
    class ExecutionStatus(models.TextChoices):
        TRIGGERED = 'triggered', 'Triggered'
        SENT = 'sent', 'Sent'
        FAILED = 'failed', 'Failed'
        PENDING = 'pending', 'Pending'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rule_executions', verbose_name='شرکت')
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='executions', verbose_name='قانون')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='rule_executions', verbose_name='کارمند')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='rule_executions', verbose_name='دوربین')
    event = models.ForeignKey('dashboard.Event', on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='rule_executions', verbose_name='رویداد')
    status = models.CharField(max_length=20, choices=ExecutionStatus.choices, default=ExecutionStatus.TRIGGERED, verbose_name='وضعیت')
    message_sent = models.TextField(null=True, blank=True, verbose_name='پیام ارسال شده')
    channels_used = models.JSONField(null=True, blank=True, verbose_name='کانال‌های استفاده شده')
    execution_data = models.JSONField(null=True, blank=True, verbose_name='داده‌های اجرا')
    triggered_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان تریگر')
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان ارسال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "اجرای قانون"
        verbose_name_plural = "اجراهای قانون"
        ordering = ['-triggered_at']
        indexes = [
            models.Index(fields=['company', 'rule', 'status', '-triggered_at']),
            models.Index(fields=['employee', '-triggered_at']),
            models.Index(fields=['camera', '-triggered_at']),
        ]

    def __str__(self):
        return f"{self.rule.name} - {self.get_status_display()} - {self.triggered_at}"

