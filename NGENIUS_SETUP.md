# راهنمای تنظیمات N-Genius Payment Gateway

این فایل راهنمای تنظیمات N-Genius برای پرداخت‌های خودکار ماهیانه است.

## تنظیمات در settings.py

برای استفاده از N-Genius، باید تنظیمات زیر را به فایل `core/settings.py` اضافه کنید:

```python
# N-Genius Payment Gateway Settings
NGENIUS_API_KEY = 'your-api-key-here'  # API Key از پنل N-Genius
NGENIUS_OUTLET_ID = 'your-outlet-id-here'  # Outlet ID از پنل N-Genius
NGENIUS_BASE_URL = 'https://api-gateway.sandbox.ngenius-payments.com'  # برای Sandbox
# NGENIUS_BASE_URL = 'https://api-gateway.ngenius-payments.com'  # برای Production
NGENIUS_WEBHOOK_SECRET = 'your-webhook-secret-here'  # Secret برای تأیید webhook
NGENIUS_SANDBOX = True  # True برای تست، False برای Production
SITE_URL = 'https://yourdomain.com'  # URL سایت برای redirect بعد از پرداخت
```

## مراحل راه‌اندازی

### 1. ایجاد حساب در N-Genius

1. به [N-Genius Online](https://online.ngenius-payments.com/) بروید
2. یک حساب Sandbox برای تست ایجاد کنید
3. API Key و Outlet ID را از پنل دریافت کنید

### 2. تنظیم Webhook

1. در پنل N-Genius، به بخش Webhooks بروید
2. URL زیر را به عنوان Webhook URL اضافه کنید:
   ```
   https://yourdomain.com/api/dashboard/payment/webhook/
   ```
3. Event Types را انتخاب کنید:
   - `payment.completed`
   - `payment.captured`
   - `payment.failed`
   - `payment.declined`

### 3. استفاده از N-Genius Web SDK

برای امنیت، Tokenization (ذخیره کارت) باید در سمت کلاینت انجام شود. از N-Genius Web SDK استفاده کنید:

```html
<!-- در template پرداخت -->
<script src="https://cdn.ngenius-payments.com/web-sdk/ngenius-web-sdk.js"></script>
<script>
    // Initialize N-Genius SDK
    const ngenius = new NGenius({
        apiKey: '{{ ngenius_api_key }}',
        outletId: '{{ ngenius_outlet_id }}'
    });
    
    // Tokenize card
    ngenius.tokenize({
        cardNumber: cardNumber,
        expiryMonth: expiryMonth,
        expiryYear: expiryYear,
        cvv: cvv,
        cardholderName: cardholderName
    }).then(function(token) {
        // ارسال token به سرور
        savePaymentMethod(token);
    });
</script>
```

### 4. پرداخت خودکار ماهیانه

برای پرداخت‌های خودکار ماهیانه:

1. کاربر کارت خود را اضافه می‌کند (Card on File)
2. Token کارت در `PaymentMethod` ذخیره می‌شود
3. در تاریخ `next_billing_date`، سیستم به صورت خودکار پرداخت را انجام می‌دهد
4. از `NGeniusPaymentService.create_payment()` با `payment_token` استفاده کنید

### 5. ایجاد Job برای پرداخت خودکار

برای پرداخت خودکار، یک Celery Task یا Django Management Command ایجاد کنید:

```python
# dashboard/management/commands/process_recurring_payments.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from dashboard.payment_models import UserSubscription, PaymentTransaction
from dashboard.payment_service import NGeniusPaymentService

class Command(BaseCommand):
    def handle(self, *args, **options):
        # پیدا کردن اشتراک‌هایی که باید پرداخت شوند
        subscriptions = UserSubscription.objects.filter(
            status__in=['active', 'trial'],
            auto_renew=True,
            next_billing_date__lte=timezone.now(),
            payment_method__isnull=False
        )
        
        payment_service = NGeniusPaymentService()
        
        for subscription in subscriptions:
            # ایجاد پرداخت
            result = payment_service.create_payment(
                amount=subscription.amount,
                currency=subscription.currency,
                order_reference=f"RENEW-{subscription.id}-{timezone.now().strftime('%Y%m%d')}",
                payment_token=subscription.payment_method.token,
                customer_email=subscription.user.email,
                customer_name=subscription.user.get_full_name() or subscription.user.username
            )
            
            if result.get('success'):
                # ایجاد تراکنش
                transaction = PaymentTransaction.objects.create(
                    company=subscription.company,
                    user=subscription.user,
                    subscription=subscription,
                    payment_method=subscription.payment_method,
                    transaction_type=PaymentTransaction.TransactionType.RENEWAL,
                    status=PaymentTransaction.TransactionStatus.PROCESSING,
                    amount=subscription.amount,
                    currency=subscription.currency,
                    ngenius_order_id=result.get('order_id'),
                    ngenius_payment_id=result.get('payment_id'),
                    ngenius_reference=result.get('reference')
                )
                
                # بروزرسانی تاریخ پرداخت بعدی
                if subscription.billing_cycle == 'monthly':
                    subscription.next_billing_date = timezone.now() + timedelta(days=30)
                elif subscription.billing_cycle == 'quarterly':
                    subscription.next_billing_date = timezone.now() + timedelta(days=90)
                elif subscription.billing_cycle == 'yearly':
                    subscription.next_billing_date = timezone.now() + timedelta(days=365)
                subscription.save()
```

سپس این command را به صورت دوره‌ای اجرا کنید (مثلا با cron):

```bash
# هر روز ساعت 2 صبح
0 2 * * * cd /path/to/project && python manage.py process_recurring_payments
```

## مستندات N-Genius

- [N-Genius Documentation](https://docs.ngenius-payments.com/)
- [Card on File (Tokenization)](https://docs.ngenius-payments.com/card-on-file)
- [Direct API](https://docs.ngenius-payments.com/direct-api)
- [Webhooks](https://docs.ngenius-payments.com/webhooks)

## نکات مهم

1. **امنیت**: هرگز اطلاعات کارت را در سرور ذخیره نکنید. از Tokenization استفاده کنید.
2. **Webhook**: همیشه webhook را تأیید کنید (با استفاده از `NGENIUS_WEBHOOK_SECRET`).
3. **Sandbox**: قبل از Production، حتما در Sandbox تست کنید.
4. **Error Handling**: همیشه خطاها را handle کنید و به کاربر اطلاع دهید.
5. **Logging**: تمام تراکنش‌ها را log کنید برای debugging.

## تست

برای تست:

1. از Sandbox استفاده کنید
2. کارت‌های تست N-Genius را استفاده کنید
3. Webhook را با ngrok یا مشابه تست کنید
4. پرداخت خودکار را با یک تاریخ نزدیک تست کنید

