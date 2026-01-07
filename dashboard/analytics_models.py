"""
مدل‌های مربوط به آنالیتیکس و گزارش‌های Dashboard
"""
from django.db import models
from organization.models import Company, Team, Site

# Note: Team and Site models are now in organization.models


class DetectionLog(models.Model):
    """لاگ شناسایی کارمندان - برای نمودار Employees Detection Trend"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='detection_logs', verbose_name='شرکت')
    detection_time = models.DateTimeField(verbose_name='زمان شناسایی')
    detected_count = models.IntegerField(verbose_name='تعداد شناسایی شده')
    time_slot = models.CharField(max_length=50, null=True, blank=True, verbose_name='بازه زمانی')  # مثل "08:00-10:00"
    site = models.ForeignKey(Site, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='detection_logs', verbose_name='سایت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "لاگ شناسایی"
        verbose_name_plural = "لاگ‌های شناسایی"
        ordering = ['-detection_time']
        indexes = [
            models.Index(fields=['company', 'detection_time']),
            models.Index(fields=['detection_time']),
            models.Index(fields=['site', 'detection_time']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.detected_count} detected at {self.detection_time}"


class TeamAttendanceComparison(models.Model):
    """مقایسه حضور و غیاب تیم‌ها - برای نمودار Team & Site Attendance Comparison"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='team_attendance_comparisons', verbose_name='شرکت')
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='attendance_comparisons', verbose_name='تیم')
    comparison_date = models.DateField(verbose_name='تاریخ مقایسه')
    on_time_count = models.IntegerField(default=0, verbose_name='تعداد به موقع')
    late_arrival_count = models.IntegerField(default=0, verbose_name='تعداد تأخیر')
    absent_count = models.IntegerField(default=0, verbose_name='تعداد غایب')
    total_employees = models.IntegerField(default=0, verbose_name='تعداد کل کارمندان')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "مقایسه حضور تیم"
        verbose_name_plural = "مقایسه حضور تیم‌ها"
        unique_together = ['company', 'team', 'comparison_date']
        ordering = ['-comparison_date', 'team']
        indexes = [
            models.Index(fields=['company', 'comparison_date']),
            models.Index(fields=['team', 'comparison_date']),
        ]

    def __str__(self):
        return f"{self.team.name} - {self.comparison_date}"


class SiteAttendanceComparison(models.Model):
    """مقایسه حضور و غیاب سایت‌ها"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='site_attendance_comparisons', verbose_name='شرکت')
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='attendance_comparisons', verbose_name='سایت')
    comparison_date = models.DateField(verbose_name='تاریخ مقایسه')
    on_time_count = models.IntegerField(default=0, verbose_name='تعداد به موقع')
    late_arrival_count = models.IntegerField(default=0, verbose_name='تعداد تأخیر')
    absent_count = models.IntegerField(default=0, verbose_name='تعداد غایب')
    total_employees = models.IntegerField(default=0, verbose_name='تعداد کل کارمندان')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "مقایسه حضور سایت"
        verbose_name_plural = "مقایسه حضور سایت‌ها"
        unique_together = ['company', 'site', 'comparison_date']
        ordering = ['-comparison_date', 'site']
        indexes = [
            models.Index(fields=['company', 'comparison_date']),
            models.Index(fields=['site', 'comparison_date']),
        ]

    def __str__(self):
        return f"{self.site.name} - {self.comparison_date}"


class AttendanceBehaviorHeatmap(models.Model):
    """نقشه حرارتی رفتار حضور و غیاب - برای Attendance Behavior Heatmap"""
    class BehaviorType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'تأخیر در ورود'
        ABSENCE = 'absence', 'غیبت'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='attendance_heatmaps', verbose_name='شرکت')
    behavior_type = models.CharField(max_length=20, choices=BehaviorType.choices, verbose_name='نوع رفتار')
    date = models.DateField(verbose_name='تاریخ')
    day_of_week = models.IntegerField(verbose_name='روز هفته')  # 0=Monday, 6=Sunday
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00", "10:00", "12:00"
    count = models.IntegerField(default=0, verbose_name='تعداد')
    intensity_level = models.IntegerField(default=0, verbose_name='سطح شدت')  # 0-5 برای رنگ‌بندی
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "نقشه حرارتی رفتار حضور"
        verbose_name_plural = "نقشه‌های حرارتی رفتار حضور"
        unique_together = ['company', 'behavior_type', 'date', 'day_of_week', 'time_slot']
        ordering = ['-date', 'day_of_week', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'behavior_type', 'date']),
            models.Index(fields=['date', 'day_of_week', 'time_slot']),
        ]

    def __str__(self):
        return f"{self.get_behavior_type_display()} - {self.date} - {self.time_slot}"


class DailyAttendanceSummary(models.Model):
    """خلاصه روزانه حضور و غیاب - برای Summary Cards"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='daily_attendance_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_late_arrival = models.IntegerField(default=0, verbose_name='مجموع تأخیر در ورود')
    total_absence = models.IntegerField(default=0, verbose_name='مجموع غیبت')
    late_arrival_change = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز (تأخیر)')  # مثبت یا منفی
    absence_change = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز (غیبت)')  # مثبت یا منفی
    late_arrival_change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='درصد تغییر تأخیر')
    absence_change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='درصد تغییر غیبت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه روزانه حضور"
        verbose_name_plural = "خلاصه روزانه حضور و غیاب"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
            models.Index(fields=['summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date}"


class ShiftCompliance(models.Model):
    """مدل تطابق شیفت - برای نمودار Shift Compliance Overview"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='shift_compliances', verbose_name='شرکت')
    compliance_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00-10:00"
    late_arrival_count = models.IntegerField(default=0, verbose_name='تعداد تأخیر در ورود')
    on_time_count = models.IntegerField(default=0, verbose_name='تعداد به موقع')
    off_shift_count = models.IntegerField(default=0, verbose_name='تعداد خارج از شیفت')
    total_count = models.IntegerField(default=0, verbose_name='مجموع')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تطابق شیفت"
        verbose_name_plural = "تطابق شیفت‌ها"
        unique_together = ['company', 'compliance_date', 'time_slot']
        ordering = ['-compliance_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'compliance_date']),
            models.Index(fields=['compliance_date', 'time_slot']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.compliance_date} - {self.time_slot}"


class AttendanceTrend(models.Model):
    """روند حضور و غیاب - برای نمودار Attendance Trend Analysis"""
    class TrendType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'تأخیر در ورود'
        EARLY_LEAVE = 'early_leave', 'خروج زودتر'
        OVERTIME = 'overtime', 'اضافه کاری'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='attendance_trends', verbose_name='شرکت')
    trend_date = models.DateField(verbose_name='تاریخ')
    day_of_week = models.IntegerField(verbose_name='روز هفته')  # 0=Monday, 6=Sunday
    trend_type = models.CharField(max_length=20, choices=TrendType.choices, verbose_name='نوع روند')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True, verbose_name='ساعات')  # برای Overtime
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "روند حضور"
        verbose_name_plural = "روندهای حضور"
        unique_together = ['company', 'trend_date', 'trend_type']
        ordering = ['-trend_date', 'day_of_week']
        indexes = [
            models.Index(fields=['company', 'trend_date']),
            models.Index(fields=['trend_type', 'trend_date']),
            models.Index(fields=['day_of_week', 'trend_date']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - {self.trend_date} - {self.count}"


class WeeklyTrend(models.Model):
    """روند هفتگی - برای نمودار 12-Week Lateness & Overtime Trend"""
    class TrendType(models.TextChoices):
        LATENESS = 'lateness', 'تأخیر'
        OVERTIME = 'overtime', 'اضافه کاری'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='weekly_trends', verbose_name='شرکت')
    week_number = models.IntegerField(verbose_name='شماره هفته')  # 1 تا 12
    week_start_date = models.DateField(verbose_name='تاریخ شروع هفته')
    week_end_date = models.DateField(verbose_name='تاریخ پایان هفته')
    trend_type = models.CharField(max_length=20, choices=TrendType.choices, verbose_name='نوع روند')
    lateness_count = models.IntegerField(default=0, null=True, blank=True, verbose_name='تعداد تأخیر')  # برای Lateness
    lateness_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True, verbose_name='ساعات تأخیر')
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True, verbose_name='ساعات اضافه کاری')  # برای Overtime
    value = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='مقدار')  # مقدار کلی برای نمودار
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "روند هفتگی"
        verbose_name_plural = "روندهای هفتگی"
        unique_together = ['company', 'week_number', 'trend_type']
        ordering = ['week_number']
        indexes = [
            models.Index(fields=['company', 'week_number']),
            models.Index(fields=['trend_type', 'week_number']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - Week {self.week_number} - {self.value}"


class ClockInFunnel(models.Model):
    """Funnel ورود - برای نمودار Clock-In Success Funnel"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='clock_in_funnels', verbose_name='شرکت')
    funnel_date = models.DateField(verbose_name='تاریخ')
    clock_in_attempts = models.IntegerField(default=0, verbose_name='تعداد تلاش‌های ورود')
    successful_clock_ins = models.IntegerField(default=0, verbose_name='ورودهای موفق')
    manual_approvals_required = models.IntegerField(default=0, verbose_name='تأییدهای دستی مورد نیاز')
    failed_attempts = models.IntegerField(default=0, verbose_name='تلاش‌های ناموفق')
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ موفقیت (%)')
    approval_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ نیاز به تأیید (%)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "Funnel ورود"
        verbose_name_plural = "Funnelهای ورود"
        unique_together = ['company', 'funnel_date']
        ordering = ['-funnel_date']
        indexes = [
            models.Index(fields=['company', 'funnel_date']),
            models.Index(fields=['funnel_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.funnel_date} - {self.clock_in_attempts} attempts"

    def save(self, *args, **kwargs):
        # محاسبه خودکار نرخ‌ها
        if self.clock_in_attempts > 0:
            self.success_rate = (self.successful_clock_ins / self.clock_in_attempts) * 100
            self.approval_rate = (self.manual_approvals_required / self.successful_clock_ins) * 100 if self.successful_clock_ins > 0 else 0
        super().save(*args, **kwargs)

