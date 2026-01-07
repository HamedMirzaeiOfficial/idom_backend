"""
مدل‌های مربوط به Live Map
"""
from django.db import models
from organization.models import Company


class Map(models.Model):
    """مدل نقشه - برای Live Map (Add New Map Modal: Upload File, Select Area)"""
    class MapType(models.TextChoices):
        FLOOR_PLAN = 'floor_plan', 'نقشه طبقه'
        BUILDING = 'building', 'ساختمان'
        SITE = 'site', 'سایت'
        CUSTOM = 'custom', 'سفارشی'

    class SupportedFormat(models.TextChoices):
        PNG = 'png', 'PNG'
        JPG = 'jpg', 'JPG'
        JPEG = 'jpeg', 'JPEG'
        SVG = 'svg', 'SVG'
        PDF = 'pdf', 'PDF'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='maps', verbose_name='شرکت')
    area = models.ForeignKey('MapArea', on_delete=models.SET_NULL, null=True, blank=True, related_name='maps', verbose_name='Area مرتبط')
    name = models.CharField(max_length=200, verbose_name='نام نقشه')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    map_type = models.CharField(max_length=20, choices=MapType.choices, default=MapType.FLOOR_PLAN, verbose_name='نوع نقشه')
    floor_plan_image = models.ImageField(upload_to='maps/floor_plans/', null=True, blank=True, verbose_name='تصویر نقشه طبقه', help_text='Supported formats: PNG, JPG, ...')
    floor_plan_svg = models.TextField(null=True, blank=True, verbose_name='SVG نقشه')
    width = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='عرض (متر)')
    height = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='ارتفاع (متر)')
    scale = models.DecimalField(max_digits=10, decimal_places=4, default=1.0, verbose_name='مقیاس')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "نقشه"
        verbose_name_plural = "نقشه‌ها"
        ordering = ['-is_default', 'name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['map_type']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class MapArea(models.Model):
    """مدل Area - برای Area 1, Area 2, Area 3, etc."""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_areas', verbose_name='شرکت')
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='areas', verbose_name='نقشه')
    name = models.CharField(max_length=200, verbose_name='نام Area')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "Area نقشه"
        verbose_name_plural = "Areaهای نقشه"
        ordering = ['order', 'name']
        unique_together = ['map', 'name']
        indexes = [
            models.Index(fields=['company', 'map', 'is_active']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        return f"{self.name} - {self.map.name}"


class MapCamera(models.Model):
    """موقعیت دوربین روی نقشه - برای Drag cameras to the map (Camera Rotation & Range Modal)"""
    class AssignmentStatus(models.TextChoices):
        UNASSIGNED = 'unassigned', 'Unassigned'
        ASSIGNED = 'assigned', 'Assigned'
        PENDING = 'pending', 'Pending'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_cameras', verbose_name='شرکت')
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='cameras', verbose_name='نقشه')
    area = models.ForeignKey(MapArea, on_delete=models.SET_NULL, null=True, blank=True, related_name='cameras', verbose_name='Area')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.CASCADE, related_name='map_positions', verbose_name='دوربین')
    x_position = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='موقعیت X')
    y_position = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='موقعیت Y')
    rotation = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='چرخش (درجه)', help_text='Camera Rotation: 0°-360°')
    view_range = models.DecimalField(max_digits=5, decimal_places=2, default=15, verbose_name='View Range (متر)', help_text='Camera View Range: 5m-20m')
    view_range_min = models.DecimalField(max_digits=5, decimal_places=2, default=5, verbose_name='حداقل View Range (متر)')
    view_range_max = models.DecimalField(max_digits=5, decimal_places=2, default=20, verbose_name='حداکثر View Range (متر)')
    field_of_view_angle = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='زاویه Field of View (درجه)')
    icon_color = models.CharField(max_length=20, default='grey', verbose_name='رنگ آیکون')
    assignment_status = models.CharField(max_length=20, choices=AssignmentStatus.choices, default=AssignmentStatus.UNASSIGNED, verbose_name='وضعیت تخصیص')
    is_visible = models.BooleanField(default=True, verbose_name='قابل مشاهده')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "موقعیت دوربین روی نقشه"
        verbose_name_plural = "موقعیت‌های دوربین روی نقشه"
        unique_together = ['map', 'camera']
        indexes = [
            models.Index(fields=['company', 'map', 'area']),
            models.Index(fields=['camera', 'is_visible']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.map.name}"


class MapPerson(models.Model):
    """موقعیت افراد روی نقشه (Real-time) - شامل Unknown People"""
    class PersonStatus(models.TextChoices):
        ACTIVE = 'active', 'فعال'
        INACTIVE = 'inactive', 'غیرفعال'
        MOVING = 'moving', 'در حال حرکت'
        STATIONARY = 'stationary', 'ثابت'

    class PersonType(models.TextChoices):
        KNOWN_EMPLOYEE = 'known_employee', 'کارمند شناخته شده'
        UNKNOWN_PERSON = 'unknown_person', 'Unknown People'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_persons', verbose_name='شرکت')
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='persons', verbose_name='نقشه')
    area = models.ForeignKey(MapArea, on_delete=models.SET_NULL, null=True, blank=True, related_name='persons', verbose_name='Area')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.CASCADE, related_name='map_positions', null=True, blank=True, verbose_name='کارمند')
    person_type = models.CharField(max_length=20, choices=PersonType.choices, default=PersonType.KNOWN_EMPLOYEE, verbose_name='نوع فرد')
    unknown_person_id = models.CharField(max_length=100, null=True, blank=True, verbose_name='شناسه فرد ناشناس')
    x_position = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='موقعیت X')
    y_position = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='موقعیت Y')
    icon_color = models.CharField(max_length=20, default='red', verbose_name='رنگ آیکون')
    status = models.CharField(max_length=20, choices=PersonStatus.choices, default=PersonStatus.ACTIVE, verbose_name='وضعیت')
    detected_at = models.DateTimeField(verbose_name='زمان تشخیص')
    last_seen = models.DateTimeField(auto_now=True, verbose_name='آخرین مشاهده')
    camera_detected_by = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True, related_name='detected_persons', verbose_name='دوربین تشخیص دهنده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "موقعیت فرد روی نقشه"
        verbose_name_plural = "موقعیت‌های افراد روی نقشه"
        indexes = [
            models.Index(fields=['company', 'map', 'area', 'detected_at']),
            models.Index(fields=['employee', 'status', 'last_seen']),
            models.Index(fields=['camera_detected_by', 'detected_at']),
        ]

    def __str__(self):
        return f"{self.employee.full_name if self.employee else 'Unknown'} - {self.map.name}"


class MapFilter(models.Model):
    """فیلترهای نقشه - برای Filters Modal"""
    class FilterType(models.TextChoices):
        PERSON = 'person', 'Person'
        DEPARTMENT = 'department', 'Departments'
        WORKING_COMPANY = 'working_company', 'Working Company'
        COMPANY_WPS = 'company_wps', 'Company(WPS)'
        DESIGNATION = 'designation', 'Designation'
        VISA_DESIGNATION = 'visa_designation', 'Visa Designation'
        NATIONALITY = 'nationality', 'Nationality'
        RELIGION = 'religion', 'Religion'
        GRADE = 'grade', 'Grade'
        REPORTING_TO = 'reporting_to', 'Reporting To'
        CONTRACT_TYPE = 'contract_type', 'Contract Type'
        CATEGORY = 'category', 'Category'
        JOB_CATEGORY = 'job_category', 'Job Category'
        EMPLOYEE_SHIFT = 'employee_shift', 'Employee Shift'
        WORKING_LOCATION = 'working_location', 'Working Location'
        PROJECT = 'project', 'Project'
        PAY_GROUP = 'pay_group', 'Pay Group'
        JDID_VACANCY = 'jdid_vacancy', 'JDID/Vacancy'
        DISBURSEMENT = 'disbursement', 'Disbursement'

    class PersonFilterType(models.TextChoices):
        ALL_EMPLOYEES = 'all_employees', 'All Employees'
        SPECIFIC_EMPLOYEE = 'specific_employee', 'Specific Employee, Person'
        EMPLOYEE_GROUP = 'employee_group', 'Employee, Person Group'
        UNKNOWN_PEOPLE = 'unknown_people', 'Unknown People'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_filters', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='map_filters', verbose_name='کاربر')
    filter_type = models.CharField(max_length=30, choices=FilterType.choices, verbose_name='نوع فیلتر')
    person_filter_type = models.CharField(max_length=30, choices=PersonFilterType.choices, null=True, blank=True, verbose_name='نوع فیلتر Person')
    filter_value = models.JSONField(null=True, blank=True, verbose_name='مقدار فیلتر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر نقشه"
        verbose_name_plural = "فیلترهای نقشه"
        indexes = [
            models.Index(fields=['company', 'user', 'filter_type']),
            models.Index(fields=['is_active', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_filter_type_display()} - {self.user.user.username if self.user else 'N/A'}"


class MapViewSettings(models.Model):
    """تنظیمات View نقشه - برای Detailed Map View"""
    class ViewType(models.TextChoices):
        STANDARD = 'standard', 'Standard'
        DETAILED = 'detailed', 'Detailed Map View'
        SIMPLIFIED = 'simplified', 'Simplified'
        CUSTOM = 'custom', 'Custom'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_view_settings', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='map_view_settings', verbose_name='کاربر')
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='view_settings', null=True, blank=True, verbose_name='نقشه')
    view_type = models.CharField(max_length=20, choices=ViewType.choices, default=ViewType.STANDARD, verbose_name='نوع View')
    show_cameras = models.BooleanField(default=True, verbose_name='نمایش دوربین‌ها')
    show_persons = models.BooleanField(default=True, verbose_name='نمایش افراد')
    show_labels = models.BooleanField(default=True, verbose_name='نمایش برچسب‌ها')
    show_grid = models.BooleanField(default=False, verbose_name='نمایش Grid')
    zoom_level = models.DecimalField(max_digits=5, decimal_places=2, default=1.0, verbose_name='سطح Zoom')
    center_x = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='مرکز X')
    center_y = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='مرکز Y')
    settings_json = models.JSONField(null=True, blank=True, verbose_name='تنظیمات JSON')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات View نقشه"
        verbose_name_plural = "تنظیمات View نقشه‌ها"
        unique_together = ['company', 'user', 'map']
        indexes = [
            models.Index(fields=['company', 'user', 'view_type']),
        ]

    def __str__(self):
        return f"{self.get_view_type_display()} - {self.user.user.username if self.user else 'N/A'}"


class MapLayer(models.Model):
    """لایه‌های نقشه - برای مدیریت لایه‌های مختلف"""
    class LayerType(models.TextChoices):
        FLOOR_PLAN = 'floor_plan', 'نقشه طبقه'
        CAMERAS = 'cameras', 'دوربین‌ها'
        PERSONS = 'persons', 'افراد'
        ZONES = 'zones', 'مناطق'
        ANNOTATIONS = 'annotations', 'یادداشت‌ها'
        CUSTOM = 'custom', 'سفارشی'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='map_layers', verbose_name='شرکت')
    map = models.ForeignKey(Map, on_delete=models.CASCADE, related_name='layers', verbose_name='نقشه')
    name = models.CharField(max_length=200, verbose_name='نام لایه')
    layer_type = models.CharField(max_length=20, choices=LayerType.choices, verbose_name='نوع لایه')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_visible = models.BooleanField(default=True, verbose_name='قابل مشاهده')
    is_locked = models.BooleanField(default=False, verbose_name='قفل شده')
    opacity = models.DecimalField(max_digits=3, decimal_places=2, default=1.0, verbose_name='شفافیت (0-1)')
    data = models.JSONField(null=True, blank=True, verbose_name='داده‌های لایه')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "لایه نقشه"
        verbose_name_plural = "لایه‌های نقشه"
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'map', 'layer_type']),
            models.Index(fields=['is_visible', 'order']),
        ]

    def __str__(self):
        return f"{self.name} - {self.map.name}"

