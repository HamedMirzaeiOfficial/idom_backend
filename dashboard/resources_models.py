from django.db import models
from django.contrib.auth import get_user_model
from organization.models import Company

User = get_user_model()


class ResourceCategory(models.Model):
    """دسته‌بندی منابع (Articles, Privacy & Policy, Legal, etc.)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='resource_categories',
                               null=True, blank=True, verbose_name='شرکت',
                               help_text='اگر خالی باشد، دسته عمومی است')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                               related_name='children', verbose_name='دسته والد',
                               help_text='برای ساختار سلسله‌مراتبی (مثال: Resources > Articles)')
    name = models.CharField(max_length=200, verbose_name='نام دسته',
                           help_text='مثال: Articles, Privacy & Policy, Legal, Terms And Conditions, License, Documentation, Scenarios')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته منبع"
        verbose_name_plural = "دسته‌های منبع"
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'parent', 'is_active']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name


class ResourceArticle(models.Model):
    """مقالات منابع (How To Add Cameras, etc.)"""
    class TargetAudience(models.TextChoices):
        ALL = 'all', 'All'
        EMPLOYEES = 'employees', 'Employees'
        ADMINS = 'admins', 'Admins'
        MANAGERS = 'managers', 'Managers'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='resource_articles',
                                null=True, blank=True, verbose_name='شرکت',
                                help_text='اگر خالی باشد، مقاله عمومی است')
    category = models.ForeignKey(ResourceCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='articles', verbose_name='دسته',
                                 help_text='دسته‌بندی مقاله')
    section = models.ForeignKey(ResourceCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='section_articles', verbose_name='بخش',
                                help_text='بخش مقاله (مثال: Employees, Cameras)',
                                limit_choices_to={'parent__isnull': False})
    title = models.CharField(max_length=500, verbose_name='عنوان مقاله',
                            help_text='مثال: How To Add Cameras')
    slug = models.SlugField(max_length=500, unique=True, verbose_name='Slug')
    short_description = models.CharField(max_length=500, null=True, blank=True,
                                        verbose_name='توضیحات کوتاه',
                                        help_text='برای نمایش در کارت (مثال: Lorem ipsum dolor sit amet consectetur. Est libero sociis)')
    content = models.TextField(verbose_name='محتوای مقاله',
                              help_text='محتوای کامل مقاله')
    keywords = models.CharField(max_length=500, null=True, blank=True, verbose_name='کلمات کلیدی',
                               help_text='برای جستجو')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='authored_articles', verbose_name='نویسنده')
    target_audience = models.CharField(max_length=20, choices=TargetAudience.choices,
                                      default=TargetAudience.ALL, verbose_name='مخاطب هدف',
                                      help_text='مخاطب هدف مقاله')
    is_published = models.BooleanField(default=True, verbose_name='منتشر شده')
    view_count = models.IntegerField(default=0, verbose_name='تعداد بازدید')
    published_date = models.DateTimeField(null=True, blank=True, verbose_name='تاریخ انتشار')
    last_updated = models.DateTimeField(auto_now=True, verbose_name='آخرین بروزرسانی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "مقاله منبع"
        verbose_name_plural = "مقالات منبع"
        ordering = ['-published_date', '-created_at']
        indexes = [
            models.Index(fields=['company', 'category', 'is_published']),
            models.Index(fields=['section', 'is_published']),
            models.Index(fields=['target_audience', 'is_published']),
            models.Index(fields=['-published_date']),
            models.Index(fields=['-view_count']),
        ]

    def __str__(self):
        return self.title


class ResourceFAQ(models.Model):
    """سوالات متداول برای مقالات"""
    article = models.ForeignKey(ResourceArticle, on_delete=models.CASCADE, related_name='faqs',
                               verbose_name='مقاله')
    question = models.CharField(max_length=500, verbose_name='سوال',
                               help_text='مثال: How do I add a new NVR?')
    answer = models.TextField(verbose_name='پاسخ',
                             help_text='پاسخ کامل سوال')
    order = models.IntegerField(default=0, verbose_name='ترتیب',
                               help_text='ترتیب نمایش')
    is_expanded = models.BooleanField(default=False, verbose_name='باز شده',
                                     help_text='آیا به صورت پیش‌فرض باز باشد')
    view_count = models.IntegerField(default=0, verbose_name='تعداد بازدید')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "سوال متداول"
        verbose_name_plural = "سوالات متداول"
        ordering = ['order', 'question']
        indexes = [
            models.Index(fields=['article', 'order']),
        ]

    def __str__(self):
        return f"{self.question[:50]} - {self.article.title}"


class ResourceSearchLog(models.Model):
    """لاگ جستجو در منابع"""
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='resource_search_logs', verbose_name='شرکت')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='resource_search_logs', verbose_name='کاربر')
    search_query = models.CharField(max_length=500, verbose_name='عبارت جستجو')
    result_count = models.IntegerField(default=0, verbose_name='تعداد نتایج')
    is_successful = models.BooleanField(default=False, verbose_name='موفقیت‌آمیز',
                                       help_text='آیا نتیجه‌ای پیدا شد')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='آدرس IP')
    user_agent = models.TextField(null=True, blank=True, verbose_name='User Agent')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "لاگ جستجوی منبع"
        verbose_name_plural = "لاگ‌های جستجوی منبع"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['search_query', '-created_at']),
        ]

    def __str__(self):
        return f"{self.search_query} - {self.created_at}"

