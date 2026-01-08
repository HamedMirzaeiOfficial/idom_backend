from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal

User = get_user_model()


class SubscriptionPlan(models.Model):
    """Simple subscription plans (Basic, Premium, Enterprise, etc.)"""
    
    name = models.CharField(max_length=100, unique=True, verbose_name='Plan Name',
                           help_text='e.g., Basic, Premium, Enterprise')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='Description')
    
    # Pricing
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Monthly Amount')
    currency = models.CharField(max_length=3, default='AED', verbose_name='Currency')
    
    # Features (simple JSON)
    max_users = models.IntegerField(null=True, blank=True, verbose_name='Max Users')
    max_cameras = models.IntegerField(null=True, blank=True, verbose_name='Max Cameras')
    features = models.JSONField(default=list, null=True, blank=True,
                               verbose_name='Features List',
                               help_text='["Feature 1", "Feature 2", ...]')
    
    # Status
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    display_order = models.IntegerField(default=0, verbose_name='Display Order')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Subscription Plan"
        verbose_name_plural = "Subscription Plans"
        ordering = ['display_order', 'amount']
    
    def __str__(self):
        return f"{self.name} - {self.amount} {self.currency}/month"


class PaymentMethod(models.Model):
    """Monthly subscription plans"""
    class PlanType(models.TextChoices):
        MONTHLY = 'monthly', 'Monthly'
        QUARTERLY = 'quarterly', 'Quarterly'
        YEARLY = 'yearly', 'Yearly'
        CUSTOM = 'custom', 'Custom'

    class BillingCycle(models.TextChoices):
        MONTHLY = 'monthly', 'Monthly'
        QUARTERLY = 'quarterly', 'Quarterly'
        YEARLY = 'yearly', 'Yearly'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='subscription_plans',
                               null=True, blank=True, verbose_name='Company',
                               help_text='If empty, plan is public')
    name = models.CharField(max_length=200, verbose_name='Plan Name',
                           help_text='Example: Basic Plan, Premium Plan, Enterprise')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='Description')
    plan_type = models.CharField(max_length=20, choices=PlanType.choices,
                                default=PlanType.MONTHLY, verbose_name='Plan Type')
    billing_cycle = models.CharField(max_length=20, choices=BillingCycle.choices,
                                     default=BillingCycle.MONTHLY, verbose_name='Billing Cycle',
                                     help_text='Monthly, Quarterly, Yearly')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Amount (IRR)',
                                help_text='Subscription amount')
    currency = models.CharField(max_length=3, default='IRR', verbose_name='Currency',
                               help_text='IRR, USD, AED, etc.')
    trial_days = models.IntegerField(default=0, verbose_name='Trial Days',
                                    help_text='Number of free days')
    max_users = models.IntegerField(null=True, blank=True, verbose_name='Max Users',
                                   help_text='Maximum number of allowed users')
    max_cameras = models.IntegerField(null=True, blank=True, verbose_name='Max Cameras',
                                     help_text='Maximum number of allowed cameras')
    features = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='Features',
                               help_text='List of plan features as JSON')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    is_featured = models.BooleanField(default=False, verbose_name='Is Featured')
    order = models.IntegerField(default=0, verbose_name='Display Order')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Subscription Plan"
        verbose_name_plural = "Subscription Plans"
        ordering = ['order', 'amount']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['plan_type', 'billing_cycle']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_billing_cycle_display()}"


class PaymentMethod(models.Model):
    """User payment methods (Card on File / Tokenization)"""
    class MethodType(models.TextChoices):
        CARD = 'card', 'Card'
        APPLE_PAY = 'apple_pay', 'Apple Pay'
        SAMSUNG_PAY = 'samsung_pay', 'Samsung Pay'
        GOOGLE_PAY = 'google_pay', 'Google Pay'
        UNIONPAY = 'unionpay', 'UnionPay International'

    class CardType(models.TextChoices):
        VISA = 'visa', 'Visa'
        MASTERCARD = 'mastercard', 'Mastercard'
        AMEX = 'amex', 'American Express'
        OTHER = 'other', 'Other'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_methods',
                            verbose_name='User')
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='payment_methods',
                               null=True, blank=True, verbose_name='Company')
    method_type = models.CharField(max_length=20, choices=MethodType.choices,
                                  default=MethodType.CARD, verbose_name='Method Type')
    card_type = models.CharField(max_length=20, choices=CardType.choices,
                                null=True, blank=True, verbose_name='Card Type')
    card_number = models.CharField(max_length=20, null=True, blank=True,
                                  verbose_name='Card Number',
                                  help_text='Full card number')
    card_last_four = models.CharField(max_length=4, null=True, blank=True,
                                     verbose_name='Card Last Four',
                                     help_text='Example: 1234')
    card_expiry_month = models.IntegerField(null=True, blank=True,
                                           verbose_name='Card Expiry Month',
                                           help_text='1-12')
    card_expiry_year = models.IntegerField(null=True, blank=True,
                                          verbose_name='Card Expiry Year',
                                          help_text='Example: 2025')
    cardholder_name = models.CharField(max_length=200, null=True, blank=True,
                                      verbose_name='Cardholder Name')
    cvv = models.CharField(max_length=4, null=True, blank=True,
                          verbose_name='CVV',
                          help_text='Card security code')
    token = models.CharField(max_length=500, unique=True, verbose_name='Token',
                            help_text='N-Genius Token for Card on File')
    ngenius_payment_token_id = models.CharField(max_length=200, null=True, blank=True,
                                               verbose_name='N-Genius Payment Token ID',
                                               help_text='Token ID from N-Genius API')
    is_default = models.BooleanField(default=False, verbose_name='Is Default',
                                    help_text='Default payment method for automatic payments')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    is_verified = models.BooleanField(default=False, verbose_name='Is Verified')
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='Metadata',
                               help_text='Additional information from N-Genius')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "Payment Method"
        verbose_name_plural = "Payment Methods"
        ordering = ['-is_default', '-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['token']),
            models.Index(fields=['ngenius_payment_token_id']),
        ]

    def __str__(self):
        if self.card_last_four:
            return f"{self.get_card_type_display()} ****{self.card_last_four}"
        return f"{self.get_method_type_display()} - {self.user.username}"

    def save(self, *args, **kwargs):
        if self.is_default:
            PaymentMethod.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)


class UserSubscription(models.Model):
    """User subscriptions"""
    class SubscriptionStatus(models.TextChoices):
        ACTIVE = 'active', 'Active'
        TRIAL = 'trial', 'Trial'
        PENDING = 'pending', 'Pending Payment'
        PAST_DUE = 'past_due', 'Past Due'
        CANCELLED = 'cancelled', 'Cancelled'
        EXPIRED = 'expired', 'Expired'
        SUSPENDED = 'suspended', 'Suspended'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='subscriptions',
                               verbose_name='Company')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions',
                            verbose_name='User')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, 
                            related_name='subscriptions', verbose_name='Plan',
                            null=True, blank=True,
                            help_text='Selected subscription plan (optional for backward compatibility)')
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='subscriptions', verbose_name='Payment Method',
                                       help_text='Payment method for automatic payments')
    status = models.CharField(max_length=20, choices=SubscriptionStatus.choices,
                             default=SubscriptionStatus.PENDING, verbose_name='Status')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Amount (IRR)',
                                help_text='Subscription amount')
    currency = models.CharField(max_length=3, default='IRR', verbose_name='Currency')
    billing_cycle = models.CharField(max_length=20, verbose_name='Billing Cycle',
                                    help_text='Monthly, Quarterly, Yearly')
    start_date = models.DateTimeField(verbose_name='Start Date',
                                     help_text='Subscription start date')
    end_date = models.DateTimeField(verbose_name='End Date',
                                    help_text='Subscription end date')
    next_billing_date = models.DateTimeField(null=True, blank=True, verbose_name='Next Billing Date',
                                            help_text='Next automatic payment date')
    trial_end_date = models.DateTimeField(null=True, blank=True, verbose_name='Trial End Date',
                                         help_text='Free trial end date')
    auto_renew = models.BooleanField(default=True, verbose_name='Auto Renew',
                                    help_text='Automatic subscription renewal')
    cancelled_at = models.DateTimeField(null=True, blank=True, verbose_name='Cancelled At',
                                       help_text='Subscription cancellation date')
    cancelled_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='cancelled_subscriptions', verbose_name='Cancelled By')
    cancellation_reason = models.TextField(null=True, blank=True, verbose_name='Cancellation Reason')
    ngenius_order_id = models.CharField(max_length=200, null=True, blank=True,
                                       verbose_name='N-Genius Order ID',
                                       help_text='Order ID from N-Genius')
    ngenius_payment_id = models.CharField(max_length=200, null=True, blank=True,
                                        verbose_name='N-Genius Payment ID',
                                        help_text='Payment ID from N-Genius')
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='Metadata')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')

    class Meta:
        verbose_name = "User Subscription"
        verbose_name_plural = "User Subscriptions"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'next_billing_date']),
            models.Index(fields=['next_billing_date']),
            models.Index(fields=['ngenius_order_id']),
            models.Index(fields=['ngenius_payment_id']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.plan.name if self.plan else 'No Plan'} - {self.get_status_display()}"

    def is_active(self):
        return self.status == self.SubscriptionStatus.ACTIVE or self.status == self.SubscriptionStatus.TRIAL

    def days_remaining(self):
        if self.end_date:
            delta = self.end_date - timezone.now()
            return max(0, delta.days)
        return 0


class PaymentTransaction(models.Model):
    """Payment transactions"""
    class TransactionStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        CANCELLED = 'cancelled', 'Cancelled'
        REFUNDED = 'refunded', 'Refunded'
        PARTIALLY_REFUNDED = 'partially_refunded', 'Partially Refunded'

    class TransactionType(models.TextChoices):
        SUBSCRIPTION = 'subscription', 'Subscription'
        RENEWAL = 'renewal', 'Renewal'
        UPGRADE = 'upgrade', 'Upgrade'
        DOWNGRADE = 'downgrade', 'Downgrade'
        ONE_TIME = 'one_time', 'One Time'
        REFUND = 'refund', 'Refund'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='payment_transactions',
                               verbose_name='Company')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_transactions',
                            verbose_name='User')
    subscription = models.ForeignKey(UserSubscription, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='transactions', verbose_name='Subscription',
                                    help_text='If related to subscription')
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='transactions', verbose_name='Payment Method')
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices,
                                       default=TransactionType.SUBSCRIPTION, verbose_name='Transaction Type')
    status = models.CharField(max_length=20, choices=TransactionStatus.choices,
                             default=TransactionStatus.PENDING, verbose_name='Status')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Amount (IRR)')
    currency = models.CharField(max_length=3, default='IRR', verbose_name='Currency')
    description = models.TextField(null=True, blank=True, verbose_name='Description')
    ngenius_order_id = models.CharField(max_length=200, null=True, blank=True,
                                       verbose_name='N-Genius Order ID')
    ngenius_payment_id = models.CharField(max_length=200, null=True, blank=True,
                                         verbose_name='N-Genius Payment ID')
    ngenius_reference = models.CharField(max_length=200, null=True, blank=True,
                                        verbose_name='N-Genius Reference',
                                        help_text='Payment reference from N-Genius')
    failure_reason = models.TextField(null=True, blank=True, verbose_name='Failure Reason',
                                     help_text='If transaction failed')
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='Metadata',
                               help_text='Additional information from N-Genius')
    webhook_received = models.BooleanField(default=False, verbose_name='Webhook Received',
                                          help_text='Whether webhook was received from N-Genius')
    webhook_data = models.JSONField(default=dict, null=True, blank=True,
                                   verbose_name='Webhook Data',
                                   help_text='Data received from webhook')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Completed At')

    class Meta:
        verbose_name = "Payment Transaction"
        verbose_name_plural = "Payment Transactions"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['subscription', 'status']),
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['ngenius_order_id']),
            models.Index(fields=['ngenius_payment_id']),
            models.Index(fields=['ngenius_reference']),
        ]

    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.amount} {self.currency} - {self.get_status_display()}"


class Invoice(models.Model):
    """
    Invoice/Receipt for completed payments
    Generated automatically after each successful payment
    """
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        ISSUED = 'issued', 'Issued'
        PAID = 'paid', 'Paid'
        CANCELLED = 'cancelled', 'Cancelled'
    
    # Relations
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE,
                                related_name='invoices', verbose_name='Company')
    user = models.ForeignKey(User, on_delete=models.CASCADE,
                            related_name='invoices', verbose_name='User')
    subscription = models.ForeignKey('UserSubscription', on_delete=models.CASCADE,
                                    related_name='invoices', verbose_name='Subscription',
                                    null=True, blank=True)
    transaction = models.OneToOneField('PaymentTransaction', on_delete=models.CASCADE,
                                      related_name='invoice', verbose_name='Transaction')
    
    # Invoice Details
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name='Invoice Number',
                                     help_text='Auto-generated unique invoice number')
    status = models.CharField(max_length=20, choices=Status.choices,
                             default=Status.DRAFT, verbose_name='Status')
    
    # Amounts
    subtotal = models.DecimalField(max_digits=10, decimal_places=2,
                                   verbose_name='Subtotal')
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'),
                                   verbose_name='Tax Rate (%)')
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'),
                                     verbose_name='Tax Amount')
    total = models.DecimalField(max_digits=10, decimal_places=2,
                               verbose_name='Total Amount')
    currency = models.CharField(max_length=3, default='AED', verbose_name='Currency')
    
    # Dates
    issue_date = models.DateTimeField(default=timezone.now, verbose_name='Issue Date')
    due_date = models.DateTimeField(null=True, blank=True, verbose_name='Due Date')
    paid_date = models.DateTimeField(null=True, blank=True, verbose_name='Paid Date')
    
    # Billing Info
    billing_name = models.CharField(max_length=200, verbose_name='Billing Name')
    billing_email = models.EmailField(verbose_name='Billing Email')
    billing_address = models.TextField(null=True, blank=True, verbose_name='Billing Address')
    
    # Line Items (stored as JSON for flexibility)
    line_items = models.JSONField(default=list, verbose_name='Line Items',
                                  help_text='List of invoice line items')
    
    # Notes
    notes = models.TextField(null=True, blank=True, verbose_name='Notes')
    
    # Metadata
    metadata = models.JSONField(default=dict, null=True, blank=True,
                               verbose_name='Metadata')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    
    class Meta:
        verbose_name = "Invoice"
        verbose_name_plural = "Invoices"
        ordering = ['-issue_date']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['invoice_number']),
            models.Index(fields=['issue_date']),
            models.Index(fields=['status', 'due_date']),
        ]
    
    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.company.name} - {self.total} {self.currency}"
    
    def save(self, *args, **kwargs):
        # Auto-generate invoice number if not set
        if not self.invoice_number:
            # Format: INV-YYYYMMDD-XXXX
            today = timezone.now()
            prefix = f"INV-{today.strftime('%Y%m%d')}"
            
            # Get last invoice number for today
            last_invoice = Invoice.objects.filter(
                invoice_number__startswith=prefix
            ).order_by('-invoice_number').first()
            
            if last_invoice:
                # Extract sequence number and increment
                last_seq = int(last_invoice.invoice_number.split('-')[-1])
                new_seq = last_seq + 1
            else:
                new_seq = 1
            
            self.invoice_number = f"{prefix}-{new_seq:04d}"
        
        # Calculate tax and total if not set
        if not self.tax_amount:
            self.tax_amount = (self.subtotal * self.tax_rate) / Decimal('100')
        
        if not self.total:
            self.total = self.subtotal + self.tax_amount
        
        super().save(*args, **kwargs)
