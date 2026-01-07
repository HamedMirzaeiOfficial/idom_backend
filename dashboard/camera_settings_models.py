"""
مدل‌های مربوط به تنظیمات دوربین و ویدیو
"""
from django.db import models
from organization.models import Company
from .camera_models import Camera


class CameraSettings(models.Model):
    """تنظیمات دوربین - برای Camera Settings Modal (Camera Name, Channel Number, Camera Type, Status, Resolution, Frame Rate, RTSP URL)"""
    class Resolution(models.TextChoices):
        HD_720P = '720p', '720p (1280*720)'
        FULL_HD_1080P = '1080p', '1080p (1920*1080)'
        UHD_4K = '4k', '4K (3840*2160)'
        SD_480P = '480p', '480p (640*480)'
        CUSTOM = 'custom', 'سفارشی'

    class FrameRate(models.TextChoices):
        FPS_15 = '15', '15 FPS'
        FPS_30 = '30', '30 FPS'
        FPS_60 = '60', '60 FPS'
        FPS_120 = '120', '120 FPS'
        CUSTOM = 'custom', 'سفارشی'

    class Quality(models.TextChoices):
        LOW = 'low', 'پایین'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'
        ULTRA = 'ultra', 'فوق‌العاده'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_settings', verbose_name='شرکت')
    camera = models.OneToOneField(Camera, on_delete=models.CASCADE, related_name='settings', verbose_name='دوربین')
    resolution = models.CharField(max_length=20, choices=Resolution.choices, default=Resolution.FULL_HD_1080P, verbose_name='رزولوشن')
    custom_resolution_width = models.IntegerField(null=True, blank=True, verbose_name='عرض سفارشی')
    custom_resolution_height = models.IntegerField(null=True, blank=True, verbose_name='ارتفاع سفارشی')
    frame_rate = models.CharField(max_length=20, choices=FrameRate.choices, default=FrameRate.FPS_30, verbose_name='نرخ فریم')
    custom_frame_rate = models.IntegerField(null=True, blank=True, verbose_name='نرخ فریم سفارشی')
    quality = models.CharField(max_length=20, choices=Quality.choices, default=Quality.HIGH, verbose_name='کیفیت')
    bitrate = models.IntegerField(null=True, blank=True, verbose_name='Bitrate (kbps)')
    brightness = models.IntegerField(default=50, verbose_name='روشنایی (0-100)')
    contrast = models.IntegerField(default=50, verbose_name='کنتراست (0-100)')
    saturation = models.IntegerField(default=50, verbose_name='اشباع رنگ (0-100)')
    auto_focus = models.BooleanField(default=True, verbose_name='فوکوس خودکار')
    night_vision = models.BooleanField(default=False, verbose_name='دید در شب')
    motion_detection = models.BooleanField(default=True, verbose_name='تشخیص حرکت')
    audio_enabled = models.BooleanField(default=False, verbose_name='فعال بودن صدا')
    recording_enabled = models.BooleanField(default=True, verbose_name='فعال بودن ضبط')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات دوربین"
        verbose_name_plural = "تنظیمات دوربین‌ها"
        indexes = [
            models.Index(fields=['company', 'camera']),
            models.Index(fields=['is_default']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_resolution_display()} @ {self.get_frame_rate_display()}"

    @property
    def effective_resolution(self):
        """رزولوشن مؤثر"""
        if self.resolution == self.Resolution.CUSTOM and self.custom_resolution_width and self.custom_resolution_height:
            return f"{self.custom_resolution_width}x{self.custom_resolution_height}"
        return self.get_resolution_display()

    @property
    def effective_frame_rate(self):
        """نرخ فریم مؤثر"""
        if self.frame_rate == self.FrameRate.CUSTOM and self.custom_frame_rate:
            return f"{self.custom_frame_rate} FPS"
        return self.get_frame_rate_display()


class VideoSettings(models.Model):
    """تنظیمات پخش ویدیو - برای Video Player"""
    class PlaybackQuality(models.TextChoices):
        AUTO = 'auto', 'خودکار'
        LOW = 'low', 'پایین'
        MEDIUM = 'medium', 'متوسط'
        HIGH = 'high', 'بالا'
        ORIGINAL = 'original', 'اصلی'

    class PlaybackSpeed(models.TextChoices):
        SPEED_0_25 = '0.25', '0.25x'
        SPEED_0_5 = '0.5', '0.5x'
        SPEED_0_75 = '0.75', '0.75x'
        SPEED_1 = '1', '1x (عادی)'
        SPEED_1_25 = '1.25', '1.25x'
        SPEED_1_5 = '1.5', '1.5x'
        SPEED_2 = '2', '2x'
        SPEED_4 = '4', '4x'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='video_settings', verbose_name='شرکت')
    user = models.ForeignKey('dashboard.CompanyUser', on_delete=models.CASCADE, related_name='video_settings', 
                            verbose_name='کاربر')
    playback_quality = models.CharField(max_length=20, choices=PlaybackQuality.choices, 
                                       default=PlaybackQuality.AUTO, verbose_name='کیفیت پخش')
    playback_speed = models.CharField(max_length=10, choices=PlaybackSpeed.choices, 
                                      default=PlaybackSpeed.SPEED_1, verbose_name='سرعت پخش')
    autoplay = models.BooleanField(default=False, verbose_name='پخش خودکار')
    loop = models.BooleanField(default=False, verbose_name='تکرار')
    muted = models.BooleanField(default=False, verbose_name='بی‌صدا')
    show_controls = models.BooleanField(default=True, verbose_name='نمایش کنترل‌ها')
    show_timeline = models.BooleanField(default=True, verbose_name='نمایش Timeline')
    enable_fullscreen = models.BooleanField(default=True, verbose_name='فعال بودن Fullscreen')
    enable_picture_in_picture = models.BooleanField(default=False, verbose_name='فعال بودن Picture-in-Picture')
    default_volume = models.IntegerField(default=50, verbose_name='صدا پیش‌فرض (0-100)')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "تنظیمات ویدیو"
        verbose_name_plural = "تنظیمات ویدیو"
        unique_together = ['company', 'user']
        indexes = [
            models.Index(fields=['company', 'user']),
        ]

    def __str__(self):
        return f"{self.user.user.username if self.user else 'N/A'} - {self.get_playback_quality_display()} @ {self.get_playback_speed_display()}"


class CameraPreset(models.Model):
    """Preset تنظیمات دوربین - برای ذخیره تنظیمات از پیش تعریف شده"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_presets', verbose_name='شرکت')
    name = models.CharField(max_length=100, verbose_name='نام Preset')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    resolution = models.CharField(max_length=20, choices=CameraSettings.Resolution.choices, verbose_name='رزولوشن')
    frame_rate = models.CharField(max_length=20, choices=CameraSettings.FrameRate.choices, verbose_name='نرخ فریم')
    quality = models.CharField(max_length=20, choices=CameraSettings.Quality.choices, verbose_name='کیفیت')
    brightness = models.IntegerField(default=50, verbose_name='روشنایی')
    contrast = models.IntegerField(default=50, verbose_name='کنتراست')
    saturation = models.IntegerField(default=50, verbose_name='اشباع رنگ')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض')
    is_shared = models.BooleanField(default=False, verbose_name='اشتراک‌گذاری شده')
    created_by = models.ForeignKey('dashboard.CompanyUser', on_delete=models.SET_NULL, null=True,
                                  related_name='created_camera_presets', verbose_name='ایجاد کننده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "Preset دوربین"
        verbose_name_plural = "Preset دوربین‌ها"
        unique_together = ['company', 'name']
        indexes = [
            models.Index(fields=['company', 'is_default']),
            models.Index(fields=['is_shared']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"

