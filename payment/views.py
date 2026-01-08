"""
Payment views with Hosted Payment Page (HPP) integration
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import timedelta
from decimal import Decimal

from .models import PaymentMethod, UserSubscription, PaymentTransaction, SubscriptionPlan
from organization.models import Company, CompanyUser
from .ngenius_service import NGeniusService


@login_required
def setup_subscription(request):
    """
    Step 1: Create order and redirect to Hosted Payment Page
    - Create pending subscription
    - Create N-Genius order
    - Redirect to HPP for card entry
    """
    # Get company
    company = None
    if hasattr(request.user, 'owned_company'):
        company = request.user.owned_company.company
    else:
        company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
        if company_user:
            company = company_user.company
    
    if not company:
        messages.error(request, 'You must be associated with a company.')
        return redirect('/organization/dashboard/')
    
    # Check if already has subscription
    existing = UserSubscription.objects.filter(
        company=company,
        user=request.user,
        status__in=['active', 'pending']
    ).first()
    
    if existing:
        messages.info(request, 'You already have a subscription.')
        return redirect('/payment/subscription/')
    
    if request.method == 'POST':
        try:
            # Get selected plan
            plan_id = request.POST.get('plan_id')
            if not plan_id:
                messages.error(request, 'Please select a subscription plan.')
                return redirect('/payment/setup-recurring/')
            
            try:
                plan = SubscriptionPlan.objects.get(id=plan_id, is_active=True)
            except SubscriptionPlan.DoesNotExist:
                messages.error(request, 'Invalid subscription plan selected.')
                return redirect('/payment/setup-recurring/')
            
            # Get card details from form (to store locally before sending to N-Genius)
            card_number = request.POST.get('card_number', '').replace(' ', '')
            expiry_month = request.POST.get('expiry_month', '')
            expiry_year = request.POST.get('expiry_year', '')
            cvv = request.POST.get('cvv', '')
            cardholder_name = request.POST.get('cardholder_name', '')
            
            print(f"[SETUP] Card info received: {card_number[-4:] if len(card_number) >= 4 else 'N/A'}, "
                  f"Expiry: {expiry_month}/{expiry_year}, Cardholder: {cardholder_name}")
            
            # Create/update payment method (to store card details)
            payment_method, created = PaymentMethod.objects.get_or_create(
                user=request.user,
                company=company,
                defaults={
                    'method_type': 'card',
                    'is_default': True,
                    'is_active': True
                }
            )
            
            # Store card details BEFORE sending to N-Genius
            payment_method.card_number = card_number
            payment_method.card_last_four = card_number[-4:] if len(card_number) >= 4 else ''
            payment_method.card_expiry_month = int(expiry_month) if expiry_month.isdigit() else 0
            payment_method.card_expiry_year = int(expiry_year) if expiry_year.isdigit() else 0
            payment_method.cvv = cvv
            payment_method.cardholder_name = cardholder_name or request.user.get_full_name()
            payment_method.card_type = 'VISA'  # Default, will be updated from N-Genius
            payment_method.save()
            
            print(f"[SETUP] Payment method created/updated: ID={payment_method.id}")
            
            # Create subscription (pending payment)
            now = timezone.now()
            subscription = UserSubscription.objects.create(
                company=company,
                user=request.user,
                plan=plan,  # Selected plan
                payment_method=payment_method,  # Link payment method
                status='pending',
                amount=plan.amount,  # Use plan amount
                currency=plan.currency,  # Use plan currency
                billing_cycle='monthly',
                start_date=now,
                end_date=now + timedelta(days=365),
                next_billing_date=now + timedelta(days=30),
                auto_renew=True
            )
            
            # Create N-Genius order
            ngenius = NGeniusService()
            order_reference = f'CIT-{company.slug}-{subscription.id}-{int(timezone.now().timestamp())}'
            
            # Build callback URL (absolute URL required)
            callback_url = request.build_absolute_uri(f'/payment/callback/?ref={order_reference}')
            
            order = ngenius.create_order(
                amount=subscription.amount,
                currency=subscription.currency,
                action='PURCHASE',
                reference=order_reference,
                customer_email=company.email or request.user.email,
                merchantAttributes={
                    "redirectUrl": callback_url  # Auto-redirect after payment!
                },
                recurring={
                    "type": "CIT",  # Customer Initiated Transaction
                    "agreement": {"type": "UNSCHEDULED"}
                }
            )
            
            # Get payment URL
            payment_url = order.get('_links', {}).get('payment', {}).get('href')
            
            if not payment_url:
                raise Exception("No payment URL found in order response")
            
            # Save order details
            subscription.ngenius_order_id = order.get('_id', '')
            subscription.metadata = {
                'order_reference': order_reference,
                'order_response': order
            }
            subscription.save()
            
            # Create transaction record
            PaymentTransaction.objects.create(
                company=company,
                user=request.user,
                subscription=subscription,
                transaction_type='initial_payment',
                status='pending',
                amount=subscription.amount,
                currency=subscription.currency,
                ngenius_order_id=order.get('_id', ''),
                ngenius_reference=order_reference,
                metadata={'order_response': order}
            )
            
            print(f"[ORDER] Created for {company.name}: {order_reference}")
            
            # Redirect to Hosted Payment Page
            return redirect(payment_url)
            
        except Exception as e:
            print(f"[ERROR] Failed to create order: {e}")
            import traceback
            traceback.print_exc()
            messages.error(request, f'Error: {str(e)}')
    
    # Get all active subscription plans
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('display_order', 'amount')
    
    return render(request, 'payment/setup_recurring.html', {
        'company': company,
        'plans': plans,
    })


@login_required
@login_required
def view_subscription(request):
    """View current subscription"""
    company = None
    if hasattr(request.user, 'owned_company'):
        company = request.user.owned_company.company
    else:
        company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
        if company_user:
            company = company_user.company
    
    if not company:
        messages.error(request, 'You must be associated with a company.')
        return redirect('/organization/dashboard/')
    
    subscription = UserSubscription.objects.filter(
        company=company,
        user=request.user
    ).first()
    
    # Auto-process pending subscriptions!
    if subscription and subscription.status == 'pending':
        # Find the transaction
        transaction = PaymentTransaction.objects.filter(
            subscription=subscription,
            status='pending'
        ).first()
        
        if transaction and transaction.ngenius_reference:
            # Clear any previous messages before redirecting
            from django.contrib.messages import get_messages
            storage = get_messages(request)
            storage.used = True
            
            # Redirect to callback to process the payment
            print(f"[AUTO-REDIRECT] Pending subscription {subscription.id} to callback")
            return redirect(f'/payment/callback/?ref={transaction.ngenius_reference}')
    
    return render(request, 'payment/subscription_details.html', {
        'company': company,
        'subscription': subscription
    })

