"""
مدل‌های مربوط به Exceptions & Approvals
"""
from django.db import models
from organization.models import Company


class ApprovalCategory(models.Model):
    """دسته‌بندی‌های Exceptions & Approvals"""
    class CategoryType(models.TextChoices):
        EMPLOYEES = 'employees', 'Employees'
        ALL_PICTURES = 'all_pictures', 'All Pictures'
        UNKNOWN_REMAINS = 'unknown_remains', 'Unknown Remains'
        UNCONFIRMED_IMAGES = 'unconfirmed_images', 'Unconfirmed Images'
        CONFIRMED_IMAGES = 'confirmed_images', 'Confirmed Images'
        INACTIVE_IMAGES = 'inactive_images', 'Inactive Images'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='approval_categories', verbose_name='شرکت')
    category_type = models.CharField(max_length=30, choices=CategoryType.choices, verbose_name='نوع دسته')
    count = models.IntegerField(default=0, verbose_name='تعداد')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته‌بندی تأیید"
        verbose_name_plural = "دسته‌بندی‌های تأیید"
        unique_together = ['company', 'category_type']
        ordering = ['order', 'category_type']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['category_type']),
        ]

    def __str__(self):
        return f"{self.get_category_type_display()} - {self.count}"


class ImageApproval(models.Model):
    """تصاویر در Exceptions & Approvals - برای Employees, All Pictures, Unconfirmed Images, Confirmed Images, Inactive Images"""
    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        APPROVED = 'approved', 'تأیید شده'
        REJECTED = 'rejected', 'رد شده'
        UNCONFIRMED = 'unconfirmed', 'Unconfirmed'
        CONFIRMED = 'confirmed', 'Confirmed'
        INACTIVE = 'inactive', 'Inactive'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='image_approvals', verbose_name='شرکت')
    employee = models.ForeignKey('dashboard.Employee', on_delete=models.CASCADE, related_name='image_approvals', null=True, blank=True, verbose_name='کارمند')
    doc_no = models.CharField(max_length=100, verbose_name='Doc No')
    docno = models.CharField(max_length=100, null=True, blank=True, verbose_name='DocNo')
    image = models.ImageField(upload_to='approvals/images/', null=True, blank=True, verbose_name='Image')
    image_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر')
    image_second = models.ImageField(upload_to='approvals/images/', null=True, blank=True, verbose_name='Image (Second Column)')
    image_url_second = models.URLField(null=True, blank=True, verbose_name='لینک تصویر دوم')
    name = models.CharField(max_length=200, null=True, blank=True, verbose_name='Name')
    designation = models.CharField(max_length=200, null=True, blank=True, verbose_name='Designation')
    working_location = models.CharField(max_length=200, null=True, blank=True, verbose_name='Working Location')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='image_approvals', verbose_name='Camera')
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Accuracy (%)')
    quality = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Quality (%)')
    first_login_time = models.TimeField(null=True, blank=True, verbose_name='First')
    last_login_time = models.TimeField(null=True, blank=True, verbose_name='Last')
    date_time = models.DateTimeField(null=True, blank=True, verbose_name='Date Time')
    data_set_count = models.IntegerField(default=0, verbose_name='Data Set Count')
    pending_image_count = models.IntegerField(default=0, verbose_name='Pending Image')
    approved_count = models.IntegerField(default=0, verbose_name='Approved Count')
    status = models.CharField(max_length=20, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING, verbose_name='وضعیت')
    approved_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='approved_images', verbose_name='تأیید کننده')
    confirmed_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='confirmed_images', verbose_name='Confirmed By')
    rejected_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='rejected_images', verbose_name='رد کننده')
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان تأیید')
    confirmed_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان تأیید (Confirmed)')
    rejected_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان رد')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تأیید تصویر"
        verbose_name_plural = "تأیید تصاویر"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status', '-created_at']),
            models.Index(fields=['employee', 'status']),
            models.Index(fields=['doc_no', 'docno']),
            models.Index(fields=['working_location']),
            models.Index(fields=['camera', 'status']),
            models.Index(fields=['designation', 'status']),
            models.Index(fields=['date_time', 'status']),
        ]

    def __str__(self):
        return f"{self.name or self.doc_no} - {self.get_status_display()}"


class UnknownRemain(models.Model):
    """Unknown Remains - برای تصاویر ناشناس"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='unknown_remains', verbose_name='شرکت')
    doc_no = models.CharField(max_length=100, verbose_name='Doc No')
    image = models.ImageField(upload_to='approvals/unknown/', null=True, blank=True, verbose_name='Image')
    image_url = models.URLField(null=True, blank=True, verbose_name='لینک تصویر')
    similar_employee = models.ForeignKey('dashboard.Employee', on_delete=models.SET_NULL, null=True, blank=True,
                                        related_name='unknown_remains', verbose_name='Similar Employee')
    camera = models.ForeignKey('dashboard.Camera', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='unknown_remains', verbose_name='Camera')
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Accuracy (%)')
    quality = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Quality (%)')
    borderline = models.IntegerField(default=0, verbose_name='Borderline')
    date_time = models.DateTimeField(verbose_name='Date Time')
    docno = models.CharField(max_length=100, null=True, blank=True, verbose_name='DocNo')
    is_approved = models.BooleanField(default=False, verbose_name='تأیید شده')
    is_rejected = models.BooleanField(default=False, verbose_name='رد شده')
    approved_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='approved_unknown_remains', verbose_name='تأیید کننده')
    rejected_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='rejected_unknown_remains', verbose_name='رد کننده')
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان تأیید')
    rejected_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان رد')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "Unknown Remain"
        verbose_name_plural = "Unknown Remains"
        ordering = ['-date_time']
        indexes = [
            models.Index(fields=['company', '-date_time']),
            models.Index(fields=['similar_employee', 'accuracy']),
            models.Index(fields=['camera', '-date_time']),
            models.Index(fields=['doc_no', 'docno']),
        ]

    def __str__(self):
        return f"Unknown - {self.doc_no} - {self.date_time}"


class ImageFilter(models.Model):
    """فیلترهای تصویر - برای Filters Modal"""
    class FilterCategory(models.TextChoices):
        APPEARANCE = 'appearance', 'Appearance Filters'
        CLOTHING = 'clothing', 'Clothing Filters'
        ACCESSORIES = 'accessories', 'Accessories Filters'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='image_filters', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='image_filters', verbose_name='کاربر')
    filter_category = models.CharField(max_length=20, choices=FilterCategory.choices, verbose_name='دسته فیلتر')
    filter_name = models.CharField(max_length=200, verbose_name='نام فیلتر')
    filter_value = models.JSONField(null=True, blank=True, verbose_name='مقدار فیلتر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر تصویر"
        verbose_name_plural = "فیلترهای تصویر"
        indexes = [
            models.Index(fields=['company', 'user', 'filter_category']),
            models.Index(fields=['is_active', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_filter_category_display()} - {self.filter_name}"


class AppearanceFilter(models.Model):
    """فیلترهای Appearance - برای Appearance Filters"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='appearance_filters', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='appearance_filters', verbose_name='کاربر')
    filter_type = models.CharField(max_length=100, verbose_name='نوع فیلتر')
    filter_value = models.JSONField(null=True, blank=True, verbose_name='مقدار فیلتر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر Appearance"
        verbose_name_plural = "فیلترهای Appearance"
        indexes = [
            models.Index(fields=['company', 'user', 'is_active']),
        ]

    def __str__(self):
        return f"Appearance - {self.filter_type}"


class ClothingFilter(models.Model):
    """فیلترهای Clothing - برای Clothing Filters (Black, White, Blue, Red, Custom Color Picker)"""
    class ClothingColor(models.TextChoices):
        BLACK = 'black', 'Black'
        WHITE = 'white', 'White'
        BLUE = 'blue', 'Blue'
        RED = 'red', 'Red'
        CUSTOM = 'custom', 'Custom Color Picker'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='clothing_filters', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='clothing_filters', verbose_name='کاربر')
    color = models.CharField(max_length=20, choices=ClothingColor.choices, verbose_name='رنگ')
    custom_color_hex = models.CharField(max_length=7, null=True, blank=True, verbose_name='رنگ سفارشی (Hex)', help_text='مثال: #E89623')
    custom_color_r = models.IntegerField(null=True, blank=True, verbose_name='R (0-255)', help_text='مثال: 232')
    custom_color_g = models.IntegerField(null=True, blank=True, verbose_name='G (0-255)', help_text='مثال: 150')
    custom_color_b = models.IntegerField(null=True, blank=True, verbose_name='B (0-255)', help_text='مثال: 35')
    is_selected = models.BooleanField(default=False, verbose_name='انتخاب شده')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر Clothing"
        verbose_name_plural = "فیلترهای Clothing"
        indexes = [
            models.Index(fields=['company', 'user', 'color', 'is_selected']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        if self.color == self.ClothingColor.CUSTOM and self.custom_color_hex:
            return f"Clothing - Custom ({self.custom_color_hex})"
        return f"Clothing - {self.get_color_display()}"


class AccessoriesFilter(models.Model):
    """فیلترهای Accessories - برای Accessories Filters (Mask, Without Mask, Glasses, Helmet, Hat/Cap)"""
    class AccessoryType(models.TextChoices):
        MASK = 'mask', 'Mask'
        WITHOUT_MASK = 'without_mask', 'Without Mask'
        GLASSES = 'glasses', 'Glasses'
        HELMET = 'helmet', 'Helmet'
        HAT_CAP = 'hat_cap', 'Hat / Cap'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='accessories_filters', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='accessories_filters', verbose_name='کاربر')
    accessory_type = models.CharField(max_length=20, choices=AccessoryType.choices, verbose_name='نوع اکسسوری')
    is_selected = models.BooleanField(default=False, verbose_name='انتخاب شده')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلتر Accessories"
        verbose_name_plural = "فیلترهای Accessories"
        indexes = [
            models.Index(fields=['company', 'user', 'accessory_type', 'is_selected']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"Accessories - {self.get_accessory_type_display()}"

