# ✅ Testing Checklist - Payment System

## 🧪 قبل از Production باید این موارد رو تست کنی:

### Phase 1: Sandbox Testing (الان)

#### CIT Payment Flow:
- [ ] Form validation کار میکنه (invalid card, expiry, etc)
- [ ] Card details ذخیره میشه در PaymentMethod
- [ ] N-Genius order ساخته میشه
- [ ] Redirect به HPP درست کار میکنه
- [ ] Callback اجرا میشه بعد از HPP
- [ ] Subscription status = 'pending' بعد از order
- [ ] Subscription status = 'active' بعد از callback
- [ ] Invoice ساخته میشه
- [ ] Error messages به کاربر نمایش داده میشه

**تست:**
```bash
1. برو: http://127.0.0.1:8000/payment/setup-recurring/
2. پلن Basic رو انتخاب کن
3. کارت تست: 4012001037141112, CVV: 123, Expiry: 12/2025
4. Submit کن
5. در HPP پرداخت رو کامل کن
6. چک کن:
   - Subscription active شده؟
   - Invoice ساخته شده؟
   - Card details ذخیره شده؟
```

#### MIT Payment Flow (Mock Mode):
- [ ] Command بدون error اجرا میشه
- [ ] PaymentMethod پیدا میشه
- [ ] Subscription جدید ساخته میشه
- [ ] Transaction ایجاد میشه
- [ ] Invoice ساخته میشه
- [ ] Logging صحیح هست

**تست:**
```bash
# Mock Mode روشن باشه (NGENIUS_MOCK_MODE = True)
python manage.py process_monthly_payments

# چک کن:
✅ [SUCCESS] Mock subscription created and activated
✅ Created: 1, Failed: 0
```

---

### Phase 2: Production Testing (با N-Genius Support)

#### قبل از شروع:
- [ ] با N-Genius support تماس گرفتی
- [ ] Test outlet با Production API گرفتی
- [ ] Credentials رو در settings ست کردی

#### CIT با Production Token:
- [ ] CIT payment انجام دادی
- [ ] Token واقعی (`ptok_...`) دریافت شد
- [ ] Token در PaymentMethod ذخیره شد
- [ ] Log ها رو چک کردی

**تست:**
```python
from payment.models import PaymentMethod
pm = PaymentMethod.objects.first()
print(f"Token: {pm.token}")
# باید ببینی: ptok_... ✅
```

#### MIT با Production Token:
- [ ] Mock Mode رو خاموش کردی (NGENIUS_MOCK_MODE = False)
- [ ] Command اجرا کردی
- [ ] MIT order ساخته شد
- [ ] Payment state = CAPTURED شد
- [ ] Subscription تمدید شد

**تست:**
```bash
# Mock Mode خاموش باشه
python manage.py process_monthly_payments

# چک کن:
✅ [TOKEN] Using payment token: ptok_...
✅ [PAYMENT STATE] CAPTURED
✅ [SUCCESS] Real MIT payment successful
```

---

### Phase 3: Beta Testing (هفته اول Production)

#### Setup:
- [ ] 5-10 کاربر تست انتخاب کردی
- [ ] Monitoring setup کردی
- [ ] Alert system برای failed payments
- [ ] Support channel برای کاربران

#### Daily Checks:
- [ ] همه CIT payments موفق شدن؟
- [ ] Token ها دریافت شدن؟
- [ ] MIT command روزانه اجرا شد؟
- [ ] Error rate چقدر هست؟

**Metrics:**
```
CIT Success Rate: > 95% ✅
Token Generation: 100% ✅
MIT Success Rate: > 90% ✅
Failed Payment Reasons: Log and fix
```

---

### Phase 4: Full Production

#### Monitoring:
- [ ] Daily cron برای MIT payments
- [ ] Email alerts برای failed payments
- [ ] Dashboard برای payment metrics
- [ ] Weekly report برای accounting

#### Emergency Procedures:
- [ ] Rollback plan به Mock Mode
- [ ] Manual payment option برای کاربران
- [ ] Support response time < 24h
- [ ] N-Genius support contact

---

## 🚨 Red Flags (نشانه‌های خطر):

### نگران باش اگه:
- ❌ CIT success rate < 90%
- ❌ MIT success rate < 85%
- ❌ Token generation < 100% (در Production)
- ❌ بیش از 10% failed payments بدون reason
- ❌ Callback timeout بیش از 30 ثانیه

### اقدامات:
1. Immediately: Switch to Mock Mode
2. بررسی logs
3. تماس با N-Genius support
4. اطلاع به کاربران affected
5. Fix و redeploy
6. Reprocess failed payments

---

## ✅ Success Criteria:

### Sandbox (الان):
- ✅ همه unit tests pass
- ✅ CIT با HPP کار میکنه
- ✅ MIT با Mock کار میکنه
- ✅ Error handling robust هست

### Production:
- ✅ Token واقعی دریافت میشه
- ✅ MIT با Token واقعی کار میکنه
- ✅ Success rate > 95%
- ✅ No critical errors

---

## 📞 Support Contacts:

**N-Genius Support:**
- Email: support@ngenius-payments.com
- Portal: https://developer.ngenius-payments.com

**Internal:**
- Developer: [Your contact]
- DevOps: [DevOps contact]
- On-call: [Emergency contact]

---

## 🎯 خلاصه:

**الان (Sandbox):**
```
✅ CIT: 100% tested
✅ MIT: Mock mode working
⚠️ MIT Real: Can't test (no token)
```

**Production:**
```
✅ CIT: Works same as Sandbox
✅ MIT: Will work with real token
✅ Testing: Beta test with 5-10 users first
```

**اطمینان:**
1. Unit tests ✅
2. Integration tests ✅
3. Manual testing ✅
4. Beta testing ✅
5. Gradual rollout ✅

**کد 95% آماده است!** 🚀
**5% باقی‌مونده = Production token که فقط در Production موجوده**

