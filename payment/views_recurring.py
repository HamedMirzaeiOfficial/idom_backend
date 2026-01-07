"""
Views for recurring payment setup and management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import timedelta
from decimal import Decimal, InvalidOperation
import json

from .models import (
    RecurringPaymentOrder, 
    PaymentMethod, 
    UserSubscription, 
    SubscriptionPlan,
    PaymentTransaction
)
from .ngenius_service import NGeniusService
from organization.models import Company


@login_required
def setup_recurring_payment(request):
    """Setup recurring payment for company"""
    # Get user's company
    company = None
    if hasattr(request.user, 'owned_company'):
        company = request.user.owned_company.company
    else:
        from organization.models import CompanyUser
        company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
        if company_user:
            company = company_user.company
    
    if not company:
        messages.error(request, 'You must be associated with a company to set up recurring payments.')
        return redirect('/organization/dashboard/')
    
    # Get or create default subscription plan
    subscription_plan = SubscriptionPlan.objects.filter(is_active=True).first()
    
    if request.method == 'POST':
        # Get form data
        card_number = request.POST.get('card_number', '').strip().replace(' ', '').replace('-', '')
        expiry_month = request.POST.get('expiry_month', '').strip()
        expiry_year = request.POST.get('expiry_year', '').strip()
        cvv = request.POST.get('cvv', '').strip()
        cardholder_name = request.POST.get('cardholder_name', '').strip()
        
        # Fixed values - always monthly, fixed amount
        frequency = 'monthly'  # Always monthly
        amount_decimal = Decimal('100.00')  # Fixed monthly amount in AED
        
        # Validation
        if not all([card_number, expiry_month, expiry_year, cvv, cardholder_name]):
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'payment/setup_recurring.html', {
                'company': company,
                'subscription_plan': subscription_plan
            })
        
        # Prepare card details
        card_details = {
            'card_number': card_number,
            'expiry_month': int(expiry_month),
            'expiry_year': int(expiry_year),
            'cvv': cvv,
            'cardholder_name': cardholder_name
        }
        
        # Create recurring payment via N-Genius
        try:
            ngenius_service = NGeniusService()
            result = ngenius_service.create_recurring_payment_order(
                amount=amount_decimal,
                currency='AED',  # You can make this configurable
                frequency=frequency,
                card_details=card_details,
                company_name=company.name,
                customer_email=company.email or request.user.email
            )
            
            # Extract card last 4 digits
            card_last_four = card_number[-4:] if len(card_number) >= 4 else ''
            
            # Save payment method
            payment_method = PaymentMethod.objects.create(
                user=request.user,
                company=company,
                method_type='card',
                card_last_four=card_last_four,
                card_expiry_month=int(expiry_month),
                card_expiry_year=int(expiry_year),
                cardholder_name=cardholder_name,
                token=result.get('payment', {}).get('token', '') or f"TOKEN_{card_last_four}",
                ngenius_payment_token_id=result.get('payment', {}).get('_id', ''),
                is_default=True,
                is_active=True,
                is_verified=True,
                metadata={
                    'order_ref': result.get('order_ref'),
                    'ngenius_response': result
                }
            )
            
            # Calculate dates
            now = timezone.now()
            start_date = now
            if frequency == 'monthly':
                end_date = now + timedelta(days=365)  # 1 year
                next_billing = now + timedelta(days=30)
            elif frequency == 'weekly':
                end_date = now + timedelta(days=365)
                next_billing = now + timedelta(days=7)
            elif frequency == 'daily':
                end_date = now + timedelta(days=365)
                next_billing = now + timedelta(days=1)
            else:  # annually
                end_date = now + timedelta(days=365)
                next_billing = now + timedelta(days=365)
            
            # Create subscription
            subscription = UserSubscription.objects.create(
                company=company,
                user=request.user,
                plan=subscription_plan,
                payment_method=payment_method,
                status='active',
                amount=amount_decimal,
                currency='AED',
                billing_cycle=frequency,
                start_date=start_date,
                end_date=end_date,
                next_billing_date=next_billing,
                auto_renew=True,
                ngenius_order_id=result.get('order', {}).get('_id', ''),
                ngenius_payment_id=result.get('payment', {}).get('_id', ''),
                metadata={
                    'ngenius_order_ref': result.get('order_ref'),
                    'frequency': frequency
                }
            )
            
            # Create recurring payment order record
            recurring_order = RecurringPaymentOrder.objects.create(
                company=company,
                user=request.user,
                subscription=subscription,
                payment_method=payment_method,
                ngenius_order_ref=result.get('order_ref', ''),
                ngenius_order_id=result.get('order', {}).get('_id', ''),
                ngenius_outlet_id=ngenius_service.outlet_id,
                amount=amount_decimal,
                currency='AED',
                frequency=frequency,
                start_date=start_date,
                status='active',
                card_token=result.get('payment', {}).get('token', ''),
                card_last_four=card_last_four,
                card_expiry_month=int(expiry_month),
                card_expiry_year=int(expiry_year),
                cardholder_name=cardholder_name,
                next_payment_date=next_billing,
                metadata=result
            )
            
            messages.success(request, 'Recurring payment setup successfully! Your subscription is now active.')
            return redirect('/payment/subscription/')
            
        except Exception as e:
            messages.error(request, f'Failed to setup recurring payment: {str(e)}')
            import traceback
            traceback.print_exc()
    
    # Fixed amount for display
    fixed_amount = Decimal('100.00')
    
    return render(request, 'payment/setup_recurring.html', {
        'company': company,
        'subscription_plan': subscription_plan,
        'fixed_amount': fixed_amount
    })


@login_required
def subscription_details(request):
    """View subscription details and recurring payment status"""
    # Get user's company
    company = None
    if hasattr(request.user, 'owned_company'):
        company = request.user.owned_company.company
    else:
        from organization.models import CompanyUser
        company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
        if company_user:
            company = company_user.company
    
    if not company:
        messages.error(request, 'You must be associated with a company.')
        return redirect('/organization/dashboard/')
    
    subscription = UserSubscription.objects.filter(company=company).first()
    recurring_order = None
    if subscription:
        recurring_order = RecurringPaymentOrder.objects.filter(subscription=subscription).first()
    
    context = {
        'company': company,
        'subscription': subscription,
        'recurring_order': recurring_order
    }
    
    return render(request, 'payment/subscription_details.html', context)


@csrf_exempt
def ngenius_webhook(request):
    """Handle webhooks from N-Genius for recurring payment notifications"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Parse webhook data
        webhook_data = json.loads(request.body)
        
        # Save webhook
        from .models import PaymentWebhook
        webhook = PaymentWebhook.objects.create(
            event_type=webhook_data.get('eventType', 'unknown'),
            webhook_id=webhook_data.get('_id', ''),
            payload=webhook_data,
            status='pending'
        )
        
        # Process webhook based on event type
        event_type = webhook_data.get('eventType', '')
        order_ref = webhook_data.get('orderReference', '')
        
        if 'payment' in event_type.lower() and order_ref:
            # Find recurring payment order
            recurring_order = RecurringPaymentOrder.objects.filter(
                ngenius_order_ref=order_ref
            ).first()
            
            if recurring_order:
                # Update subscription and create transaction
                if 'completed' in event_type.lower() or 'success' in event_type.lower():
                    # Payment successful
                    payment_data = webhook_data.get('payment', {})
                    
                    # Create payment transaction
                    transaction = PaymentTransaction.objects.create(
                        company=recurring_order.company,
                        user=recurring_order.user,
                        subscription=recurring_order.subscription,
                        payment_method=recurring_order.payment_method,
                        transaction_type='renewal',
                        status='completed',
                        amount=recurring_order.amount,
                        currency=recurring_order.currency,
                        ngenius_order_id=webhook_data.get('orderId', ''),
                        ngenius_payment_id=payment_data.get('_id', ''),
                        ngenius_reference=webhook_data.get('reference', ''),
                        webhook_received=True,
                        webhook_data=webhook_data,
                        completed_at=timezone.now()
                    )
                    
                    # Update recurring order
                    recurring_order.last_payment_date = timezone.now()
                    recurring_order.status = 'active'
                    
                    # Calculate next payment date
                    if recurring_order.frequency == 'monthly':
                        recurring_order.next_payment_date = timezone.now() + timedelta(days=30)
                    elif recurring_order.frequency == 'weekly':
                        recurring_order.next_payment_date = timezone.now() + timedelta(days=7)
                    elif recurring_order.frequency == 'daily':
                        recurring_order.next_payment_date = timezone.now() + timedelta(days=1)
                    else:  # annually
                        recurring_order.next_payment_date = timezone.now() + timedelta(days=365)
                    
                    recurring_order.save()
                    
                    # Update subscription
                    recurring_order.subscription.status = 'active'
                    recurring_order.subscription.next_billing_date = recurring_order.next_payment_date
                    recurring_order.subscription.save()
                    
                    webhook.status = 'processed'
                    webhook.related_transaction = transaction
                    webhook.related_subscription = recurring_order.subscription
                    
                elif 'failed' in event_type.lower() or 'declined' in event_type.lower():
                    # Payment failed
                    payment_data = webhook_data.get('payment', {})
                    
                    transaction = PaymentTransaction.objects.create(
                        company=recurring_order.company,
                        user=recurring_order.user,
                        subscription=recurring_order.subscription,
                        payment_method=recurring_order.payment_method,
                        transaction_type='renewal',
                        status='failed',
                        amount=recurring_order.amount,
                        currency=recurring_order.currency,
                        ngenius_order_id=webhook_data.get('orderId', ''),
                        ngenius_payment_id=payment_data.get('_id', ''),
                        failure_reason=webhook_data.get('stateReason', 'Payment failed'),
                        webhook_received=True,
                        webhook_data=webhook_data
                    )
                    
                    # Update subscription status
                    recurring_order.subscription.status = 'past_due'
                    recurring_order.subscription.save()
                    
                    webhook.status = 'processed'
                    webhook.related_transaction = transaction
                    webhook.related_subscription = recurring_order.subscription
                
                webhook.processed_at = timezone.now()
                webhook.save()
        
        return JsonResponse({'status': 'success', 'message': 'Webhook processed'})
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def cancel_subscription(request, subscription_id):
    """Cancel a subscription"""
    subscription = get_object_or_404(UserSubscription, id=subscription_id, user=request.user)
    
    if request.method == 'POST':
        try:
            # Cancel in N-Genius if recurring order exists
            recurring_order = RecurringPaymentOrder.objects.filter(subscription=subscription).first()
            if recurring_order:
                ngenius_service = NGeniusService()
                ngenius_service.cancel_recurring_payment(recurring_order.ngenius_order_ref)
                recurring_order.status = 'cancelled'
                recurring_order.save()
            
            # Cancel subscription
            subscription.status = 'cancelled'
            subscription.cancelled_at = timezone.now()
            subscription.cancelled_by = request.user
            subscription.auto_renew = False
            subscription.save()
            
            messages.success(request, 'Subscription cancelled successfully.')
        except Exception as e:
            messages.error(request, f'Failed to cancel subscription: {str(e)}')
        
        return redirect('/payment/subscription/')
    
    return redirect('/payment/subscription/')

