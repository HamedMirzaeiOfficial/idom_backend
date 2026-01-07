"""
مدل‌های مربوط به تصاویر و تأیید آنها
"""
from django.db import models
from organization.models import Company, CompanyUser, Employee
from .camera_models import Camera


class PhotoApproval(models.Model):
    """تصاویر در انتظار تأیید - برای Photos Pending To Approval"""
    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        APPROVED = 'approved', 'تأیید شده'
        REJECTED = 'rejected', 'رد شده'
        RECHECK = 'recheck', 'بازبینی'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='photo_approvals', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='photo_approvals', verbose_name='کارمند')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='photo_approvals', verbose_name='دوربین')
    source = models.CharField(max_length=200, verbose_name='منبع')  # مثل "Gate A Camera"
    photo_url = models.URLField(verbose_name='لینک تصویر')
    thumbnail_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر کوچک')
    status = models.CharField(max_length=20, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING, verbose_name='وضعیت')
    captured_at = models.DateTimeField(verbose_name='زمان ثبت')
    approved_by = models.ForeignKey(CompanyUser, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='approved_photos', verbose_name='تأیید کننده')
    rejected_by = models.ForeignKey(CompanyUser, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='rejected_photos', verbose_name='رد کننده')
    approval_notes = models.TextField(null=True, blank=True, verbose_name='یادداشت تأیید')
    rejection_reason = models.TextField(null=True, blank=True, verbose_name='دلیل رد')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تأیید تصویر"
        verbose_name_plural = "تأیید تصاویر"
        ordering = ['-captured_at']
        indexes = [
            models.Index(fields=['company', 'status', '-captured_at']),
            models.Index(fields=['employee', '-captured_at']),
            models.Index(fields=['camera', '-captured_at']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_status_display()} - {self.captured_at}"


class PhotoApprovalSummary(models.Model):
    """خلاصه تأیید تصاویر - برای Photos Pending To Approval Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='photo_approval_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ', unique=True)
    pending_count = models.IntegerField(default=0, verbose_name='تعداد در انتظار')
    approved_count = models.IntegerField(default=0, verbose_name='تعداد تأیید شده')
    rejected_count = models.IntegerField(default=0, verbose_name='تعداد رد شده')
    recheck_count = models.IntegerField(default=0, verbose_name='تعداد بازبینی')
    total_count = models.IntegerField(default=0, verbose_name='تعداد کل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه تأیید تصویر"
        verbose_name_plural = "خلاصه تأیید تصاویر"
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.pending_count} pending"

