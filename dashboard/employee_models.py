"""
Employee-related models for Dashboard functionality
Note: Employee model is now in organization.models
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from organization.models import Company, Employee

# Forward reference برای Team و Site
# Team و Site در organization.models تعریف شده‌اند

User = get_user_model()

phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="شماره تلفن باید در فرمت صحیح وارد شود."
)

# Employee model moved to organization.models


class Attendance(models.Model):
    """مدل حضور و غیاب"""
    class AttendanceType(models.TextChoices):
        CHECK_IN = 'check_in', 'ورود'
        CHECK_OUT = 'check_out', 'خروج'
        BREAK_START = 'break_start', 'شروع استراحت'
        BREAK_END = 'break_end', 'پایان استراحت'

    class Status(models.TextChoices):
        ON_TIME = 'on_time', 'به موقع'
        LATE = 'late', 'تأخیر'
        EARLY = 'early', 'زودتر'
        ABSENT = 'absent', 'غایب'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='attendances', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendances', verbose_name='کارمند')
    attendance_date = models.DateField(verbose_name='تاریخ')
    check_in_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان ورود')
    check_out_time = models.DateTimeField(null=True, blank=True, verbose_name='زمان خروج')
    break_start_time = models.DateTimeField(null=True, blank=True, verbose_name='شروع استراحت')
    break_end_time = models.DateTimeField(null=True, blank=True, verbose_name='پایان استراحت')
    total_work_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='ساعات کار')
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='ساعات اضافه کاری')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ON_TIME, verbose_name='وضعیت')
    lateness_minutes = models.IntegerField(default=0, verbose_name='دقیقه تأخیر')
    camera = models.ForeignKey('Camera', on_delete=models.SET_NULL, null=True, blank=True, 
                              related_name='attendances', verbose_name='دوربین')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "حضور و غیاب"
        verbose_name_plural = "حضور و غیاب‌ها"
        unique_together = ['employee', 'attendance_date']
        ordering = ['-attendance_date', '-check_in_time']
        indexes = [
            models.Index(fields=['company', 'attendance_date']),
            models.Index(fields=['employee', 'attendance_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.attendance_date}"


class PerformanceMetrics(models.Model):
    """مدل معیارهای عملکرد - برای Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='performance_metrics', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='performance_metrics', verbose_name='کارمند')
    metric_date = models.DateField(verbose_name='تاریخ')
    avg_presence = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='میانگین حضور')
    avg_lateness = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='میانگین تأخیر (دقیقه)')
    total_overtime = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='مجموع اضافه کاری (ساعت)')
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ حضور (%)')
    punctuality_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='امتیاز به موقع بودن')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "معیار عملکرد"
        verbose_name_plural = "معیارهای عملکرد"
        unique_together = ['employee', 'metric_date']
        ordering = ['-metric_date']
        indexes = [
            models.Index(fields=['company', 'metric_date']),
            models.Index(fields=['employee', 'metric_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.metric_date}"


class TimeAttendanceSummary(models.Model):
    """خلاصه حضور و غیاب برای Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='time_attendance_summaries', verbose_name='شرکت')
    summary_date = models.DateField(verbose_name='تاریخ')
    total_employees = models.IntegerField(default=0, verbose_name='تعداد کل کارمندان')
    present_count = models.IntegerField(default=0, verbose_name='تعداد حاضر')
    absent_count = models.IntegerField(default=0, verbose_name='تعداد غایب')
    total_overtime_hours = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='مجموع اضافه کاری (ساعت)')
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='نرخ حضور (%)')
    avg_lateness = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='میانگین تأخیر (دقیقه)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "خلاصه حضور و غیاب"
        verbose_name_plural = "خلاصه حضور و غیاب‌ها"
        unique_together = ['company', 'summary_date']
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date}"


class EmployeeCategory(models.Model):
    """دسته‌بندی کارمندان - Full-Time, Part-Time, Contractors"""
    class CategoryType(models.TextChoices):
        FULL_TIME = 'full_time', 'تمام وقت'
        PART_TIME = 'part_time', 'نیمه وقت'
        CONTRACTOR = 'contractor', 'پیمانکار'
        INTERN = 'intern', 'کارآموز'
        TEMPORARY = 'temporary', 'موقت'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_categories', verbose_name='شرکت')
    category_type = models.CharField(max_length=20, choices=CategoryType.choices, verbose_name='نوع دسته')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته‌بندی کارمند"
        verbose_name_plural = "دسته‌بندی کارمندان"
        unique_together = ['company', 'category_type', 'date']
        ordering = ['-date', 'category_type']
        indexes = [
            models.Index(fields=['company', 'date']),
        ]

    def __str__(self):
        return f"{self.get_category_type_display()} - {self.count} - {self.date}"


class TenureGroup(models.Model):
    """گروه‌بندی بر اساس سابقه کار - برای Tenure Overview"""
    class TenureType(models.TextChoices):
        LAST_30_DAYS = 'last_30_days', 'آخرین 30 روز'
        ONE_TO_THREE_YEARS = '1_3_years', '1-3 سال'
        THREE_PLUS_YEARS = '3_plus_years', '3+ سال'
        SIX_MONTHS_TO_ONE_YEAR = '6m_1y', '6 ماه تا 1 سال'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='tenure_groups', verbose_name='شرکت')
    tenure_type = models.CharField(max_length=30, choices=TenureType.choices, verbose_name='نوع سابقه')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    date = models.DateField(verbose_name='تاریخ')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "گروه سابقه"
        verbose_name_plural = "گروه‌های سابقه"
        unique_together = ['company', 'tenure_type', 'date']
        ordering = ['-date', 'tenure_type']
        indexes = [
            models.Index(fields=['company', 'date']),
        ]

    def __str__(self):
        return f"{self.get_tenure_type_display()} - {self.count} - {self.date}"


class DepartmentActivity(models.Model):
    """فعالیت دپارتمان - برای Department Activity"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='department_activities', verbose_name='شرکت')
    department = models.CharField(max_length=100, verbose_name='دپارتمان')  # مثل Operations, Security, Maintenance
    activity_count = models.IntegerField(default=0, verbose_name='تعداد فعالیت')
    activity_date = models.DateField(verbose_name='تاریخ')
    change_vs_yesterday = models.IntegerField(default=0, verbose_name='تغییر نسبت به دیروز')
    change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='درصد تغییر')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فعالیت دپارتمان"
        verbose_name_plural = "فعالیت‌های دپارتمان"
        unique_together = ['company', 'department', 'activity_date']
        ordering = ['-activity_date', 'department']
        indexes = [
            models.Index(fields=['company', 'activity_date']),
            models.Index(fields=['department', 'activity_date']),
        ]

    def __str__(self):
        return f"{self.department} - {self.activity_count} - {self.activity_date}"


class CheckInPattern(models.Model):
    """الگوهای ورود - برای Check-In Patterns"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='check_in_patterns', verbose_name='شرکت')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00-08:30"
    check_in_count = models.IntegerField(default=0, verbose_name='تعداد ورود')
    pattern_date = models.DateField(verbose_name='تاریخ')
    is_peak_time = models.BooleanField(default=False, verbose_name='زمان پیک')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "الگوی ورود"
        verbose_name_plural = "الگوهای ورود"
        unique_together = ['company', 'time_slot', 'pattern_date']
        ordering = ['pattern_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'pattern_date']),
            models.Index(fields=['time_slot', 'pattern_date']),
        ]

    def __str__(self):
        return f"{self.time_slot} - {self.check_in_count} - {self.pattern_date}"


class AbsenceReason(models.Model):
    """دلایل غیبت - برای Absence Reasons Breakdown"""
    class ReasonType(models.TextChoices):
        SICK_LEAVE = 'sick_leave', 'مرخصی استعلاجی'
        PAID_LEAVE = 'paid_leave', 'مرخصی با حقوق'
        UNPAID_LEAVE = 'unpaid_leave', 'مرخصی بدون حقوق'
        REMOTE_DAY = 'remote_day', 'روز دورکاری'
        NO_SHOW = 'no_show', 'عدم حضور / بدون عذر'
        VACATION = 'vacation', 'تعطیلات'
        PERSONAL = 'personal', 'شخصی'
        EMERGENCY = 'emergency', 'اضطراری'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='absence_reasons', verbose_name='شرکت')
    reason_type = models.CharField(max_length=30, choices=ReasonType.choices, verbose_name='نوع دلیل')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    absence_date = models.DateField(verbose_name='تاریخ')
    is_most_common = models.BooleanField(default=False, verbose_name='رایج‌ترین')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دلیل غیبت"
        verbose_name_plural = "دلایل غیبت"
        unique_together = ['company', 'reason_type', 'absence_date']
        ordering = ['-absence_date', '-count']
        indexes = [
            models.Index(fields=['company', 'absence_date']),
            models.Index(fields=['reason_type', 'absence_date']),
        ]

    def __str__(self):
        return f"{self.get_reason_type_display()} - {self.count} - {self.absence_date}"


class AbsenceTimeline(models.Model):
    """Timeline غیبت‌ها - برای Absence Timeline"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='absence_timelines', verbose_name='شرکت')
    timeline_date = models.DateField(verbose_name='تاریخ')
    time_slot = models.CharField(max_length=50, verbose_name='بازه زمانی')  # مثل "08:00", "10:00"
    absence_count = models.IntegerField(default=0, verbose_name='تعداد غیبت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "Timeline غیبت"
        verbose_name_plural = "Timeline غیبت‌ها"
        unique_together = ['company', 'timeline_date', 'time_slot']
        ordering = ['timeline_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'timeline_date']),
            models.Index(fields=['time_slot', 'timeline_date']),
        ]

    def __str__(self):
        return f"{self.timeline_date} - {self.time_slot} - {self.absence_count}"


class EmployeeDocument(models.Model):
    """مدل اسناد کارمند - برای تب Documents (Document Type, Description, Issue Date, Expiry Date, Document No, Issued At, Remarks)"""
    class DocumentType(models.TextChoices):
        PASSPORT = 'passport', 'پاسپورت'
        ID_CARD = 'id_card', 'کارت شناسایی'
        VISA = 'visa', 'ویزا'
        WORK_PERMIT = 'work_permit', 'مجوز کار'
        CONTRACT = 'contract', 'قرارداد'
        CERTIFICATE = 'certificate', 'گواهینامه'
        DEGREE = 'degree', 'مدرک تحصیلی'
        TRAINING = 'training', 'گواهی آموزش'
        OTHER = 'other', 'سایر'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_documents', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents', verbose_name='کارمند')
    document_type = models.CharField(max_length=30, choices=DocumentType.choices, verbose_name='نوع سند')
    title = models.CharField(max_length=200, null=True, blank=True, verbose_name='عنوان سند')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات/Description')
    document_file = models.FileField(upload_to='employees/documents/', null=True, blank=True, verbose_name='فایل سند')
    issue_date = models.DateField(null=True, blank=True, verbose_name='تاریخ صدور/Issue Date')
    expiry_date = models.DateField(null=True, blank=True, verbose_name='تاریخ انقضا/Expiry Date')
    issue_authority = models.CharField(max_length=200, null=True, blank=True, verbose_name='مرجع صدور')
    issued_at_country = models.CharField(max_length=100, null=True, blank=True, verbose_name='کشور صدور/Issued At')
    document_number = models.CharField(max_length=100, null=True, blank=True, verbose_name='شماره سند/Document No')
    remarks = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها/Remarks')
    is_verified = models.BooleanField(default=False, verbose_name='تأیید شده')
    verified_by = models.ForeignKey('CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, 
                                  related_name='verified_documents', verbose_name='تأیید کننده')
    verified_at = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ تأیید')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "سند کارمند"
        verbose_name_plural = "اسناد کارمند"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'employee', 'document_type']),
            models.Index(fields=['expiry_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_document_type_display()} - {self.title}"


class EmployeeFamily(models.Model):
    """مدل خانواده کارمند - برای تب Family (Relation Type, Desc, Relative Name, Relative Date Of Birth)"""
    class RelationshipType(models.TextChoices):
        SPOUSE = 'spouse', 'همسر'
        WIFE = 'wife', 'همسر (زن)'
        HUSBAND = 'husband', 'همسر (مرد)'
        CHILD = 'child', 'فرزند'
        PARENT = 'parent', 'والد'
        FATHER = 'father', 'پدر'
        MOTHER = 'mother', 'مادر'
        SIBLING = 'sibling', 'خواهر/برادر'
        BROTHER = 'brother', 'برادر'
        SISTER = 'sister', 'خواهر'
        OTHER = 'other', 'سایر'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_families', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='family_members', verbose_name='کارمند')
    relationship_type = models.CharField(max_length=20, choices=RelationshipType.choices, verbose_name='نوع رابطه/Relation Type')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات/Desc')
    full_name = models.CharField(max_length=200, verbose_name='نام کامل/Relative Name')
    date_of_birth = models.DateField(null=True, blank=True, verbose_name='تاریخ تولد/Relative Date Of Birth')
    nationality = models.CharField(max_length=100, null=True, blank=True, verbose_name='ملیت')
    passport_number = models.CharField(max_length=50, null=True, blank=True, verbose_name='شماره پاسپورت')
    visa_number = models.CharField(max_length=50, null=True, blank=True, verbose_name='شماره ویزا')
    visa_expiry_date = models.DateField(null=True, blank=True, verbose_name='تاریخ انقضای ویزا')
    phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن')
    email = models.EmailField(null=True, blank=True, verbose_name='ایمیل')
    address = models.TextField(null=True, blank=True, verbose_name='آدرس')
    is_dependent = models.BooleanField(default=True, verbose_name='وابسته')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "عضو خانواده"
        verbose_name_plural = "اعضای خانواده"
        ordering = ['relationship_type', 'full_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'relationship_type']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_relationship_type_display()} - {self.full_name}"


class EmployeeEducation(models.Model):
    """مدل تحصیلات و آموزش کارمند - برای تب Education/Training"""
    class EducationType(models.TextChoices):
        DEGREE = 'degree', 'مدرک تحصیلی'
        CERTIFICATE = 'certificate', 'گواهینامه'
        TRAINING = 'training', 'دوره آموزشی'
        WORKSHOP = 'workshop', 'کارگاه'
        SEMINAR = 'seminar', 'سمینار'
        OTHER = 'other', 'سایر'

    class EducationLevel(models.TextChoices):
        HIGH_SCHOOL = 'high_school', 'دبیرستان'
        DIPLOMA = 'diploma', 'دیپلم'
        ASSOCIATE = 'associate', 'فوق دیپلم'
        BACHELOR = 'bachelor', 'لیسانس'
        MASTER = 'master', 'فوق لیسانس'
        PHD = 'phd', 'دکترا'
        PROFESSIONAL = 'professional', 'حرفه‌ای'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_educations', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='educations', verbose_name='کارمند')
    education_type = models.CharField(max_length=20, choices=EducationType.choices, verbose_name='نوع')
    education_level = models.CharField(max_length=20, choices=EducationLevel.choices, null=True, blank=True, verbose_name='سطح')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    institution_name = models.CharField(max_length=200, verbose_name='نام مؤسسه')
    country = models.CharField(max_length=100, null=True, blank=True, verbose_name='کشور')
    field_of_study = models.CharField(max_length=200, null=True, blank=True, verbose_name='رشته تحصیلی')
    degree_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام مدرک')
    start_date = models.DateField(null=True, blank=True, verbose_name='تاریخ شروع')
    end_date = models.DateField(null=True, blank=True, verbose_name='تاریخ پایان')
    completion_date = models.DateField(null=True, blank=True, verbose_name='تاریخ تکمیل')
    grade = models.CharField(max_length=50, null=True, blank=True, verbose_name='نمره/درجه')
    gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True, verbose_name='معدل')
    certificate_file = models.FileField(upload_to='employees/education/', null=True, blank=True, verbose_name='فایل گواهینامه')
    remarks = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها/Remarks')
    is_verified = models.BooleanField(default=False, verbose_name='تأیید شده')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تحصیلات/آموزش کارمند"
        verbose_name_plural = "تحصیلات/آموزش‌های کارمند"
        ordering = ['-end_date', '-start_date']
        indexes = [
            models.Index(fields=['company', 'employee', 'education_type']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_education_type_display()} - {self.institution_name}"


class EmployeeExperience(models.Model):
    """مدل سوابق کاری کارمند - برای تب Experience (Work Experience)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_experiences', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='experiences', verbose_name='کارمند')
    company_name = models.CharField(max_length=200, verbose_name='نام شرکت')
    position = models.CharField(max_length=200, verbose_name='سمت/Designation')
    place = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان/Place')
    job_description = models.TextField(null=True, blank=True, verbose_name='توضیحات شغل')
    start_date = models.DateField(verbose_name='تاریخ شروع/From')
    end_date = models.DateField(null=True, blank=True, verbose_name='تاریخ پایان/To')
    is_current_job = models.BooleanField(default=False, verbose_name='شغل فعلی')
    location = models.CharField(max_length=200, null=True, blank=True, verbose_name='مکان')
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='حقوق ناخالص/Gross Salary')
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='حقوق خالص/Net Salary')
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name='حقوق (قدیمی - برای سازگاری)')
    duration_months = models.IntegerField(null=True, blank=True, verbose_name='مدت (ماه)')
    remarks = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها/Remarks')
    reason_for_leaving = models.TextField(null=True, blank=True, verbose_name='دلیل ترک کار')
    supervisor_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام سرپرست')
    supervisor_contact = models.CharField(max_length=200, null=True, blank=True, verbose_name='اطلاعات تماس سرپرست')
    reference_letter = models.FileField(upload_to='employees/experience/', null=True, blank=True, verbose_name='نامه معرفی')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "سابقه کاری"
        verbose_name_plural = "سوابق کاری"
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['company', 'employee', 'start_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.position} at {self.company_name}"

    @property
    def duration(self):
        """محاسبه مدت کار به صورت خودکار"""
        if self.start_date and self.end_date:
            from dateutil.relativedelta import relativedelta
            delta = relativedelta(self.end_date, self.start_date)
            return f"{delta.years * 12 + delta.months} ماه"
        elif self.start_date and self.is_current_job:
            from dateutil.relativedelta import relativedelta
            from django.utils import timezone
            delta = relativedelta(timezone.now().date(), self.start_date)
            return f"{delta.years * 12 + delta.months} ماه (جاری)"
        return None


class EmployeeLanguage(models.Model):
    """مدل زبان‌های شناخته شده کارمند - برای تب Experience (Languages Known)"""
    class ProficiencyLevel(models.TextChoices):
        BEGINNER = 'beginner', 'مبتدی'
        ELEMENTARY = 'elementary', 'مقدماتی'
        INTERMEDIATE = 'intermediate', 'متوسط'
        ADVANCED = 'advanced', 'پیشرفته'
        NATIVE = 'native', 'زبان مادری'
        FLUENT = 'fluent', 'مسلط'

    class SkillType(models.TextChoices):
        READING = 'reading', 'خواندن'
        WRITING = 'writing', 'نوشتن'
        SPEAKING = 'speaking', 'صحبت کردن'
        LISTENING = 'listening', 'شنیدن'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_languages', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='languages', verbose_name='کارمند')
    language_name = models.CharField(max_length=100, verbose_name='نام زبان')
    proficiency_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, verbose_name='سطح تسلط')
    reading_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True, verbose_name='سطح خواندن')
    writing_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True, verbose_name='سطح نوشتن')
    speaking_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True, verbose_name='سطح صحبت کردن')
    listening_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True, verbose_name='سطح شنیدن')
    is_native = models.BooleanField(default=False, verbose_name='زبان مادری')
    certificate_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام گواهینامه')
    certificate_file = models.FileField(upload_to='employees/languages/', null=True, blank=True, verbose_name='فایل گواهینامه')
    certificate_date = models.DateField(null=True, blank=True, verbose_name='تاریخ دریافت گواهینامه')
    remarks = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها/Remarks')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "زبان کارمند"
        verbose_name_plural = "زبان‌های کارمند"
        unique_together = ['company', 'employee', 'language_name']
        ordering = ['-is_native', 'language_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'language_name']),
            models.Index(fields=['proficiency_level']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.language_name} ({self.get_proficiency_level_display()})"


class EmployeePhoto(models.Model):
    """مدل عکس‌های کارمند - برای تب Photos (Upload Face Sides)"""
    class PhotoType(models.TextChoices):
        PROFILE = 'profile', 'پروفایل'
        ID_CARD = 'id_card', 'کارت شناسایی'
        PASSPORT = 'passport', 'پاسپورت'
        VISA = 'visa', 'ویزا'
        OFFICIAL = 'official', 'رسمی'
        CASUAL = 'casual', 'غیررسمی'
        FACE_FRONT = 'face_front', 'چهره روبرو'
        FACE_LEFT = 'face_left', 'چهره چپ'
        FACE_RIGHT = 'face_right', 'چهره راست'
        FACE_ANGLE = 'face_angle', 'چهره زاویه‌دار'
        OTHER = 'other', 'سایر'

    class FaceSide(models.TextChoices):
        FRONT = 'front', 'روبرو'
        LEFT = 'left', 'چپ'
        RIGHT = 'right', 'راست'
        ANGLE_45_LEFT = 'angle_45_left', 'زاویه 45 درجه چپ'
        ANGLE_45_RIGHT = 'angle_45_right', 'زاویه 45 درجه راست'
        UP = 'up', 'بالا'
        DOWN = 'down', 'پایین'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_photos', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='photos', verbose_name='کارمند')
    photo_type = models.CharField(max_length=20, choices=PhotoType.choices, default=PhotoType.PROFILE, verbose_name='نوع عکس')
    face_side = models.CharField(max_length=20, choices=FaceSide.choices, null=True, blank=True, verbose_name='سمت چهره')
    photo = models.ImageField(upload_to='employees/photos/', verbose_name='عکس', help_text='حداکثر 2MB')
    thumbnail = models.ImageField(upload_to='employees/photos/thumbnails/', null=True, blank=True, verbose_name='تصویر کوچک')
    file_size = models.IntegerField(null=True, blank=True, verbose_name='حجم فایل (بایت)', help_text='حداکثر 2MB')
    is_primary = models.BooleanField(default=False, verbose_name='عکس اصلی')
    is_approved = models.BooleanField(default=False, verbose_name='تأیید شده')
    is_for_face_recognition = models.BooleanField(default=False, verbose_name='برای تشخیص چهره')
    face_recognition_quality_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='امتیاز کیفیت تشخیص چهره')
    approved_by = models.ForeignKey('CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='approved_employee_photos', verbose_name='تأیید کننده')
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ تأیید')
    taken_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان ثبت')
    camera_id = models.CharField(max_length=100, null=True, blank=True, verbose_name='شناسه دوربین')
    upload_progress = models.IntegerField(default=0, verbose_name='درصد آپلود', help_text='0-100')
    order_index = models.IntegerField(default=0, verbose_name='ترتیب نمایش', help_text='برای مرتب‌سازی تصاویر')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "عکس کارمند"
        verbose_name_plural = "عکس‌های کارمند"
        ordering = ['order_index', '-is_primary', '-created_at']
        indexes = [
            models.Index(fields=['company', 'employee', 'photo_type']),
            models.Index(fields=['is_primary', 'is_approved']),
            models.Index(fields=['is_for_face_recognition', 'face_side']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_photo_type_display()}"

    def save(self, *args, **kwargs):
        if self.photo:
            self.file_size = self.photo.size
        super().save(*args, **kwargs)


class EmployeeEmergencyContact(models.Model):
    """مدل تماس‌های اضطراری کارمند - برای تب Details"""
    class RelationshipType(models.TextChoices):
        SPOUSE = 'spouse', 'همسر'
        PARENT = 'parent', 'والد'
        SIBLING = 'sibling', 'خواهر/برادر'
        CHILD = 'child', 'فرزند'
        FRIEND = 'friend', 'دوست'
        RELATIVE = 'relative', 'فامیل'
        OTHER = 'other', 'سایر'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_emergency_contacts', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='emergency_contacts', verbose_name='کارمند')
    person_name = models.CharField(max_length=200, verbose_name='نام شخص')
    mobile_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره موبایل')
    email_id = models.EmailField(null=True, blank=True, verbose_name='ایمیل')
    relationship = models.CharField(max_length=20, choices=RelationshipType.choices, null=True, blank=True, verbose_name='نوع رابطه')
    phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن')
    address = models.TextField(null=True, blank=True, verbose_name='آدرس')
    is_primary = models.BooleanField(default=False, verbose_name='تماس اصلی')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت‌ها')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تماس اضطراری کارمند"
        verbose_name_plural = "تماس‌های اضطراری کارمند"
        ordering = ['-is_primary', 'person_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'is_primary']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.person_name} ({self.get_relationship_display() if self.relationship else 'N/A'})"


class EmployeeDetails(models.Model):
    """مدل جزئیات اضافی کارمند - برای تب Details"""
    class SalaryMethod(models.TextChoices):
        MONTHLY = 'monthly', 'ماهانه'
        WEEKLY = 'weekly', 'هفتگی'
        DAILY = 'daily', 'روزانه'
        HOURLY = 'hourly', 'ساعتی'

    class DisbursementMethod(models.TextChoices):
        BANK = 'bank', 'بانک'
        CASH = 'cash', 'نقدی'
        CHEQUE = 'cheque', 'چک'
        TRANSFER = 'transfer', 'انتقال'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_details', verbose_name='شرکت')
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='details', verbose_name='کارمند')
    
    # Local Contact Details
    personal_phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='تلفن شخصی')
    office_phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='تلفن دفتر')
    direct_extension_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره مستقیم/اکستنشن')
    residence_phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن محل سکونت')
    personal_email = models.EmailField(null=True, blank=True, verbose_name='ایمیل شخصی')
    office_email = models.EmailField(null=True, blank=True, verbose_name='ایمیل دفتر')
    local_address = models.TextField(null=True, blank=True, verbose_name='آدرس محلی')
    residence_contact_full_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='نام کامل تماس محل سکونت')
    spouse_phone_number = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن همسر')
    
    # Home Country Contact Details
    home_country_phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن کشور اصلی')
    home_country_mobile = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره موبایل کشور اصلی')
    home_country_spouse_phone = models.CharField(max_length=20, null=True, blank=True, verbose_name='شماره تلفن همسر (کشور اصلی)')
    home_country_address = models.TextField(null=True, blank=True, verbose_name='آدرس کشور اصلی')
    
    # Wage Protection System (WPS)
    wps_personal_number = models.CharField(max_length=50, null=True, blank=True, verbose_name='شماره شخصی WPS')
    
    # Salary Options
    salary_method = models.CharField(max_length=20, choices=SalaryMethod.choices, null=True, blank=True, verbose_name='روش حقوق')
    disbursement_method = models.CharField(max_length=20, choices=DisbursementMethod.choices, null=True, blank=True, verbose_name='روش پرداخت')
    
    # Job Costing
    labor_hourly_cost_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name='نرخ هزینه ساعتی نیروی کار')
    
    # Overtime Percentages
    normal_ot_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, verbose_name='درصد اضافه کاری عادی')
    holiday_ot_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, verbose_name='درصد اضافه کاری تعطیلات')
    
    # Employee Bank Account Details
    company_bank = models.CharField(max_length=200, null=True, blank=True, verbose_name='بانک شرکت')
    employee_bank = models.CharField(max_length=200, null=True, blank=True, verbose_name='بانک کارمند')
    employee_bank_account = models.CharField(max_length=100, null=True, blank=True, verbose_name='شماره حساب بانکی کارمند')
    
    # Options
    stop_salary_processing = models.BooleanField(default=False, verbose_name='توقف پردازش حقوق')
    employee_with_overtime = models.BooleanField(default=False, verbose_name='کارمند با اضافه کاری')
    time_attendance_required = models.BooleanField(default=True, verbose_name='نیاز به حضور و غیاب')
    
    # Integration With Financials
    gl_code = models.CharField(max_length=50, null=True, blank=True, verbose_name='کد GL')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "جزئیات کارمند"
        verbose_name_plural = "جزئیات کارمندان"
        indexes = [
            models.Index(fields=['company', 'employee']),
        ]

    def __str__(self):
        return f"جزئیات {self.employee.full_name}"

