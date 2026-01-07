from django.db import models
from django.contrib.auth import get_user_model
from organization.models import Company

User = get_user_model()


class SupportTicketCategory(models.Model):
    """دسته‌بندی تیکت‌های پشتیبانی"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='support_categories',
                               null=True, blank=True, verbose_name='شرکت',
                               help_text='اگر خالی باشد، دسته عمومی است')
    name = models.CharField(max_length=200, verbose_name='نام دسته',
                           help_text='مثال: Technical Issue, Billing Issue, Feature Request')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "دسته تیکت پشتیبانی"
        verbose_name_plural = "دسته‌های تیکت پشتیبانی"
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        return self.name


class SupportTicket(models.Model):
    """تیکت‌های پشتیبانی"""
    class TicketStatus(models.TextChoices):
        OPEN = 'open', 'Open'
        PENDING = 'pending', 'Pending'
        CLOSED = 'closed', 'Closed'
        RESOLVED = 'resolved', 'Resolved'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        URGENT = 'urgent', 'Urgent'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='support_tickets',
                               verbose_name='شرکت')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets',
                            verbose_name='کاربر')
    ticket_id = models.CharField(max_length=50, unique=True, verbose_name='Ticket ID',
                                 help_text='مثال: #24518, #887546652')
    subject = models.CharField(max_length=500, verbose_name='Subject',
                              help_text='مثال: Login issue on dashboard')
    category = models.ForeignKey(SupportTicketCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='tickets', verbose_name='Category',
                                 help_text='مثال: Technical Issue')
    description = models.TextField(verbose_name='Description',
                                   help_text='توضیحات کامل مشکل')
    status = models.CharField(max_length=20, choices=TicketStatus.choices,
                             default=TicketStatus.OPEN, verbose_name='Status',
                             help_text='Open, Pending, Closed, Resolved')
    priority = models.CharField(max_length=20, choices=Priority.choices,
                                default=Priority.MEDIUM, verbose_name='Priority')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='assigned_tickets', verbose_name='Assigned To',
                                   help_text='کاربر پشتیبانی مسئول')
    unread_count = models.IntegerField(default=0, verbose_name='Unread Count',
                                      help_text='تعداد پیام‌های خوانده نشده (مثال: 2)')
    is_resolved = models.BooleanField(default=False, verbose_name='Resolved',
                                     help_text='Mark As Resolved')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='Resolved At')
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='resolved_tickets', verbose_name='Resolved By')
    closed_at = models.DateTimeField(null=True, blank=True, verbose_name='Closed At')
    closed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='closed_tickets', verbose_name='Closed By')
    last_updated = models.DateTimeField(auto_now=True, verbose_name='Last Updated')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "تیکت پشتیبانی"
        verbose_name_plural = "تیکت‌های پشتیبانی"
        ordering = ['-last_updated', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'status']),
            models.Index(fields=['status', '-last_updated']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['ticket_id']),
        ]

    def __str__(self):
        return f"{self.ticket_id} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            # Generate unique ticket ID
            import random
            self.ticket_id = f"#{random.randint(100000, 999999)}"
        super().save(*args, **kwargs)


class SupportTicketMessage(models.Model):
    """پیام‌های چت تیکت پشتیبانی"""
    class MessageType(models.TextChoices):
        USER = 'user', 'User'
        SUPPORT = 'support', 'Support'
        SYSTEM = 'system', 'System'

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages',
                              verbose_name='تیکت')
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='sent_ticket_messages', verbose_name='فرستنده')
    message_type = models.CharField(max_length=20, choices=MessageType.choices,
                                   default=MessageType.USER, verbose_name='نوع پیام',
                                   help_text='User, Support, System')
    content = models.TextField(verbose_name='محتوا',
                              help_text='متن پیام')
    is_read = models.BooleanField(default=False, verbose_name='خوانده شده')
    read_at = models.DateTimeField(null=True, blank=True, verbose_name='زمان خواندن')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "پیام تیکت"
        verbose_name_plural = "پیام‌های تیکت"
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['ticket', 'created_at']),
            models.Index(fields=['sender', 'is_read']),
            models.Index(fields=['message_type', 'created_at']),
        ]

    def __str__(self):
        return f"Message - {self.ticket.ticket_id} - {self.created_at}"


class SupportTicketAttachment(models.Model):
    """فایل‌های ضمیمه تیکت"""
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='attachments',
                              verbose_name='تیکت')
    message = models.ForeignKey(SupportTicketMessage, on_delete=models.CASCADE, null=True, blank=True,
                               related_name='attachments', verbose_name='پیام',
                               help_text='اگر خالی باشد، فایل مربوط به تیکت است')
    file = models.FileField(upload_to='support/attachments/', verbose_name='فایل',
                           help_text='Supported formats: Images, PDF, Word (max 10MB)')
    file_name = models.CharField(max_length=500, verbose_name='نام فایل',
                                help_text='مثال: login issue.png')
    file_size = models.IntegerField(verbose_name='حجم فایل (bytes)')
    file_type = models.CharField(max_length=100, verbose_name='نوع فایل',
                                help_text='مثال: image/png, application/pdf')
    is_uploaded = models.BooleanField(default=False, verbose_name='آپلود شده',
                                     help_text='وضعیت آپلود فایل')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "ضمیمه تیکت"
        verbose_name_plural = "ضمیمه‌های تیکت"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', '-created_at']),
            models.Index(fields=['message']),
        ]

    def __str__(self):
        return f"{self.file_name} - {self.ticket.ticket_id}"


class SupportTicketActivity(models.Model):
    """فعالیت‌های تیکت (Mark As Resolved, Close Ticket, Delete Ticket, etc.)"""
    class ActivityType(models.TextChoices):
        CREATED = 'created', 'Created'
        UPDATED = 'updated', 'Updated'
        STATUS_CHANGED = 'status_changed', 'Status Changed'
        ASSIGNED = 'assigned', 'Assigned'
        RESOLVED = 'resolved', 'Resolved'
        CLOSED = 'closed', 'Closed'
        REOPENED = 'reopened', 'Reopened'
        DELETED = 'deleted', 'Deleted'
        MESSAGE_ADDED = 'message_added', 'Message Added'
        ATTACHMENT_ADDED = 'attachment_added', 'Attachment Added'

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='activities',
                             verbose_name='تیکت')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                            related_name='ticket_activities', verbose_name='کاربر')
    activity_type = models.CharField(max_length=30, choices=ActivityType.choices,
                                    verbose_name='نوع فعالیت')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='اطلاعات اضافی',
                               help_text='اطلاعات اضافی فعالیت')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = "فعالیت تیکت"
        verbose_name_plural = "فعالیت‌های تیکت"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['activity_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.ticket.ticket_id}"

