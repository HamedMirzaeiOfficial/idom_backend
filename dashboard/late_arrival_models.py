"""
مدل‌های مربوط به تأخیر در ورود
"""
from django.db import models
from organization.models import Company, Employee


class LateArrival(models.Model):
    """تأخیر در ورود - برای Late Arrivals Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='late_arrivals', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='late_arrivals', verbose_name='کارمند')
    arrival_date = models.DateField(verbose_name='تاریخ')
    scheduled_time = models.TimeField(verbose_name='زمان برنامه‌ریزی شده')
    actual_time = models.TimeField(verbose_name='زمان واقعی')
    delay_minutes = models.IntegerField(default=0, verbose_name='دقیقه تأخیر')
    reason = models.ForeignKey('LateArrivalReason', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='late_arrivals', verbose_name='دلیل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تأخیر در ورود"
        verbose_name_plural = "تأخیرهای ورود"
        ordering = ['-arrival_date', '-delay_minutes']
        indexes = [
            models.Index(fields=['company', 'arrival_date']),
            models.Index(fields=['employee', 'arrival_date']),
            models.Index(fields=['delay_minutes']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.delay_minutes} min - {self.arrival_date}"


class LateArrivalReason(models.Model):
    """دلایل تأخیر در ورود - برای Common Late Arrival Reasons"""
    class ReasonType(models.TextChoices):
        TRAFFIC_DELAYS = 'traffic_delays', 'تأخیر ترافیک'
        QUEUE_AT_ENTRANCE = 'queue_at_entrance', 'صف در ورودی'
        PERSONAL = 'personal', 'شخصی'
        TRANSPORTATION = 'transportation', 'مشکل حمل و نقل'
        WEATHER = 'weather', 'آب و هوا'
        EMERGENCY = 'emergency', 'اضطراری'
        OTHER = 'other', 'سایر'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='late_arrival_reasons', verbose_name='شرکت')
    reason_type = models.CharField(max_length=30, choices=ReasonType.choices, verbose_name='نوع دلیل')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    reason_date = models.DateField(verbose_name='تاریخ')
    change_vs_yesterday = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دلیل تأخیر ورود"
        verbose_name_plural = "دلایل تأخیر ورود"
        unique_together = ['company', 'reason_type', 'reason_date']
        ordering = ['-reason_date', '-count']
        indexes = [
            models.Index(fields=['company', 'reason_date']),
            models.Index(fields=['reason_type', 'reason_date']),
        ]

    def __str__(self):
        return f"{self.get_reason_type_display()} - {self.count} - {self.reason_date}"


class LateArrivalSummary(models.Model):
    """خلاصه تأخیرهای ورود - برای Late Arrivals Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='late_arrival_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    total_late_arrivals = models.IntegerField(default=0, verbose_name='تعداد کل تأخیرها')
    average_delay_duration = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='میانگین مدت تأخیر (دقیقه)')
    most_frequent_employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True,
                                              related_name='most_frequent_late_arrivals', verbose_name='کارمند با بیشترین تأخیر')
    most_frequent_count = models.IntegerField(default=0, verbose_name='تعداد تأخیر کارمند رایج')
    highest_delay_employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True,
                                              related_name='highest_delay_late_arrivals', verbose_name='کارمند با بیشترین مدت تأخیر')
    highest_delay_minutes = models.IntegerField(default=0, verbose_name='بیشترین مدت تأخیر (دقیقه)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه تأخیر ورود"
        verbose_name_plural = "خلاصه تأخیرهای ورود"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.total_late_arrivals} late arrivals"


class DepartmentLateArrival(models.Model):
    """تأخیرهای ورود بر اساس دپارتمان - برای Department Breakdown"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='department_late_arrivals', verbose_name='شرکت')
    department = models.CharField(max_length=100, verbose_name='دپارتمان')
    late_people_count = models.IntegerField(default=0, verbose_name='تعداد افراد تأخیردار')
    summary_date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تأخیر دپارتمان"
        verbose_name_plural = "تأخیرهای دپارتمان"
        unique_together = ['company', 'department', 'summary_date']
        ordering = ['-summary_date', '-late_people_count']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
            models.Index(fields=['department', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.department} - {self.late_people_count} people - {self.summary_date}"

