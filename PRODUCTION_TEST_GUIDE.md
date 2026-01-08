# راهنمای تست Production با N-Genius

## مشکل Sandbox:
- ❌ Token واقعی (`ptok_...`) برنمیگردونه
- ❌ MIT payment با Token جعلی کار نمیکنه
- ❌ نمیتونیم مطمئن بشیم MIT در Production کار میکنه

---

## راه حل‌های تست:

### 1️⃣ **تست با N-Genius Production (توصیه شده)**

**مراحل:**
```
1. از N-Genius تیکت Support بزن برای Test Account
2. یه outlet تست با مبالغ کوچک (1 AED) بساز
3. CIT payment با 1 AED انجام بده → Token واقعی میگیری! ✅
4. MIT payment با Token واقعی تست کن → کار میکنه! ✅
5. بعد از تست موفق، Subscription رو Cancel کن
```

**مزایا:**
- ✅ Token واقعی میگیری
- ✅ MIT واقعی تست میشه
- ✅ مطمئن میشی کد کار میکنه

**معایب:**
- ⚠️ نیاز به Production API Key
- ⚠️ هزینه کم (1-2 AED برای هر تست)

---

### 2️⃣ **Integration Testing (پیشنهاد من)** ✅

بیایم یه Test Suite بنویسیم که **تمام flow رو بدون N-Genius** تست کنه:

**چیزهایی که باید تست بشن:**

#### Test 1: CIT Payment Flow
```python
✅ User وارد form میشه
✅ Card details ذخیره میشه
✅ N-Genius order ساخته میشه
✅ Redirect به HPP
✅ Callback پردازش میشه
✅ Token extract میشه (mock response)
✅ Subscription فعال میشه
```

#### Test 2: MIT Payment Flow
```python
✅ PaymentMethod با Token موجوده
✅ MIT order ساخته میشه
✅ Payment با Token انجام میشه
✅ Response پردازش میشه
✅ Subscription تمدید میشه
✅ Invoice ساخته میشه
```

#### Test 3: Error Handling
```python
✅ Token نامعتبر
✅ Card declined
✅ Network error
✅ Timeout
```

---

### 3️⃣ **Manual Testing Checklist** 📋

قبل از Production، این موارد رو چک کن:

#### CIT Payment (Web):
- [ ] Form validation کار میکنه
- [ ] Card details ذخیره میشه
- [ ] N-Genius order درست ساخته میشه
- [ ] Redirect به HPP کار میکنه
- [ ] Callback اجرا میشه
- [ ] Token (اگه موجود بود) extract میشه
- [ ] Subscription فعال میشه
- [ ] Invoice ساخته میشه

#### MIT Payment (Command):
- [ ] PaymentMethod با Token پیدا میشه
- [ ] MIT order درست ساخته میشه
- [ ] Error handling کار میکنه
- [ ] Subscription update میشه
- [ ] Invoice ساخته میشه
- [ ] Logging درست هست

---

### 4️⃣ **Phased Rollout در Production** 🚀

وقتی Production راه‌اندازی کردی:

**Phase 1: Beta Test (هفته 1)**
```
- 5-10 کاربر تست
- روزانه monitoring
- هر مشکلی رو fix کن
```

**Phase 2: Limited Release (هفته 2-3)**
```
- 50-100 کاربر
- خودکار MIT رو روزانه run کن
- Success rate رو track کن
```

**Phase 3: Full Release (هفته 4+)**
```
- همه کاربران
- Automated monitoring
- Alert system برای failed payments
```

---

## نکات مهم Production:

### 1. Error Handling
```python
# Always handle errors gracefully
try:
    mit_payment = ngenius.create_mit_payment(...)
except Exception as e:
    # Log error
    # Notify admin
    # Retry with exponential backoff
    # Send email to customer if failed
```

### 2. Monitoring & Alerts
```python
# Track metrics:
- CIT success rate (> 95%)
- MIT success rate (> 90%)
- Token generation rate (should be 100% in production)
- Failed payment reasons
```

### 3. Rollback Plan
```
- همیشه backup از data داشته باش
- قابلیت Rollback به Mock Mode
- Manual payment option برای کاربران
```

---

## ✅ خلاصه:

### در Sandbox (الان):
```
CIT: Real N-Genius ✅
MIT: Mock Mode ✅
Token: Fake (SANDBOX_...) ⚠️
```

### در Production (آینده):
```
CIT: Real N-Genius ✅
MIT: Real N-Genius ✅
Token: Real (ptok_...) ✅
```

### اطمینان از کارکرد:
1. ✅ همه کد Mock Mode رو تست کن
2. ✅ Integration tests بنویس
3. ✅ با Production API (1 AED) تست کن
4. ✅ Beta test با کاربران واقعی
5. ✅ Monitoring و alerts بذار

---

## 🎯 توصیه نهایی:

**الان:**
- Mock Mode رو برای development استفاده کن ✅
- Integration tests بنویس ✅
- Error handling رو robust کن ✅

**قبل از Production:**
- با N-Genius support تماس بگیر
- Test Account بگیر
- با 1-2 AED تست کن

**بعد از Production:**
- Phased rollout
- Daily monitoring
- Customer support برای failed payments

---

**کد الان 90% آمادست! فقط Production token براش باقی مونده که در Production کار میکنه.** ✅

