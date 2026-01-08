# ⏰ راهنمای نصب Cron Job برای پرداخت‌های دوره‌ای

## 📋 خلاصه:

Command `process_monthly_payments` باید **هر ساعت** یک بار اجرا بشه تا:
- Subscription های در حال انقضا رو پیدا کنه
- پرداخت MIT رو خودکار انجام بده
- Subscription رو برای ماه بعد تمدید کنه
- Invoice بسازه

---

## 🪟 Windows (Task Scheduler)

### مرحله 1: ساخت Batch File

فایل `run_payments.bat` بساز:

```batch
@echo off
cd /d I:\codes_django\idom_backend
call env\Scripts\activate.bat
python manage.py process_monthly_payments >> logs\payments.log 2>&1
deactivate
```

### مرحله 2: Task Scheduler Setup

1. باز کردن Task Scheduler:
   - Windows + R
   - تایپ کن: `taskschd.msc`
   - Enter

2. ساخت Task جدید:
   - Action → Create Basic Task
   - Name: "Django Payment Processor"
   - Description: "Hourly subscription renewal"

3. Trigger:
   - Daily
   - Start: امروز
   - Repeat task every: **1 hour**
   - Duration: Indefinitely

4. Action:
   - Start a program
   - Program: `I:\codes_django\idom_backend\run_payments.bat`
   - Start in: `I:\codes_django\idom_backend`

5. Settings:
   - ✅ Allow task to be run on demand
   - ✅ Run task as soon as possible after a scheduled start is missed
   - ✅ If the task fails, restart every: 10 minutes

---

## 🐧 Linux/Unix (Crontab)

### مرحله 1: ویرایش Crontab

```bash
crontab -e
```

### مرحله 2: اضافه کردن Cron Job

برای **هر ساعت**:
```bash
0 * * * * cd /path/to/idom_backend && /path/to/env/bin/python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
```

برای **هر ساعت در ساعت‌های کاری** (8 صبح تا 8 شب):
```bash
0 8-20 * * * cd /path/to/idom_backend && /path/to/env/bin/python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
```

برای **هر 30 دقیقه**:
```bash
*/30 * * * * cd /path/to/idom_backend && /path/to/env/bin/python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
```

### فرمت Crontab:
```
* * * * * command
│ │ │ │ │
│ │ │ │ └─── Day of week (0-7, Sunday=0 or 7)
│ │ │ └───── Month (1-12)
│ │ └─────── Day of month (1-31)
│ └───────── Hour (0-23)
└─────────── Minute (0-59)
```

### مثال‌های بیشتر:

**هر روز ساعت 2 بامداد:**
```bash
0 2 * * * cd /path/to/idom_backend && /path/to/env/bin/python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
```

**هر 6 ساعت یکبار:**
```bash
0 */6 * * * cd /path/to/idom_backend && /path/to/env/bin/python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
```

---

## 🐳 Docker (Cron in Container)

### Dockerfile:
```dockerfile
FROM python:3.10

# Install cron
RUN apt-get update && apt-get install -y cron

# Copy project
WORKDIR /app
COPY . /app

# Install dependencies
RUN pip install -r requirements.txt

# Add cron job
RUN echo "0 * * * * cd /app && python manage.py process_monthly_payments >> /var/log/payments.log 2>&1" | crontab -

# Start cron
CMD ["cron", "-f"]
```

---

## ☁️ Cloud Platforms

### Heroku:
```bash
# Install Heroku Scheduler addon
heroku addons:create scheduler:standard

# Add task via dashboard:
# Command: python manage.py process_monthly_payments
# Frequency: Every hour
```

### AWS (CloudWatch Events):
```yaml
# EventBridge Rule
Rate expression: rate(1 hour)
Target: Lambda function or ECS task
```

### Google Cloud (Cloud Scheduler):
```bash
gcloud scheduler jobs create app-engine payment-processor \
  --schedule="0 * * * *" \
  --uri="https://your-app.appspot.com/run-payment-processor" \
  --http-method=POST
```

---

## 📊 Monitoring & Logging

### 1. Log File Setup

ساخت پوشه logs:
```bash
mkdir -p logs
touch logs/payments.log
```

### 2. Log Rotation (Linux)

فایل `/etc/logrotate.d/django-payments`:
```
/path/to/idom_backend/logs/payments.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 www-data www-data
    sharedscripts
    postrotate
        systemctl reload rsyslog > /dev/null 2>&1 || true
    endscript
}
```

### 3. Monitoring Script

فایل `monitor_payments.py`:
```python
import os
import django
from datetime import timedelta
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from payment.models import UserSubscription

# Check for overdue subscriptions
overdue = UserSubscription.objects.filter(
    status='active',
    auto_renew=True,
    next_billing_date__lt=timezone.now().date() - timedelta(days=1)
)

if overdue.count() > 0:
    print(f"⚠️ ALERT: {overdue.count()} overdue subscriptions!")
    for sub in overdue:
        print(f"  - {sub.company.name}: {sub.next_billing_date}")
    # Send email alert
else:
    print("✅ All subscriptions up to date")
```

---

## 🧪 تست Cron Job

### مرحله 1: اجرای دستی
```bash
python manage.py process_monthly_payments
```

خروجی باید باشه:
```
================================================================================
HOURLY SUBSCRIPTION RENEWAL PROCESSOR
Run at: 2026-01-08 15:30:00
================================================================================
Mode: MOCK
================================================================================

--------------------------------------------------------------------------------
PROCESSING SUBSCRIPTION RENEWALS
--------------------------------------------------------------------------------
[INFO] Found X subscriptions due for renewal
...
[SUMMARY]
  Total checked: X
  Success: X
  Failed: 0
  Skipped: 0
```

### مرحله 2: تست با Subscription آزمایشی

```python
# Create test subscription with past billing date
from payment.models import UserSubscription, PaymentMethod
from datetime import timedelta
from django.utils import timezone

sub = UserSubscription.objects.first()
sub.next_billing_date = timezone.now().date() - timedelta(days=1)
sub.save()

# Run command
python manage.py process_monthly_payments

# Check if renewed
sub.refresh_from_db()
print(f"New billing date: {sub.next_billing_date}")  # Should be ~30 days from now
```

---

## ⚠️ نکات مهم:

### 1. Timezone
مطمئن شو Django timezone صحیح تنظیم شده:
```python
# settings.py
USE_TZ = True
TIME_ZONE = 'Asia/Tehran'  # یا timezone خودت
```

### 2. Database Lock
اگه command طولانی اجرا میشه، از lock استفاده کن:
```python
import fcntl

def handle(self, *args, **options):
    lock_file = open('/tmp/payment_processor.lock', 'w')
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Process payments...
    except IOError:
        print("Another instance is running!")
        return
    finally:
        fcntl.flock(lock_file, fcntl.LOCK_UN)
```

### 3. Email Alerts برای Failed Payments
```python
from django.core.mail import send_mail

if fail_count > 0:
    send_mail(
        subject=f'Payment Failures: {fail_count}',
        message=f'{fail_count} payments failed. Check logs.',
        from_email='noreply@yourapp.com',
        recipient_list=['admin@yourapp.com'],
    )
```

---

## 📈 Success Metrics:

چک کن این metrics رو:
- ✅ Cron job هر ساعت اجرا میشه
- ✅ Subscription های due پیدا میشن
- ✅ Success rate > 95%
- ✅ Log files ساخته میشن
- ✅ Email alerts کار میکنن (برای failed payments)

---

## 🔧 Troubleshooting:

### Command اجرا نمیشه:
```bash
# Check permissions
chmod +x run_payments.bat  # Windows
chmod +x /path/to/script.sh  # Linux

# Check Python path
which python
/path/to/env/bin/python --version

# Check Django settings
python manage.py check
```

### Cron اجرا نمیشه:
```bash
# Check cron service
sudo systemctl status cron  # Linux

# Check cron logs
grep CRON /var/log/syslog  # Ubuntu
tail -f /var/log/cron  # CentOS

# Test manually
cd /path/to/project && /path/to/env/bin/python manage.py process_monthly_payments
```

### Database locked:
```bash
# Check for running processes
ps aux | grep process_monthly_payments

# Kill if needed
pkill -f process_monthly_payments
```

---

## ✅ Checklist نصب:

- [ ] Command دستی اجرا میشه
- [ ] Batch/Shell script ساخته شده
- [ ] Cron job/Task Scheduler تنظیم شده
- [ ] Log file path صحیح هست
- [ ] Timezone صحیح تنظیم شده
- [ ] Test subscription renewal موفق شد
- [ ] Monitoring setup شده
- [ ] Email alerts کار میکنه

---

**یادت نره:** بعد از هر تغییر در کد، server/cron رو restart کن! 🔄

