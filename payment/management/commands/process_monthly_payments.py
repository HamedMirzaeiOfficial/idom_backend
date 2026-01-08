"""
Django management command to automatically process monthly subscription payments

This command should run HOURLY via cron job.

What it does:
1. Finds active subscriptions that are due for renewal (next_billing_date <= today)
2. For each subscription with valid payment method:
   - Creates MIT payment order with N-Genius
   - Processes payment automatically
   - Extends subscription for another month
   - Creates invoice for the payment
3. Sends alerts for failed payments

Run manually:
    python manage.py process_monthly_payments

Setup cron (every hour):
    0 * * * * cd /path/to/project && python manage.py process_monthly_payments >> /var/log/payments.log 2>&1
"""
import time
from django.core.management.base import BaseCommand
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from payment.models import UserSubscription, PaymentTransaction, PaymentMethod, SubscriptionPlan, Invoice
from organization.models import Company, CompanyUser
from payment.ngenius_service import NGeniusService


class Command(BaseCommand):
    help = 'Automatically create subscriptions and process monthly payments'

    def handle(self, *args, **options):
        print("\n" + "="*80)
        print("HOURLY SUBSCRIPTION RENEWAL PROCESSOR")
        print(f"Run at: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        mock_mode = getattr(settings, 'NGENIUS_MOCK_MODE', True)
        print(f"Mode: {'MOCK' if mock_mode else 'REAL N-Genius API'}")
        print("="*80 + "\n")

        # Process MIT payments for subscriptions due for renewal
        self.process_subscription_renewals()
        
        print("\n" + "="*80)
        print("PROCESS COMPLETED")
        print(f"Finished at: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80 + "\n")

    def process_subscription_renewals(self):
        """
        Process MIT payments for active subscriptions due for renewal
        This runs HOURLY and checks if any subscriptions need to be renewed today
        """
        print("\n" + "-"*80)
        print("PROCESSING SUBSCRIPTION RENEWALS")
        print("-"*80)
        
        # Find active subscriptions due for renewal (next_billing_date <= today)
        today = timezone.now().date()
        due_subscriptions = UserSubscription.objects.filter(
            status='active',
            auto_renew=True,
            next_billing_date__lte=today
        ).select_related('company', 'user', 'payment_method', 'plan')
        
        total = due_subscriptions.count()
        print(f"[INFO] Found {total} subscriptions due for renewal")
        print(f"[INFO] Checking date: {today}")
        
        if total == 0:
            print("[OK] No subscriptions due for renewal at this time")
            return
        
        ngenius = NGeniusService()
        mock_mode = getattr(settings, 'NGENIUS_MOCK_MODE', True)
        
        success_count = 0
        fail_count = 0
        skip_count = 0
        
        for sub in due_subscriptions:
            print(f"\n[PROCESSING] Company: {sub.company.name}")
            print(f"  Plan: {sub.plan.name if sub.plan else 'N/A'}")
            print(f"  Amount: {sub.amount} {sub.currency}")
            
            # Handle both date and datetime for next_billing_date
            billing_date = sub.next_billing_date
            if hasattr(billing_date, 'date'):
                billing_date = billing_date.date()
            
            print(f"  Next Billing: {billing_date}")
            print(f"  Days overdue: {(today - billing_date).days}")
            
            # Check if payment method exists
            if not sub.payment_method:
                print(f"  [SKIP] No payment method linked")
                skip_count += 1
                continue
            
            # Check if payment method has card details or token
            has_real_token = sub.payment_method.token and sub.payment_method.token.startswith('ptok_')
            has_card_details = sub.payment_method.card_number and sub.payment_method.cvv
            
            if not has_real_token and not has_card_details:
                print(f"  [SKIP] No valid payment method (no token or card details)")
                skip_count += 1
                continue
            
            try:
                if mock_mode:
                    # Mock Mode: Instant success
                    print(f"  [MOCK] Processing renewal...")
                    
                    transaction = PaymentTransaction.objects.create(
                        company=sub.company,
                        user=sub.user,
                        subscription=sub,
                        payment_method=sub.payment_method,
                        transaction_type='recurring_payment',
                        status='completed',
                        amount=sub.amount,
                        currency=sub.currency,
                        ngenius_order_id=f'MOCK_RENEWAL_{int(timezone.now().timestamp())}',
                        ngenius_payment_id=f'MOCK_PAY_{int(timezone.now().timestamp())}',
                        ngenius_reference=f'RENEWAL-MOCK-{sub.company.slug}-{sub.id}-{int(timezone.now().timestamp())}',
                        completed_at=timezone.now(),
                        metadata={'mock_mode': True, 'renewal': True}
                    )
                    
                    # Update subscription billing date
                    old_date = sub.next_billing_date
                    sub.next_billing_date = sub.next_billing_date + timedelta(days=30)
                    sub.save()
                    
                    # Create invoice
                    Invoice.objects.create(
                        company=sub.company,
                        user=sub.user,
                        subscription=sub,
                        transaction=transaction,
                        subtotal=sub.amount,
                        total=sub.amount,
                        currency=sub.currency,
                        billing_name=sub.user.get_full_name() or sub.user.username,
                        billing_email=sub.company.email or sub.user.email,
                        status='paid',
                        paid_date=timezone.now(),
                        line_items=[{
                            'description': f'Subscription renewal - {sub.plan.name if sub.plan else "Monthly Plan"}',
                            'period': f'{old_date} to {sub.next_billing_date}',
                            'quantity': 1,
                            'unit_price': float(sub.amount),
                            'total': float(sub.amount)
                        }]
                    )
                    
                    print(f"  [SUCCESS] Mock renewal completed")
                    print(f"  Next billing: {sub.next_billing_date}")
                    success_count += 1
                
                else:
                    # Real N-Genius MIT Payment
                    print(f"  [REAL] Processing MIT payment...")
                    
                    if has_real_token:
                        print(f"  Using real token: {sub.payment_method.token[:20]}...")
                    else:
                        print(f"  [WARNING] Using card details (Sandbox limitation)")
                    
                    mit_reference = f'RENEWAL-{sub.company.slug}-{sub.id}-{int(timezone.now().timestamp())}'
                    
                    mit_order = ngenius.create_mit_payment(
                        payment_token=sub.payment_method.token,
                        amount=sub.amount,
                        currency=sub.currency,
                        reference=mit_reference,
                        customer_email=sub.company.email or sub.user.email
                    )
                    
                    mit_order_id = mit_order.get('_id')
                    
                    print(f"  [WAITING] Giving N-Genius time to process...")
                    time.sleep(10)
                    
                    print(f"  [CHECK] Retrieving payment status...")
                    final_order = ngenius.get_order(mit_order_id)
                    order_state = final_order.get('state', 'UNKNOWN')
                    
                    embedded_payments = final_order.get('_embedded', {}).get('payment', [])
                    if not embedded_payments:
                        raise Exception("No payment information found")
                    
                    payment_info = embedded_payments[0]
                    payment_id = payment_info.get('_id')
                    payment_state = payment_info.get('state', 'UNKNOWN')
                    
                    print(f"  [RESULT] Order: {order_state}, Payment: {payment_state}")
                    
                    if payment_state in ['CAPTURED', 'PURCHASED', 'AUTHORISED']:
                        # Payment successful
                        transaction = PaymentTransaction.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            payment_method=sub.payment_method,
                            transaction_type='recurring_payment',
                            status='completed',
                            amount=sub.amount,
                            currency=sub.currency,
                            ngenius_order_id=mit_order_id,
                            ngenius_payment_id=payment_id,
                            ngenius_reference=mit_reference,
                            completed_at=timezone.now(),
                            metadata={'order_response': mit_order, 'renewal': True}
                        )
                        
                        # Update subscription
                        old_date = sub.next_billing_date
                        sub.next_billing_date = sub.next_billing_date + timedelta(days=30)
                        sub.save()
                        
                        # Create invoice
                        Invoice.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            transaction=transaction,
                            subtotal=sub.amount,
                            total=sub.amount,
                            currency=sub.currency,
                            billing_name=sub.user.get_full_name() or sub.user.username,
                            billing_email=sub.company.email or sub.user.email,
                            status='paid',
                            paid_date=timezone.now(),
                            line_items=[{
                                'description': f'Subscription renewal - {sub.plan.name if sub.plan else "Monthly Plan"}',
                                'period': f'{old_date} to {sub.next_billing_date}',
                                'quantity': 1,
                                'unit_price': float(sub.amount),
                                'total': float(sub.amount)
                            }]
                        )
                        
                        print(f"  [SUCCESS] Real MIT payment successful")
                        print(f"  Next billing: {sub.next_billing_date}")
                        success_count += 1
                    else:
                        # Payment failed
                        PaymentTransaction.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            payment_method=sub.payment_method,
                            transaction_type='recurring_payment',
                            status='failed',
                            amount=sub.amount,
                            currency=sub.currency,
                            ngenius_order_id=mit_order_id,
                            ngenius_payment_id=payment_id,
                            ngenius_reference=mit_reference,
                            metadata={'order_response': mit_order, 'renewal': True},
                            failure_reason=f"Payment state: {payment_state}"
                        )
                        print(f"  [FAILED] Payment failed: {payment_state}")
                        fail_count += 1
                        
                        # TODO: Send email to customer
                        # TODO: Implement grace period before suspending
            
            except Exception as e:
                print(f"  [ERROR] Failed to process renewal: {e}")
                import traceback
                traceback.print_exc()
                fail_count += 1
                
                # TODO: Alert admin about failed renewal
        
        print(f"\n[SUMMARY]")
        print(f"  Total checked: {total}")
        print(f"  Success: {success_count}")
        print(f"  Failed: {fail_count}")
        print(f"  Skipped: {skip_count}")

    def create_missing_subscriptions_DISABLED(self):
        """Create Basic plan subscriptions for companies without active subscriptions"""
        print("\n" + "-"*80)
        print("STEP 1: Creating subscriptions for companies without one")
        print("-"*80)
        
        # Get Basic plan
        try:
            basic_plan = SubscriptionPlan.objects.get(slug='basic', is_active=True)
            print(f"[OK] Found Basic plan: {basic_plan.name} - {basic_plan.amount} {basic_plan.currency}/month")
        except SubscriptionPlan.DoesNotExist:
            print("[ERROR] Basic plan not found! Please create it first.")
            return
        
        # Get all active companies
        all_companies = Company.objects.filter(is_active=True)
        print(f"[INFO] Found {all_companies.count()} active companies")
        
        # Process ALL companies (no conditions)
        companies_to_process = list(all_companies)
        
        print(f"[INFO] Processing {len(companies_to_process)} companies (unconditional)")
        
        if not companies_to_process:
            print("[WARNING] No companies found")
            return
        
        ngenius = NGeniusService()
        mock_mode = getattr(settings, 'NGENIUS_MOCK_MODE', True)
        
        created_count = 0
        failed_count = 0
        
        for company in companies_to_process:
            print(f"\n[PROCESSING] {company.name} ({company.slug})")
            
            try:
                # Get company owner or first user
                owner = None
                if hasattr(company, 'owner') and company.owner:
                    # Check if owner is CompanyOwner or User
                    if hasattr(company.owner, 'user'):
                        owner = company.owner.user
                    else:
                        owner = company.owner
                
                if not owner:
                    company_user = CompanyUser.objects.filter(company=company, is_active=True).first()
                    if company_user:
                        owner = company_user.user
                
                if not owner:
                    print(f"[SKIP] No user found for company {company.name}")
                    failed_count += 1
                    continue
                
                # Check if user has payment method
                payment_method = PaymentMethod.objects.filter(
                    company=company,
                    user=owner,
                    is_active=True,
                    is_verified=True
                ).first()
                
                # ALWAYS try to create MIT payment if payment method exists
                if payment_method:
                    has_real_token = payment_method.token and payment_method.token.startswith('ptok_')
                    has_card_details = payment_method.card_number and payment_method.cvv
                    
                    if has_real_token:
                        print(f"[INFO] Real N-Genius token found - creating MIT payment")
                    elif has_card_details:
                        print(f"[INFO] Sandbox mode: Using card details for payment (no real token)")
                    else:
                        print(f"[SKIP] No token or card details available")
                        failed_count += 1
                        continue
                    
                    if mock_mode:
                        # Mock mode - instant success
                        now = timezone.now()
                        subscription = UserSubscription.objects.create(
                            company=company,
                            user=owner,
                            plan=basic_plan,
                            payment_method=payment_method,
                            status='active',
                            amount=basic_plan.amount,
                            currency=basic_plan.currency,
                            billing_cycle='monthly',
                            start_date=now,
                            end_date=now + timedelta(days=365),
                            next_billing_date=now + timedelta(days=30),
                            auto_renew=True
                        )
                        
                        # Create mock transaction
                        transaction = PaymentTransaction.objects.create(
                            company=company,
                            user=owner,
                            subscription=subscription,
                            payment_method=payment_method,
                            transaction_type='initial_payment',
                            status='completed',
                            amount=basic_plan.amount,
                            currency=basic_plan.currency,
                            ngenius_order_id=f'MOCK_ORDER_{int(timezone.now().timestamp())}',
                            ngenius_payment_id=f'MOCK_PAY_{int(timezone.now().timestamp())}',
                            ngenius_reference=f'AUTO-MOCK-{company.slug}-{int(timezone.now().timestamp())}',
                            completed_at=now,
                            metadata={'mock_mode': True, 'auto_created': True}
                        )
                        
                        # Create invoice
                        Invoice.objects.create(
                            company=company,
                            user=owner,
                            subscription=subscription,
                            transaction=transaction,
                            subtotal=basic_plan.amount,
                            total=basic_plan.amount,
                            currency=basic_plan.currency,
                            billing_name=owner.get_full_name() or owner.username,
                            billing_email=company.email or owner.email,
                            status='paid',
                            paid_date=now,
                            line_items=[{
                                'description': f'Auto-created subscription - {basic_plan.name}',
                                'quantity': 1,
                                'unit_price': float(basic_plan.amount),
                                'total': float(basic_plan.amount)
                            }]
                        )
                        
                        print(f"[SUCCESS] Mock subscription created and activated")
                        created_count += 1
                    
                    else:
                        # Real N-Genius MIT payment
                        mit_reference = f'AUTO-MIT-{company.slug}-{int(timezone.now().timestamp())}'
                        
                        # Create subscription first (pending)
                        now = timezone.now()
                        subscription = UserSubscription.objects.create(
                            company=company,
                            user=owner,
                            plan=basic_plan,
                            payment_method=payment_method,
                            status='pending',
                            amount=basic_plan.amount,
                            currency=basic_plan.currency,
                            billing_cycle='monthly',
                            start_date=now,
                            end_date=now + timedelta(days=365),
                            next_billing_date=now + timedelta(days=30),
                            auto_renew=True
                        )
                        
                        # Create MIT payment order
                        mit_order = ngenius.create_mit_payment(
                            payment_token=payment_method.token,
                            amount=basic_plan.amount,
                            currency=basic_plan.currency,
                            reference=mit_reference,
                            customer_email=company.email or owner.email
                        )
                        
                        mit_order_id = mit_order.get('_id')
                        
                        print(f"[WAITING] Giving N-Genius time to process MIT payment...")
                        # Wait longer for N-Genius to process MIT payment
                        time.sleep(10)
                        
                        # Get final order status
                        print(f"[CHECK] Retrieving final order status...")
                        final_order = ngenius.get_order(mit_order_id)
                        order_state = final_order.get('state', 'UNKNOWN')
                        
                        print(f"[ORDER STATE] {order_state}")
                        
                        # Extract payment info
                        embedded_payments = final_order.get('_embedded', {}).get('payment', [])
                        if not embedded_payments:
                            print(f"[ERROR] No embedded payments found in order!")
                            raise Exception("No payment information found in order response")
                        
                        payment_info = embedded_payments[0]
                        payment_id = payment_info.get('_id')
                        payment_state = payment_info.get('state', 'UNKNOWN')
                        
                        print(f"[PAYMENT STATE] {payment_state} (Payment ID: {payment_id})")
                        
                        if payment_state in ['CAPTURED', 'PURCHASED', 'AUTHORISED']:
                            # Payment successful
                            transaction = PaymentTransaction.objects.create(
                                company=company,
                                user=owner,
                                subscription=subscription,
                                payment_method=payment_method,
                                transaction_type='initial_payment',
                                status='completed',
                                amount=basic_plan.amount,
                                currency=basic_plan.currency,
                                ngenius_order_id=mit_order_id,
                                ngenius_payment_id=payment_id,
                                ngenius_reference=mit_reference,
                                completed_at=timezone.now(),
                                metadata={'order_response': mit_order, 'auto_created': True}
                            )
                            
                            # Activate subscription
                            subscription.status = 'active'
                            subscription.ngenius_payment_id = payment_id
                            subscription.save()
                            
                            # Create invoice
                            Invoice.objects.create(
                                company=company,
                                user=owner,
                                subscription=subscription,
                                transaction=transaction,
                                subtotal=basic_plan.amount,
                                total=basic_plan.amount,
                                currency=basic_plan.currency,
                                billing_name=owner.get_full_name() or owner.username,
                                billing_email=company.email or owner.email,
                                status='paid',
                                paid_date=timezone.now(),
                                line_items=[{
                                    'description': f'Auto-created subscription - {basic_plan.name}',
                                    'quantity': 1,
                                    'unit_price': float(basic_plan.amount),
                                    'total': float(basic_plan.amount)
                                }]
                            )
                            
                            print(f"[SUCCESS] Real MIT payment successful - subscription activated")
                            created_count += 1
                        else:
                            # Payment failed
                            PaymentTransaction.objects.create(
                                company=company,
                                user=owner,
                                subscription=subscription,
                                payment_method=payment_method,
                                transaction_type='initial_payment',
                                status='failed',
                                amount=basic_plan.amount,
                                currency=basic_plan.currency,
                                ngenius_order_id=mit_order_id,
                                ngenius_payment_id=payment_id,
                                ngenius_reference=mit_reference,
                                metadata={'order_response': mit_order, 'auto_created': True},
                                failure_reason=f"Payment state: {payment_state}"
                            )
                            print(f"[FAILED] MIT payment failed: {payment_state}")
                            failed_count += 1
                
                else:
                    # No payment method or token - cannot process MIT
                    print(f"[SKIP] No payment method or token found")
                    print(f"[ACTION REQUIRED] Company owner must complete CIT payment via web interface first:")
                    print(f"               http://127.0.0.1:8000/payment/setup-recurring/")
                    failed_count += 1
            
            except Exception as e:
                print(f"[ERROR] Failed to process {company.name}: {e}")
                import traceback
                traceback.print_exc()
                failed_count += 1
        
        print(f"\n[SUMMARY] Created: {created_count}, Failed: {failed_count}")

    def process_active_subscriptions_OLD(self):
        """Process MIT payments for active subscriptions due for renewal"""
        print("\n" + "-"*80)
        print("STEP 2: Processing MIT payments for active subscriptions")
        print("-"*80)
        
        # Find active subscriptions due for payment
        active_subs = UserSubscription.objects.filter(
            status='active',
            auto_renew=True,
            next_billing_date__lte=timezone.now()
        )
        
        print(f"[INFO] Found {active_subs.count()} subscriptions due for payment")
        
        if not active_subs.exists():
            print("[OK] No subscriptions due for payment")
            return
        
        ngenius = NGeniusService()
        mock_mode = getattr(settings, 'NGENIUS_MOCK_MODE', True)
        
        success_count = 0
        fail_count = 0
        
        for sub in active_subs:
            print(f"\n[PROCESSING] {sub.company.name} - Plan: {sub.plan.name if sub.plan else 'N/A'}")
            
            if not sub.payment_method or not sub.payment_method.token:
                print(f"[SKIP] No payment method or token")
                fail_count += 1
                continue
            
            try:
                if mock_mode:
                    # Mock mode
                    transaction = PaymentTransaction.objects.create(
                        company=sub.company,
                        user=sub.user,
                        subscription=sub,
                        payment_method=sub.payment_method,
                        transaction_type='recurring_payment',
                        status='completed',
                        amount=sub.amount,
                        currency=sub.currency,
                        ngenius_order_id=f'MOCK_MIT_{int(timezone.now().timestamp())}',
                        ngenius_payment_id=f'MOCK_MIT_PAY_{int(timezone.now().timestamp())}',
                        ngenius_reference=f'MIT-MOCK-{sub.company.slug}-{sub.id}-{int(timezone.now().timestamp())}',
                        completed_at=timezone.now(),
                        metadata={'mock_mode': True}
                    )
                    
                    # Update subscription
                    sub.next_billing_date = sub.next_billing_date + timedelta(days=30)
                    sub.save()
                    
                    # Create invoice
                    Invoice.objects.create(
                        company=sub.company,
                        user=sub.user,
                        subscription=sub,
                        transaction=transaction,
                        subtotal=sub.amount,
                        total=sub.amount,
                        currency=sub.currency,
                        billing_name=sub.user.get_full_name() or sub.user.username,
                        billing_email=sub.company.email or sub.user.email,
                        status='paid',
                        paid_date=timezone.now(),
                        line_items=[{
                            'description': f'Monthly subscription - {sub.plan.name if sub.plan else "Basic"}',
                            'quantity': 1,
                            'unit_price': float(sub.amount),
                            'total': float(sub.amount)
                        }]
                    )
                    
                    print(f"[SUCCESS] Mock MIT payment completed")
                    success_count += 1
                
                else:
                    # Real N-Genius MIT
                    mit_reference = f'MIT-{sub.company.slug}-{sub.id}-{int(timezone.now().timestamp())}'
                    
                    mit_order = ngenius.create_mit_payment(
                        payment_token=sub.payment_method.token,
                        amount=sub.amount,
                        currency=sub.currency,
                        reference=mit_reference,
                        customer_email=sub.company.email or sub.user.email
                    )
                    
                    mit_order_id = mit_order.get('_id')
                    
                    print(f"[WAITING] Giving N-Genius time to process MIT payment...")
                    time.sleep(10)
                    
                    print(f"[CHECK] Retrieving final order status...")
                    final_order = ngenius.get_order(mit_order_id)
                    order_state = final_order.get('state', 'UNKNOWN')
                    
                    print(f"[ORDER STATE] {order_state}")
                    
                    # Extract payment info
                    embedded_payments = final_order.get('_embedded', {}).get('payment', [])
                    if not embedded_payments:
                        print(f"[ERROR] No embedded payments found in order!")
                        raise Exception("No payment information found in order response")
                    
                    payment_info = embedded_payments[0]
                    payment_id = payment_info.get('_id')
                    payment_state = payment_info.get('state', 'UNKNOWN')
                    
                    print(f"[PAYMENT STATE] {payment_state} (Payment ID: {payment_id})")
                    
                    if payment_state in ['CAPTURED', 'PURCHASED', 'AUTHORISED']:
                        transaction = PaymentTransaction.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            payment_method=sub.payment_method,
                            transaction_type='recurring_payment',
                            status='completed',
                            amount=sub.amount,
                            currency=sub.currency,
                            ngenius_order_id=mit_order_id,
                            ngenius_payment_id=payment_id,
                            ngenius_reference=mit_reference,
                            completed_at=timezone.now(),
                            metadata={'order_response': mit_order}
                        )
                        
                        sub.next_billing_date = sub.next_billing_date + timedelta(days=30)
                        sub.save()
                        
                        Invoice.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            transaction=transaction,
                            subtotal=sub.amount,
                            total=sub.amount,
                            currency=sub.currency,
                            billing_name=sub.user.get_full_name() or sub.user.username,
                            billing_email=sub.company.email or sub.user.email,
                            status='paid',
                            paid_date=timezone.now(),
                            line_items=[{
                                'description': f'Monthly subscription - {sub.plan.name if sub.plan else "Basic"}',
                                'quantity': 1,
                                'unit_price': float(sub.amount),
                                'total': float(sub.amount)
                            }]
                        )
                        
                        print(f"[SUCCESS] Real MIT payment successful")
                        success_count += 1
                    else:
                        PaymentTransaction.objects.create(
                            company=sub.company,
                            user=sub.user,
                            subscription=sub,
                            payment_method=sub.payment_method,
                            transaction_type='recurring_payment',
                            status='failed',
                            amount=sub.amount,
                            currency=sub.currency,
                            ngenius_order_id=mit_order_id,
                            ngenius_payment_id=payment_id,
                            ngenius_reference=mit_reference,
                            metadata={'order_response': mit_order},
                            failure_reason=f"Payment state: {payment_state}"
                        )
                        print(f"[FAILED] MIT payment failed: {payment_state}")
                        fail_count += 1
            
            except Exception as e:
                print(f"[ERROR] Failed to process subscription {sub.id}: {e}")
                import traceback
                traceback.print_exc()
                fail_count += 1
        
        print(f"\n[SUMMARY] Success: {success_count}, Failed: {fail_count}")
