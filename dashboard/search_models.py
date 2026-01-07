"""
مدل‌های مربوط به سیستم جستجو
"""
from django.db import models
from organization.models import Company, CompanyUser


class SearchTag(models.Model):
    """مدل تگ‌های جستجو - برای فیلترهای By Tag"""
    class TagType(models.TextChoices):
        PEOPLE = 'people', 'افراد'
        DATE = 'date', 'تاریخ'
        LAST_CHECK_OUT = 'last_check_out', 'آخرین خروج'
        LAST_CHECK_IN = 'last_check_in', 'آخرین ورود'
        TEAM = 'team', 'تیم'
        DEPARTMENT = 'department', 'دپارتمان'
        STATUS = 'status', 'وضعیت'
        FACE = 'face', 'چهره'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='search_tags', verbose_name='شرکت')
    tag_type = models.CharField(max_length=30, choices=TagType.choices, verbose_name='نوع تگ')
    name = models.CharField(max_length=100, verbose_name='نام تگ')
    hint_text = models.CharField(max_length=200, null=True, blank=True, verbose_name='متن راهنما')
    search_field = models.CharField(max_length=100, verbose_name='فیلد جستجو')  # مثل 'name', 'employee_id', 'team'
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.IntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تگ جستجو"
        verbose_name_plural = "تگ‌های جستجو"
        ordering = ['order', 'tag_type', 'name']
        indexes = [
            models.Index(fields=['company', 'tag_type']),
            models.Index(fields=['is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_tag_type_display()} - {self.name}"


class SearchHistory(models.Model):
    """تاریخچه جستجو - برای بخش Recent Searches"""
    class SearchType(models.TextChoices):
        NAME = 'name', 'نام'
        ID = 'id', 'شناسه'
        TEAM = 'team', 'تیم'
        FACE = 'face', 'چهره'
        DATE = 'date', 'تاریخ'
        CHECK_IN = 'check_in', 'ورود'
        CHECK_OUT = 'check_out', 'خروج'
        GENERAL = 'general', 'عمومی'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='search_histories', verbose_name='شرکت')
    user = models.ForeignKey(CompanyUser, on_delete=models.CASCADE, related_name='search_histories', 
                            null=True, blank=True, verbose_name='کاربر')
    search_query = models.CharField(max_length=500, verbose_name='متن جستجو')
    search_type = models.CharField(max_length=20, choices=SearchType.choices, default=SearchType.GENERAL, verbose_name='نوع جستجو')
    tag = models.ForeignKey(SearchTag, on_delete=models.SET_NULL, null=True, blank=True,
                           related_name='search_histories', verbose_name='تگ')
    result_count = models.IntegerField(default=0, verbose_name='تعداد نتایج')
    is_successful = models.BooleanField(default=True, verbose_name='موفق')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP')
    user_agent = models.TextField(null=True, blank=True, verbose_name='User Agent')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "تاریخچه جستجو"
        verbose_name_plural = "تاریخچه جستجوها"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', '-created_at']),
            models.Index(fields=['search_type', '-created_at']),
            models.Index(fields=['tag', '-created_at']),
        ]

    def __str__(self):
        return f"{self.search_query} - {self.get_search_type_display()} - {self.created_at}"


class SavedSearch(models.Model):
    """جستجوهای ذخیره شده - برای ذخیره جستجوهای پرکاربرد"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='saved_searches', verbose_name='شرکت')
    user = models.ForeignKey(CompanyUser, on_delete=models.CASCADE, related_name='saved_searches', verbose_name='کاربر')
    name = models.CharField(max_length=200, verbose_name='نام جستجو')
    search_query = models.CharField(max_length=500, verbose_name='متن جستجو')
    search_filters = models.JSONField(default=dict, verbose_name='فیلترهای جستجو')
    is_shared = models.BooleanField(default=False, verbose_name='اشتراک‌گذاری شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "جستجوی ذخیره شده"
        verbose_name_plural = "جستجوهای ذخیره شده"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['company', 'user']),
            models.Index(fields=['is_shared']),
        ]

    def __str__(self):
        return f"{self.name} - {self.user.user.username if self.user else 'Unknown'}"

