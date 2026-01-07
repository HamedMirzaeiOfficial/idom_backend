"""
Service برای اتصال به N-Genius Payment Gateway
بر اساس مستندات: https://docs.ngenius-payments.com/
"""
import requests
import json
from django.conf import settings
from decimal import Decimal


class NGeniusPaymentService:
    """سرویس پرداخت N-Genius"""
    
    def __init__(self):
        # تنظیمات N-Genius از settings
        self.api_key = getattr(settings, 'NGENIUS_API_KEY', '')
        self.outlet_id = getattr(settings, 'NGENIUS_OUTLET_ID', '')
        self.base_url = getattr(settings, 'NGENIUS_BASE_URL', 'https://api-gateway.sandbox.ngenius-payments.com')
        self.webhook_secret = getattr(settings, 'NGENIUS_WEBHOOK_SECRET', '')
        self.is_sandbox = getattr(settings, 'NGENIUS_SANDBOX', True)
        
        if not self.api_key or not self.outlet_id:
            raise ValueError("N-Genius API Key and Outlet ID must be set in settings")
    
    def _get_headers(self):
        """Headers برای درخواست‌های API"""
        return {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/vnd.ni-payment.v2+json',
            'Accept': 'application/vnd.ni-payment.v2+json'
        }
    
    def _get_access_token(self):
        """
        دریافت Access Token از N-Genius
        برای احراز هویت درخواست‌های API
        """
        # در N-Genius معمولا API Key به عنوان Bearer Token استفاده می‌شود
        # اما اگر نیاز به OAuth باشد، این متد را پیاده‌سازی کنید
        return self.api_key
    
    def create_payment(self, amount, currency, order_reference, payment_token=None,
                      customer_email=None, customer_name=None, return_url=None):
        """
        ایجاد پرداخت جدید
        
        Args:
            amount: مبلغ پرداخت (Decimal)
            currency: واحد پول (IRR, USD, AED, etc.)
            order_reference: مرجع سفارش (unique)
            payment_token: Token کارت برای Card on File (اختیاری)
            customer_email: ایمیل مشتری
            customer_name: نام مشتری
            return_url: URL بازگشت بعد از پرداخت
        
        Returns:
            dict: {'success': bool, 'order_id': str, 'payment_id': str, 'reference': str, ...}
        """
        try:
            # تبدیل مبلغ به cent (برای برخی ارزها)
            amount_in_cents = int(float(amount) * 100) if currency != 'IRR' else int(amount)
            
            # ساخت درخواست
            payload = {
                "action": "PURCHASE",
                "amount": {
                    "currencyCode": currency,
                    "value": amount_in_cents
                },
                "merchantOrderReference": order_reference,
                "merchantAttributes": {
                    "redirectUrl": return_url or f"{getattr(settings, 'SITE_URL', '')}/payment/success/",
                    "cancelUrl": return_url or f"{getattr(settings, 'SITE_URL', '')}/payment/failed/"
                }
            }
            
            # اگر payment token وجود دارد (Card on File)
            if payment_token:
                payload["paymentToken"] = payment_token
            
            # اطلاعات مشتری
            if customer_email or customer_name:
                payload["billingAddress"] = {}
                if customer_name:
                    payload["billingAddress"]["name"] = customer_name
                if customer_email:
                    payload["billingAddress"]["emailAddress"] = customer_email
            
            # ارسال درخواست
            url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                return {
                    'success': True,
                    'order_id': data.get('_id'),
                    'payment_id': data.get('_links', {}).get('payment', {}).get('href', '').split('/')[-1],
                    'reference': data.get('reference'),
                    'payment_url': data.get('_links', {}).get('payment', {}).get('href'),
                    'metadata': data
                }
            else:
                return {
                    'success': False,
                    'error': f"API Error: {response.status_code} - {response.text}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_token(self, card_number, expiry_month, expiry_year, cvv, cardholder_name):
        """
        ایجاد Token برای Card on File (Tokenization)
        
        Args:
            card_number: شماره کارت
            expiry_month: ماه انقضا (1-12)
            expiry_year: سال انقضا
            cvv: کد امنیتی کارت
            cardholder_name: نام صاحب کارت
        
        Returns:
            dict: {'success': bool, 'token': str, 'payment_token_id': str, ...}
        """
        try:
            # برای Tokenization باید از Hosted Session یا Direct API استفاده کنید
            # این یک مثال ساده است - باید بر اساس مستندات N-Genius پیاده‌سازی شود
            
            payload = {
                "card": {
                    "number": card_number,
                    "expiry": {
                        "month": str(expiry_month).zfill(2),
                        "year": str(expiry_year)
                    },
                    "cvv": cvv,
                    "name": cardholder_name
                }
            }
            
            # در N-Genius معمولا Tokenization از طریق Hosted Session انجام می‌شود
            # یا از طریق Direct API با احراز هویت 3DS
            
            # اینجا باید از Web SDK یا Hosted Session استفاده کنید
            # برای امنیت، بهتر است Tokenization در سمت کلاینت انجام شود
            
            return {
                'success': False,
                'error': 'Tokenization should be done via N-Genius Web SDK or Hosted Session for security'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_payment_status(self, order_id):
        """
        دریافت وضعیت پرداخت
        
        Args:
            order_id: شناسه سفارش از N-Genius
        
        Returns:
            dict: {'success': bool, 'status': str, 'payment_state': str, ...}
        """
        try:
            url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_id}"
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'status': data.get('state'),
                    'payment_state': data.get('payment', {}).get('state'),
                    'amount': data.get('amount'),
                    'reference': data.get('reference'),
                    'metadata': data
                }
            else:
                return {
                    'success': False,
                    'error': f"API Error: {response.status_code} - {response.text}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def process_webhook(self, webhook):
        """
        پردازش webhook دریافتی از N-Genius
        
        Args:
            webhook: PaymentWebhook instance
        
        Returns:
            dict: {'success': bool, 'transaction': PaymentTransaction, 'subscription': UserSubscription}
        """
        from .models import PaymentTransaction, UserSubscription
        from django.utils import timezone
        
        try:
            payload = webhook.payload
            event_type = webhook.event_type
            
            # پردازش بر اساس نوع رویداد
            if 'payment.completed' in event_type or 'payment.captured' in event_type:
                # پرداخت موفق
                order_id = payload.get('orderId') or payload.get('order_id')
                payment_id = payload.get('paymentId') or payload.get('payment_id')
                reference = payload.get('reference')
                
                # پیدا کردن تراکنش
                transaction = PaymentTransaction.objects.filter(
                    ngenius_order_id=order_id
                ).first()
                
                if transaction:
                    transaction.status = PaymentTransaction.TransactionStatus.COMPLETED
                    transaction.completed_at = timezone.now()
                    transaction.webhook_received = True
                    transaction.webhook_data = payload
                    transaction.save()
                    
                    # بروزرسانی اشتراک
                    if transaction.subscription:
                        subscription = transaction.subscription
                        if subscription.status == UserSubscription.SubscriptionStatus.PENDING:
                            subscription.status = UserSubscription.SubscriptionStatus.ACTIVE
                            subscription.save()
                    
                    return {
                        'success': True,
                        'transaction': transaction,
                        'subscription': transaction.subscription if transaction.subscription else None
                    }
            
            elif 'payment.failed' in event_type or 'payment.declined' in event_type:
                # پرداخت ناموفق
                order_id = payload.get('orderId') or payload.get('order_id')
                failure_reason = payload.get('reason') or payload.get('message', 'Payment failed')
                
                transaction = PaymentTransaction.objects.filter(
                    ngenius_order_id=order_id
                ).first()
                
                if transaction:
                    transaction.status = PaymentTransaction.TransactionStatus.FAILED
                    transaction.failure_reason = failure_reason
                    transaction.webhook_received = True
                    transaction.webhook_data = payload
                    transaction.save()
                    
                    return {
                        'success': True,
                        'transaction': transaction
                    }
            
            return {
                'success': True,
                'message': 'Webhook processed but no action needed'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def refund_payment(self, order_id, amount=None, reason=None):
        """
        بازگشت وجه
        
        Args:
            order_id: شناسه سفارش
            amount: مبلغ بازگشت (اگر None باشد، کل مبلغ)
            reason: دلیل بازگشت وجه
        
        Returns:
            dict: {'success': bool, 'refund_id': str, ...}
        """
        try:
            payload = {}
            if amount:
                amount_in_cents = int(float(amount) * 100)
                payload['amount'] = amount_in_cents
            
            url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_id}/refund"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload if payload else None,
                timeout=30
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                return {
                    'success': True,
                    'refund_id': data.get('_id'),
                    'metadata': data
                }
            else:
                return {
                    'success': False,
                    'error': f"API Error: {response.status_code} - {response.text}"
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

