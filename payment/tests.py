"""
Integration tests for Payment System
Test full flow without relying on external N-Genius API
"""
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock
from decimal import Decimal

from payment.models import (
    SubscriptionPlan, UserSubscription, PaymentMethod, 
    PaymentTransaction, Invoice
)
from organization.models import Company
from payment.ngenius_service import NGeniusService

User = get_user_model()


class CITPaymentFlowTest(TestCase):
    """Test Customer Initiated Transaction (CIT) flow"""
    
    def setUp(self):
        # Create test data
        self.user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123'
        )
        self.company = Company.objects.create(
            name='Test Company',
            slug='testcompany',
            email='company@test.com'
        )
        self.plan = SubscriptionPlan.objects.create(
            name='Basic',
            slug='basic',
            amount=Decimal('100.00'),
            currency='AED',
            max_users=10,
            max_cameras=5,
            is_active=True
        )
        self.client = Client()
        self.client.force_login(self.user)
    
    @patch('payment.ngenius_service.NGeniusService.create_order')
    def test_cit_payment_creates_order(self, mock_create_order):
        """Test that CIT payment creates N-Genius order correctly"""
        # Mock N-Genius response
        mock_create_order.return_value = {
            '_id': 'urn:order:test-order-123',
            '_links': {
                'payment': {
                    'href': 'https://paypage.sandbox.ngenius-payments.com/?code=test123'
                }
            },
            'state': 'AWAITING_PAYMENT'
        }
        
        # Submit payment form
        response = self.client.post('/payment/setup-recurring/', {
            'plan_id': self.plan.id,
            'card_number': '4012001037141112',
            'cardholder_name': 'Test User',
            'expiry_month': '12',
            'expiry_year': '2025',
            'cvv': '123'
        })
        
        # Check redirect to HPP
        self.assertEqual(response.status_code, 302)
        self.assertIn('paypage.sandbox.ngenius-payments.com', response.url)
        
        # Check PaymentMethod created
        payment_method = PaymentMethod.objects.filter(user=self.user).first()
        self.assertIsNotNone(payment_method)
        self.assertEqual(payment_method.card_number, '4012001037141112')
        self.assertEqual(payment_method.cvv, '123')
        
        # Check Subscription created
        subscription = UserSubscription.objects.filter(user=self.user).first()
        self.assertIsNotNone(subscription)
        self.assertEqual(subscription.status, 'pending')
        self.assertEqual(subscription.plan, self.plan)
    
    @patch('payment.ngenius_service.NGeniusService.get_order')
    def test_callback_processes_successful_payment(self, mock_get_order):
        """Test callback processes successful payment and activates subscription"""
        # Create pending subscription
        payment_method = PaymentMethod.objects.create(
            user=self.user,
            company=self.company,
            method_type='card',
            card_number='4012001037141112',
            card_last_four='1112',
            cvv='123',
            is_active=True
        )
        subscription = UserSubscription.objects.create(
            company=self.company,
            user=self.user,
            plan=self.plan,
            payment_method=payment_method,
            status='pending',
            amount=self.plan.amount,
            currency=self.plan.currency,
            billing_cycle='monthly'
        )
        transaction = PaymentTransaction.objects.create(
            company=self.company,
            user=self.user,
            subscription=subscription,
            transaction_type='initial_payment',
            status='pending',
            amount=self.plan.amount,
            currency=self.plan.currency,
            ngenius_order_id='urn:order:test-order-123',
            ngenius_reference='TEST-REF-123'
        )
        
        # Mock N-Genius response with successful payment
        mock_get_order.return_value = {
            '_id': 'urn:order:test-order-123',
            'state': 'CAPTURED',
            '_embedded': {
                'payment': [{
                    '_id': 'urn:payment:test-payment-123',
                    'state': 'PURCHASED',
                    'paymentMethod': {
                        'expiry': '2025-12',
                        'cardholderName': 'Test User',
                        'name': 'VISA',
                        'pan': '401200******1112'
                    }
                }]
            }
        }
        
        # Call callback
        response = self.client.get(f'/payment/callback/?ref=TEST-REF-123')
        
        # Check subscription activated
        subscription.refresh_from_db()
        self.assertEqual(subscription.status, 'active')
        
        # Check transaction completed
        transaction.refresh_from_db()
        self.assertEqual(transaction.status, 'completed')
        
        # Check invoice created
        invoice = Invoice.objects.filter(subscription=subscription).first()
        self.assertIsNotNone(invoice)
        self.assertEqual(invoice.status, 'paid')


class MITPaymentFlowTest(TestCase):
    """Test Merchant Initiated Transaction (MIT) flow"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123'
        )
        self.company = Company.objects.create(
            name='Test Company',
            slug='testcompany',
            email='company@test.com'
        )
        self.plan = SubscriptionPlan.objects.create(
            name='Basic',
            slug='basic',
            amount=Decimal('100.00'),
            currency='AED',
            is_active=True
        )
        self.payment_method = PaymentMethod.objects.create(
            user=self.user,
            company=self.company,
            method_type='card',
            card_number='4012001037141112',
            card_last_four='1112',
            cvv='123',
            token='ptok_test_token_123',  # Real-looking token
            is_verified=True,
            is_active=True
        )
    
    @patch('payment.ngenius_service.NGeniusService.create_mit_payment')
    @patch('payment.ngenius_service.NGeniusService.get_order')
    def test_mit_payment_with_valid_token(self, mock_get_order, mock_create_mit):
        """Test MIT payment with valid token creates subscription"""
        # Mock MIT payment creation
        mock_create_mit.return_value = {
            '_id': 'urn:order:mit-order-123',
            'state': 'AWAITING_PAYMENT',
            '_embedded': {
                'payment': [{
                    '_id': 'urn:payment:mit-payment-123',
                    'state': 'STARTED'
                }]
            }
        }
        
        # Mock order retrieval (after payment processed)
        mock_get_order.return_value = {
            '_id': 'urn:order:mit-order-123',
            'state': 'CAPTURED',
            '_embedded': {
                'payment': [{
                    '_id': 'urn:payment:mit-payment-123',
                    'state': 'CAPTURED'
                }]
            }
        }
        
        # Import and run command
        from payment.management.commands.process_monthly_payments import Command
        command = Command()
        command.handle()
        
        # Check subscription created and active
        subscription = UserSubscription.objects.filter(
            user=self.user,
            company=self.company
        ).first()
        self.assertIsNotNone(subscription)
        self.assertEqual(subscription.status, 'active')
        
        # Check transaction created
        transaction = PaymentTransaction.objects.filter(
            subscription=subscription
        ).first()
        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.status, 'completed')
        
        # Check invoice created
        invoice = Invoice.objects.filter(subscription=subscription).first()
        self.assertIsNotNone(invoice)


class ErrorHandlingTest(TestCase):
    """Test error handling in payment flows"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123'
        )
        self.company = Company.objects.create(
            name='Test Company',
            slug='testcompany'
        )
        self.client = Client()
        self.client.force_login(self.user)
    
    @patch('payment.ngenius_service.NGeniusService.create_order')
    def test_handles_ngenius_api_error(self, mock_create_order):
        """Test system handles N-Genius API errors gracefully"""
        # Mock API error
        mock_create_order.side_effect = Exception("API Error")
        
        # Try to create payment
        plan = SubscriptionPlan.objects.create(
            name='Basic', slug='basic', amount=Decimal('100'),
            currency='AED', is_active=True
        )
        
        response = self.client.post('/payment/setup-recurring/', {
            'plan_id': plan.id,
            'card_number': '4012001037141112',
            'cardholder_name': 'Test',
            'expiry_month': '12',
            'expiry_year': '2025',
            'cvv': '123'
        })
        
        # Should not crash, should show error message
        self.assertEqual(response.status_code, 200)
        # Check error message displayed (exact implementation depends on your views)


# Run tests:
# python manage.py test payment.tests

