"""
Payment callback and webhook handlers
"""
from django.shortcuts import redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import timedelta
import json

from .models import PaymentMethod, UserSubscription, PaymentTransaction, Invoice
from .ngenius_service import NGeniusService


def payment_callback(request):
    """
    Callback after user completes payment on Hosted Payment Page
    """
    order_ref = request.GET.get('ref')  # Merchant reference
    order_id = request.GET.get('order_id')  # N-Genius order ID
    
    if not order_ref and not order_id:
        messages.error(request, 'Invalid payment reference.')
        return redirect('/payment/subscription/')
    
    try:
        # Find transaction by reference
        transaction = PaymentTransaction.objects.filter(
            ngenius_reference=order_ref
        ).first()
        
        if not transaction and order_id:
            # Try to find by order ID
            transaction = PaymentTransaction.objects.filter(
                ngenius_order_id=order_id
            ).first()
        
        if not transaction:
            print(f"[CALLBACK WARNING] Transaction not found for ref={order_ref}, order_id={order_id}")
            # Don't show error message - just redirect silently
            return redirect('/payment/subscription/')
        
        # Get order details from N-Genius using Order ID (not reference!)
        ngenius = NGeniusService()
        # Extract UUID from order ID if it's in format "urn:order:uuid"
        if transaction.ngenius_order_id and 'urn:order:' in transaction.ngenius_order_id:
            order_uuid = transaction.ngenius_order_id.replace('urn:order:', '')
        else:
            order_uuid = transaction.ngenius_order_id
        
        print(f"[CALLBACK] Fetching order from N-Genius: {order_uuid}")
        order = ngenius.get_order(order_uuid)
        
        # Check payment status
        embedded_payments = order.get('_embedded', {}).get('payment', [])
        if not embedded_payments:
            messages.error(request, 'Payment information not found.')
            return redirect('/payment/subscription/')
        
        payment_info = embedded_payments[0]
        payment_state = payment_info.get('state', 'UNKNOWN')
        payment_id = payment_info.get('_id', '')
        
        print(f"[CALLBACK] Payment for {order_ref}: state={payment_state}")
        
        if payment_state in ['CAPTURED', 'PURCHASED', 'AUTHORISED']:
            # Payment successful!
            transaction.status = 'completed'
            transaction.completed_at = timezone.now()
            transaction.ngenius_payment_id = payment_id
            transaction.metadata['payment_response'] = payment_info
            transaction.save()
            
            # Extract card info and token from N-Genius response
            card_info = payment_info.get('paymentMethod', {}).get('card', {})
            saved_card = payment_info.get('savedCard', {})
            
            # Extract payment token from savedCard.cardToken (N-Genius format)
            payment_token = (
                saved_card.get('cardToken') or           # Primary: savedCard.cardToken
                payment_info.get('paymentToken') or      # Fallback 1
                order.get('paymentToken') or             # Fallback 2
                payment_info.get('token')                # Fallback 3
            )
            
            print(f"[CALLBACK] Card info from paymentMethod: {card_info}")
            print(f"[CALLBACK] Saved card info: {saved_card}")
            print(f"[CALLBACK] Payment token (cardToken): {payment_token}")
            
            if not payment_token:
                print(f"[CALLBACK WARNING] No payment token found in response!")
                print(f"[CALLBACK] Payment info keys: {list(payment_info.keys())}")
                print(f"[CALLBACK] Order keys: {list(order.keys())}")
            
            # Get existing payment method (should have been created in setup_subscription)
            payment_method = PaymentMethod.objects.filter(
                user=transaction.user,
                company=transaction.company
            ).first()
            
            if not payment_method:
                # Fallback: create new if doesn't exist
                print("[CALLBACK WARNING] No existing payment method found, creating new one")
                payment_method = PaymentMethod.objects.create(
                    user=transaction.user,
                    company=transaction.company,
                    method_type='card',
                    is_default=True,
                    is_active=True
                )
            
            # Extract card details from N-Genius with proper fallbacks
            # Try both card_info and saved_card
            last_4 = (
                card_info.get('last4Digits') or 
                card_info.get('last4') or 
                saved_card.get('maskedPan', '')[-4:] if saved_card.get('maskedPan') else ''
            )
            
            # Expiry from card_info or saved_card
            expiry_data = card_info.get('expiry', {})
            if isinstance(expiry_data, dict):
                expiry_month = expiry_data.get('month', 0)
                expiry_year = expiry_data.get('year', 0)
            else:
                # saved_card.expiry might be string like "12/2025"
                saved_expiry = saved_card.get('expiry', '')
                if saved_expiry and '/' in saved_expiry:
                    parts = saved_expiry.split('/')
                    expiry_month = int(parts[0]) if parts[0].isdigit() else 0
                    expiry_year = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
                else:
                    expiry_month = 0
                    expiry_year = 0
            
            cardholder = (
                card_info.get('cardholderName') or 
                card_info.get('name') or 
                saved_card.get('cardholderName') or 
                ''
            )
            
            brand = (
                card_info.get('brand') or 
                card_info.get('scheme') or 
                saved_card.get('scheme') or 
                ''
            )
            
            # Update with N-Genius data (but keep local card_number/cvv if already set)
            if last_4:
                payment_method.card_last_four = last_4
            if expiry_month:
                payment_method.card_expiry_month = int(expiry_month)
            if expiry_year:
                payment_method.card_expiry_year = int(expiry_year)
            if cardholder:
                payment_method.cardholder_name = cardholder
            if brand:
                payment_method.card_type = brand.upper()
            elif not payment_method.card_type or payment_method.card_type == 'UNKNOWN':
                payment_method.card_type = 'VISA'  # Default
            
            # If no token found in response, try to get it from card endpoint
            if not payment_token:
                print(f"[CALLBACK] No token in response, trying /card endpoint...")
                try:
                    ngenius = NGeniusService()
                    order_id = order.get('_id') or transaction.ngenius_order_id
                    card_response = ngenius.get_card_details(order_id, payment_id)
                    
                    if card_response and 'savedCard' in card_response:
                        payment_token = card_response['savedCard'].get('cardToken')
                        print(f"[CALLBACK] Got token from /card endpoint: {payment_token}")
                    else:
                        print(f"[CALLBACK WARNING] No savedCard in /card response")
                except Exception as e:
                    print(f"[CALLBACK ERROR] Failed to get card details: {e}")
                    print(f"[CALLBACK INFO] This is normal in Sandbox - will use card details for MIT")
            
            # Set token and verification
            # NOTE: In Sandbox, N-Genius doesn't return real token
            # We use payment_id as pseudo-token and rely on stored card details for MIT
            if payment_token and payment_token.startswith('ptok_'):
                # Real production token
                payment_method.token = payment_token
                print(f"[CALLBACK] Using real N-Genius token: {payment_token[:20]}...")
            else:
                # Sandbox: Create pseudo-token from payment_id
                # We'll use stored card details (card_number, cvv) for MIT payments
                payment_method.token = f'SANDBOX_{payment_id}'
                print(f"[CALLBACK] Using pseudo-token for Sandbox (card details will be used for MIT)")
            payment_method.ngenius_payment_token_id = payment_id
            payment_method.is_verified = True
            payment_method.metadata = {
                'payment_info': payment_info,
                'card_info': card_info,
                'saved_card': saved_card,
                'raw_response': order
            }
            payment_method.save()
            
            print(f"[CALLBACK] Payment method updated: card_number={'*' * (len(payment_method.card_number or '') - 4)}{payment_method.card_last_four}, "
                  f"expiry={payment_method.card_expiry_month}/{payment_method.card_expiry_year}, "
                  f"type={payment_method.card_type}, cvv={'SET' if payment_method.cvv else 'NOT SET'}")
            
            # Update subscription
            subscription = transaction.subscription
            subscription.payment_method = payment_method
            subscription.status = 'active'
            subscription.ngenius_payment_id = payment_id
            subscription.next_billing_date = timezone.now() + timedelta(days=30)
            subscription.save()
            
            # Create Invoice
            invoice = Invoice.objects.create(
                company=transaction.company,
                user=transaction.user,
                subscription=subscription,
                transaction=transaction,
                subtotal=transaction.amount,
                total=transaction.amount,
                currency=transaction.currency,
                billing_name=payment_method.cardholder_name or transaction.user.get_full_name(),
                billing_email=transaction.company.email or transaction.user.email,
                status='paid',
                paid_date=timezone.now(),
                line_items=[{
                    'description': f'Monthly Subscription - {subscription.billing_cycle}',
                    'quantity': 1,
                    'unit_price': float(transaction.amount),
                    'total': float(transaction.amount)
                }]
            )
            
            print(f"[CALLBACK] Subscription activated for {transaction.company.name}")
            print(f"[CALLBACK] Invoice {invoice.invoice_number} created")
            
            # Clear any old messages before showing success
            from django.contrib.messages import get_messages
            storage = get_messages(request)
            storage.used = True
            
            messages.success(request, 'Payment successful! Your subscription is now active.')
            
        elif payment_state in ['FAILED', 'DECLINED']:
            # Payment failed
            transaction.status = 'failed'
            transaction.failure_reason = payment_info.get('stateReason', 'Payment declined')
            transaction.metadata['payment_response'] = payment_info
            transaction.save()
            
            print(f"[CALLBACK WARNING] Payment failed for {order_ref}: {transaction.failure_reason}")
            messages.error(request, f'Payment failed: {transaction.failure_reason}')
            
        else:
            # Unknown state
            messages.warning(request, f'Payment status: {payment_state}. Please contact support.')
        
    except Exception as e:
        print(f"[CALLBACK ERROR] Error processing payment callback: {e}")
        import traceback
        traceback.print_exc()
        messages.error(request, 'Error processing payment. Please contact support.')
    
    return redirect('/payment/subscription/')

