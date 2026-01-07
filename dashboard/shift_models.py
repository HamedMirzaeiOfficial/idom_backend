"""
مدل‌های مربوط به شیفت‌ها
"""
from django.db import models
from organization.models import Company, Employee, Team


class ActiveShift(models.Model):
    """شیفت فعال - برای Active Shifts Modal"""
    class ShiftStatus(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        SCHEDULED = 'scheduled', 'زمان‌بندی شده'
        COMPLETED = 'completed', 'تکمیل شده'
        CANCELLED = 'cancelled', 'لغو شده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='active_shifts', verbose_name='شرکت')
    shift_name = models.CharField(max_length=200, verbose_name='نام شیفت')
    start_time = models.TimeField(verbose_name='زمان شروع')
    end_time = models.TimeField(verbose_name='زمان پایان')
    shift_date = models.DateField(verbose_name='تاریخ')
    status = models.CharField(max_length=20, choices=ShiftStatus.choices, default=ShiftStatus.ACTIVE, verbose_name='وضعیت')
    total_employees = models.IntegerField(default=0, verbose_name='تعداد کل کارمندان')
    shift_coverage = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='پوشش شیفت (%)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "شیفت فعال"
        verbose_name_plural = "شیفت‌های فعال"
        ordering = ['shift_date', 'start_time']
        indexes = [
            models.Index(fields=['company', 'shift_date']),
            models.Index(fields=['status', 'shift_date']),
        ]

    def __str__(self):
        return f"{self.shift_name} - {self.shift_date}"


class ShiftTiming(models.Model):
    """زمان‌بندی شیفت - برای Shift Timing"""
    class TimingType(models.TextChoices):
        ON_TIME_START = 'on_time_start', 'شروع به موقع'
        LATE_START = 'late_start', 'شروع دیرتر'
        ON_BREAK = 'on_break', 'در استراحت'
        EARLY_END = 'early_end', 'پایان زودتر'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='shift_timings', verbose_name='شرکت')
    shift = models.ForeignKey(ActiveShift, on_delete=models.CASCADE, related_name='timings', verbose_name='شیفت')
    timing_type = models.CharField(max_length=30, choices=TimingType.choices, verbose_name='نوع زمان‌بندی')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    timing_date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "زمان‌بندی شیفت"
        verbose_name_plural = "زمان‌بندی شیفت‌ها"
        unique_together = ['company', 'shift', 'timing_type', 'timing_date']
        ordering = ['-timing_date', 'timing_type']
        indexes = [
            models.Index(fields=['company', 'timing_date']),
            models.Index(fields=['shift', 'timing_type']),
        ]

    def __str__(self):
        return f"{self.get_timing_type_display()} - {self.count} - {self.timing_date}"


class RoleDistribution(models.Model):
    """توزیع نقش‌ها - برای Role Distribution"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='role_distributions', verbose_name='شرکت')
    shift = models.ForeignKey(ActiveShift, on_delete=models.CASCADE, related_name='role_distributions', verbose_name='شیفت')
    role_name = models.CharField(max_length=100, verbose_name='نام نقش')  # مثل Supervisor, Cashier, Support Staff
    count = models.IntegerField(default=0, verbose_name='تعداد')
    distribution_date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "توزیع نقش"
        verbose_name_plural = "توزیع نقش‌ها"
        unique_together = ['company', 'shift', 'role_name', 'distribution_date']
        ordering = ['-distribution_date', 'role_name']
        indexes = [
            models.Index(fields=['company', 'distribution_date']),
            models.Index(fields=['shift', 'role_name']),
        ]

    def __str__(self):
        return f"{self.role_name} - {self.count} - {self.distribution_date}"


class AttendanceHealthTrend(models.Model):
    """روند سلامت حضور - برای Attendance Health Trend"""
    class TrendType(models.TextChoices):
        ON_TIME_RATE = 'on_time_rate', 'نرخ به موقع'
        LATENESS_RATE = 'lateness_rate', 'نرخ تأخیر'
        ABSENCE_RATE = 'absence_rate', 'نرخ غیبت'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='attendance_health_trends', verbose_name='شرکت')
    trend_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00", "10:00"
    trend_type = models.CharField(max_length=30, choices=TrendType.choices, verbose_name='نوع روند')
    rate_value = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='مقدار نرخ')
    change_vs_yesterday = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "روند سلامت حضور"
        verbose_name_plural = "روندهای سلامت حضور"
        unique_together = ['company', 'trend_date', 'time_slot', 'trend_type']
        ordering = ['trend_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'trend_date']),
            models.Index(fields=['trend_type', 'trend_date']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - {self.rate_value}% - {self.trend_date}"

