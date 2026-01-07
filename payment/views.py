from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.conf import settings
from django.db import models
from datetime import timedelta
import json
import requests
from decimal import Decimal

from .models import (
    SubscriptionPlan, PaymentMethod, UserSubscription,
    PaymentTransaction, PaymentWebhook
)
from .services import NGeniusPaymentService


@login_required
def payment_page(request):
    """صفحه پرداخت - انتخاب پلن و پرداخت"""
    company = getattr(request.user, 'company', None)
    if not company:
        messages.error(request, 'شما باید عضو یک شرکت باشید.')
        return redirect('home:index')
    
    plans = SubscriptionPlan.objects.filter(
        models.Q(company=company) | models.Q(company__isnull=True),
        is_active=True
    ).order_by('order', 'amount')
    
    current_subscription = UserSubscription.objects.filter(
        company=company,
        user=request.user,
        status__in=[UserSubscription.SubscriptionStatus.ACTIVE, UserSubscription.SubscriptionStatus.TRIAL]
    ).first()
    
    payment_methods = PaymentMethod.objects.filter(
        user=request.user,
        is_active=True
    ).order_by('-is_default', '-created_at')
    
    context = {
        'plans': plans,
        'current_subscription': current_subscription,
        'payment_methods': payment_methods,
    }
    
    return render(request, 'payment/payment_page.html', context)


@login_required
@require_http_methods(["POST"])
def create_subscription(request):
    """ایجاد اشتراک جدید"""
    company = getattr(request.user, 'company', None)
    if not company:
        return JsonResponse({'error': 'شما باید عضو یک شرکت باشید.'}, status=400)
    
    try:
        data = json.loads(request.body)
        plan_id = data.get('plan_id')
        payment_method_id = data.get('payment_method_id')
        
        plan = get_object_or_404(SubscriptionPlan, id=plan_id, is_active=True)
        payment_method = None
        
        if payment_method_id:
            payment_method = get_object_or_404(
                PaymentMethod,
                id=payment_method_id,
                user=request.user,
                is_active=True
            )
        
        # محاسبه تاریخ‌ها
        start_date = timezone.now()
        if plan.trial_days > 0:
            trial_end_date = start_date + timedelta(days=plan.trial_days)
            end_date = trial_end_date + timedelta(days=30)  # بعد از دوره آزمایشی
            status = UserSubscription.SubscriptionStatus.TRIAL
        else:
            trial_end_date = None
            if plan.billing_cycle == 'monthly':
                end_date = start_date + timedelta(days=30)
            elif plan.billing_cycle == 'quarterly':
                end_date = start_date + timedelta(days=90)
            elif plan.billing_cycle == 'yearly':
                end_date = start_date + timedelta(days=365)
            else:
                end_date = start_date + timedelta(days=30)
            status = UserSubscription.SubscriptionStatus.PENDING
        
        next_billing_date = end_date
        
        # ایجاد اشتراک
        subscription = UserSubscription.objects.create(
            company=company,
            user=request.user,
            plan=plan,
            payment_method=payment_method,
            status=status,
            amount=plan.amount,
            currency=plan.currency,
            billing_cycle=plan.billing_cycle,
            start_date=start_date,
            end_date=end_date,
            next_billing_date=next_billing_date,
            trial_end_date=trial_end_date,
            auto_renew=True if payment_method else False
        )
        
        # اگر payment method وجود دارد، پرداخت را انجام بده
        if payment_method:
            payment_service = NGeniusPaymentService()
            result = payment_service.create_payment(
                amount=plan.amount,
                currency=plan.currency,
                order_reference=f"SUB-{subscription.id}",
                payment_token=payment_method.token,
                customer_email=request.user.email,
                customer_name=request.user.get_full_name() or request.user.username
            )
            
            if result.get('success'):
                transaction = PaymentTransaction.objects.create(
                    company=company,
                    user=request.user,
                    subscription=subscription,
                    payment_method=payment_method,
                    transaction_type=PaymentTransaction.TransactionType.SUBSCRIPTION,
                    status=PaymentTransaction.TransactionStatus.PROCESSING,
                    amount=plan.amount,
                    currency=plan.currency,
                    description=f"Subscription payment for {plan.name}",
                    ngenius_order_id=result.get('order_id'),
                    ngenius_payment_id=result.get('payment_id'),
                    ngenius_reference=result.get('reference'),
                    metadata=result.get('metadata', {})
                )
                
                subscription.ngenius_order_id = result.get('order_id')
                subscription.ngenius_payment_id = result.get('payment_id')
                subscription.save()
                
                return JsonResponse({
                    'success': True,
                    'subscription_id': subscription.id,
                    'transaction_id': transaction.id,
                    'message': 'اشتراک با موفقیت ایجاد شد و پرداخت در حال پردازش است.'
                })
            else:
                subscription.status = UserSubscription.SubscriptionStatus.PENDING
                subscription.save()
                return JsonResponse({
                    'success': False,
                    'error': result.get('error', 'خطا در پردازش پرداخت')
                }, status=400)
        else:
            return JsonResponse({
                'success': True,
                'subscription_id': subscription.id,
                'message': 'اشتراک ایجاد شد. لطفا روش پرداخت را اضافه کنید.'
            })
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_http_methods(["POST"])
def save_payment_method(request):
    """ذخیره روش پرداخت (Card on File)"""
    try:
        data = json.loads(request.body)
        token = data.get('token')
        ngenius_payment_token_id = data.get('ngenius_payment_token_id')
        card_last_four = data.get('card_last_four')
        card_type = data.get('card_type')
        card_expiry_month = data.get('card_expiry_month')
        card_expiry_year = data.get('card_expiry_year')
        cardholder_name = data.get('cardholder_name')
        is_default = data.get('is_default', False)
        
        if not token:
            return JsonResponse({'error': 'Token الزامی است.'}, status=400)
        
        payment_method = PaymentMethod.objects.create(
            user=request.user,
            company=getattr(request.user, 'company', None),
            method_type=PaymentMethod.MethodType.CARD,
            card_type=card_type,
            card_last_four=card_last_four,
            card_expiry_month=card_expiry_month,
            card_expiry_year=card_expiry_year,
            cardholder_name=cardholder_name,
            token=token,
            ngenius_payment_token_id=ngenius_payment_token_id,
            is_default=is_default,
            is_active=True,
            is_verified=True,
            metadata=data.get('metadata', {})
        )
        
        return JsonResponse({
            'success': True,
            'payment_method_id': payment_method.id,
            'message': 'روش پرداخت با موفقیت ذخیره شد.'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def payment_webhook(request):
    """Webhook برای دریافت اطلاع از وضعیت پرداخت از N-Genius"""
    try:
        payload = json.loads(request.body)
        webhook_id = payload.get('id') or payload.get('webhook_id')
        event_type = payload.get('event') or payload.get('event_type')
        
        if not webhook_id or not event_type:
            return JsonResponse({'error': 'Invalid webhook data'}, status=400)
        
        # بررسی تکراری نبودن webhook
        existing_webhook = PaymentWebhook.objects.filter(webhook_id=webhook_id).first()
        if existing_webhook:
            return JsonResponse({'message': 'Webhook already processed'}, status=200)
        
        webhook = PaymentWebhook.objects.create(
            event_type=event_type,
            webhook_id=webhook_id,
            payload=payload,
            status=PaymentWebhook.WebhookStatus.PENDING
        )
        
        # پردازش webhook
        payment_service = NGeniusPaymentService()
        result = payment_service.process_webhook(webhook)
        
        if result.get('success'):
            webhook.status = PaymentWebhook.WebhookStatus.PROCESSED
            webhook.processed_at = timezone.now()
            if result.get('transaction'):
                webhook.related_transaction = result['transaction']
            if result.get('subscription'):
                webhook.related_subscription = result['subscription']
        else:
            webhook.status = PaymentWebhook.WebhookStatus.FAILED
            webhook.error_message = result.get('error', 'Unknown error')
        
        webhook.save()
        
        return JsonResponse({'message': 'Webhook received'}, status=200)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def payment_success(request):
    """صفحه موفقیت پرداخت"""
    transaction_id = request.GET.get('transaction_id')
    subscription_id = request.GET.get('subscription_id')
    
    context = {
        'transaction_id': transaction_id,
        'subscription_id': subscription_id,
    }
    
    return render(request, 'payment/payment_success.html', context)


@login_required
def payment_failed(request):
    """صفحه ناموفق بودن پرداخت"""
    error_message = request.GET.get('error', 'پرداخت ناموفق بود.')
    
    context = {
        'error_message': error_message,
    }
    
    return render(request, 'payment/payment_failed.html', context)

