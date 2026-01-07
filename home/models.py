from pydoc import replace

# from ckeditor_uploader.fields import RichTextUploadingField
from django.contrib.auth import get_user_model
from django.db import models
from django.template.defaultfilters import slugify

User = get_user_model()


class Plane(models.Model):
    class SpeedChoices(models.TextChoices):
        one = '1', 'one'
        two = '2', 'two'
        three = '3', 'three'
        four = '4', 'four'
        five = '5', 'five'

    class Customization(models.TextChoices):
        one = '1', 'one'
        two = '2', 'two'
        three = '3', 'three'
        four = '4', 'four'
        five = '5', 'five'


    class UIPlane(models.TextChoices):
        one = '1', 'اختصاصی نیست'
        three = '3', 'اختصاصی'
        six = '6', 'اختصاصی و حرفه ای'
        twelve = '12', 'کارشناسی شده و حرفه ای'

    name = models.CharField(max_length=300, verbose_name='اسم پلن')
    speed = models.CharField(max_length=8, choices=SpeedChoices, verbose_name='سرعت سایت')
    customization = models.CharField(max_length=8, choices=Customization, verbose_name='قابلیت سفارشی سازی')
    seo = models.BooleanField(default=True, verbose_name='سئو تکنیکال')
    custom_color = models.BooleanField(default=True, verbose_name='تغییر رنگ به سلیقه شما')
    backup = models.IntegerField(default=20, verbose_name='پشتیبانی')
    delivery_time = models.IntegerField(default=10, verbose_name='زمان اجرا')
    price = models.IntegerField(default=10000000, verbose_name='قیمت')
    meta_title = models.CharField(max_length=200, verbose_name='متا تایتل', null=True, blank=True)
    meta_description = models.TextField(verbose_name='متا دسکریپشن', null=True, blank=True)
    key_word = models.CharField(max_length=500, verbose_name='کلمات کلیدی', null=True, blank=True)
    slug = models.SlugField(allow_unicode=True, verbose_name='اسلاگ یو ار ال', null=True, blank=True)
    ui = models.CharField(max_length=20, choices=UIPlane, default=UIPlane.one, verbose_name='پلن رابط کاربری')
    description = models.TextField(verbose_name='توضیحات', null=True, blank=True)

    def __str__(self):
        return f'{self.name}'

    def save(self, *args, **kwargs):
        if not self.slug:
            print(10 * '*')
            self.slug = self.name.replace(' ', '-')
            print(self.name)
        super(Plane, self).save(*args, **kwargs)


    class Meta:
        verbose_name = "پلن"
        verbose_name_plural = "پلن ها"


class PlanVideo(models.Model):
    plane = models.OneToOneField(Plane, related_name='plane', on_delete=models.CASCADE, verbose_name='پلن')
    video = models.FileField(upload_to='media/', verbose_name='ویدئو')

    class Meta:
        verbose_name = "ویدئو"
        verbose_name_plural = "ویدئو ها"


class PlaneRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        IN_PROGRESS = 'in_progress', 'در حال بررسی'
        CONTACTED = 'contacted', 'تماس گرفته شده'
        COMPLETED = 'completed', 'تکمیل شده'
        CANCELLED = 'cancelled', 'لغو شده'

    plane = models.ForeignKey(Plane, on_delete=models.CASCADE, related_name='plane_requests', verbose_name='پلن')
    phone_number = models.CharField(max_length=11, verbose_name='شماره تلفن')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='وضعیت')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    def __str__(self):
        return f"{self.phone_number} - {self.plane.name}"

    class Meta:
        verbose_name = "درخواست پلن"
        verbose_name_plural = "درخواست های پلن"
        ordering = ['-created_at']


class ContactUs(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        READ = 'read', 'خوانده شده'
        REPLIED = 'replied', 'پاسخ داده شده'
        ARCHIVED = 'archived', 'بایگانی شده'

    fullname = models.CharField(max_length=120, verbose_name='نام و نام خانوادگی')
    phone_number = models.CharField(max_length=11, verbose_name='شماره تلفن')
    email = models.EmailField(null=True, blank=True, verbose_name='ایمیل')
    text = models.TextField(verbose_name='متن پیام')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='وضعیت')
    notes = models.TextField(null=True, blank=True, verbose_name='یادداشت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    def __str__(self):
        return f"{self.fullname} - {self.phone_number}"

    class Meta:
        verbose_name = "تماس با ما"
        verbose_name_plural = "تماس با ما"
        ordering = ['-created_at']


class Sample(models.Model):

    class SiteType(models.TextChoices):
        one = '1', 'شرکتی'
        two = '2', 'فروشگاه اینترنتی'
        three = '3', 'شرکتی'
        f = '4', 'آموزشی'
        s = '5', 'خدماتی'
        se = '6', 'شخصی'
        ehi = '7', 'لندینگ'
        nin = '8', 'وبلاگ'
        ten = '9', 'شبکه های اجتماعی'
        ele = '10', 'املاک'
        telw = '11', 'سازمانی'
        thre = '12', 'اداری'
        fourt = '13', 'دولتی'
        fiv = '14', 'خبری'
        sist = '15', 'ورزشی'


    name = models.CharField(max_length=300, verbose_name='نام سایت')
    english = models.CharField(max_length=300, verbose_name='نام سایت انگلیسی', null=True, blank=True)
    site_type = models.CharField(max_length=100, choices=SiteType, verbose_name='نوع سایت')
    url = models.URLField(verbose_name='آدرس سایت', null=True, blank=True)
    description = models.TextField(verbose_name='توضیحات')
    desktop_picture = models.ImageField(upload_to='media/samples/', verbose_name='عکس حالت دسکتاپ')
    phone_picture = models.ImageField(upload_to='media/samples/', verbose_name='عکس حالت گوشی')
    feature = models.CharField(max_length=10000, verbose_name='امکانات سایت', null=True, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "نمونه کار"
        verbose_name_plural = "نمونه کارها"


class Article(models.Model):
    title = models.CharField(max_length=300, verbose_name='عنوان مقاله')
    meta_title = models.CharField(max_length=200, verbose_name='متا تایتل', null=True, blank=True)
    meta_description = models.TextField(verbose_name='متا دسکریپشن', null=True, blank=True)
    key_word = models.CharField(max_length=500, verbose_name='کلمات کلیدی', null=True, blank=True)
    slug = models.SlugField(allow_unicode=True, verbose_name='اسلاگ یو ار ال',  null=True, blank=True)
    content = models.TextField(verbose_name='محتوای مقاله')
    image = models.ImageField(upload_to='media/article/', verbose_name='عکس')
    user = models.ForeignKey(User, on_delete=models.DO_NOTHING, related_name='articles')
    video = models.FileField(upload_to='video', verbose_name='ویدئو', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ آپدیت')


    def __str__(self):
        return f'{self.title}-{self.user.username}'

    def save(self, *args, **kwargs):
        if not self.slug:
            print(10 * '*')
            self.slug = self.title.replace(' ', '-')
            print(self.title)
        super(Article, self).save(*args, **kwargs)



    class Meta:
        verbose_name = "مقاله"
        verbose_name_plural = "مقاله ها"


class AboutUs(models.Model):
    text = models.TextField(verbose_name='متن')
    slug = models.SlugField(allow_unicode=True, null=True, blank=True, verbose_name='اسلاگ')

    def __str__(self):
        return self.text[:10]

    def save(self, *args, **kwargs):
        if not self.slug:
            print(10 * '*')
            self.slug = self.text.replace(' ', '-')
            print(self.text)
        super(AboutUs, self).save(*args, **kwargs)


    class Meta:
        verbose_name = "درباره ما"
        verbose_name_plural = "درباره ما"


class HeaderDiscount(models.Model):
    number = models.IntegerField(verbose_name='تخفیف')
    text = models.CharField(max_length=200, verbose_name='متن')
    desktop_image = models.ImageField(upload_to='images/', null=True, blank=True, verbose_name='عکس دسکتاپ')
    mobile_image = models.ImageField(upload_to='images/', null=True, blank=True, verbose_name='عکس موبایل')


    def __str__(self):
        return self.text

    class Meta:
        verbose_name = "تخفیف هدر"
        verbose_name_plural = "تخفیف هدر"


class FistPageVideo(models.Model):
    video = models.FileField(upload_to='first_page/')

    class Meta:
        verbose_name = "ویدئو صفحه اول"
        verbose_name_plural = "ویدئو صفحه اول"


class Tag(models.Model):
    plane = models.ForeignKey(Plane, on_delete=models.CASCADE, related_name='planes', null=True, blank=True, verbose_name='پلن')
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='articles', null=True, blank=True, verbose_name='مقاله')
    tag = models.CharField(max_length=200, verbose_name='تگ')

    def __str__(self):
        return self.tag

    class Meta:
        verbose_name = "تگ"
        verbose_name_plural = "تگ ها"




class TeamMember(models.Model):
    class Rolls(models.TextChoices):
        backend = 'برنامه نویس بک اند', 'Backend Developer'
        frontend = 'برنامه نویس فرانت اند', 'Frontend Developer'


    name = models.CharField(max_length=200, verbose_name='نام')
    image = models.ImageField(upload_to='members/', verbose_name='عکس')
    roll = models.CharField(max_length=20, verbose_name='نقش')
    instagram = models.CharField(max_length=500, verbose_name='لینک اینستاگرام', null=True, blank=True)
    telegram = models.CharField(max_length=500, verbose_name='لینک تلگرام', null=True, blank=True)
    linkedin = models.CharField(max_length=500, verbose_name='لینک لینکدین', null=True, blank=True)
    description = models.TextField(verbose_name='توضیحات')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "عضو تیم"
        verbose_name_plural = "اعضای تیم"



class PlaneQuestion(models.Model):
    plane = models.ForeignKey(Plane, related_name='plan_questions', on_delete=models.CASCADE, verbose_name='پلن')
    question = models.CharField(max_length=1000, verbose_name='سوال')
    answer = models.CharField(max_length=1000, verbose_name='جواب')

    def __str__(self):
        return self.question[:30]


    class Meta:
        verbose_name = "سوال پلن"
        verbose_name_plural = "سوال های پلن ها"

