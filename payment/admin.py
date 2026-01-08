from django.contrib import admin
from .models import SubscriptionPlan, PaymentMethod, UserSubscription, PaymentTransaction, Invoice


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'amount', 'currency', 'max_users', 'max_cameras', 'is_active', 'display_order']
    list_filter = ['is_active', 'currency']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'is_active', 'display_order'),
            'description': 'Subscription plans (Basic, Premium, Enterprise, etc.)'
        }),
        ('Pricing', {
            'fields': ('amount', 'currency'),
            'description': 'Monthly subscription pricing'
        }),
        ('Features & Limits', {
            'fields': ('max_users', 'max_cameras', 'features'),
            'description': 'Plan features and limitations'
        }),
    )


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'method_type', 'card_type', 'card_last_four', 'card_expiry_month', 'card_expiry_year', 'is_default', 'is_active', 'is_verified', 'created_at']
    list_filter = ['method_type', 'card_type', 'is_default', 'is_active', 'is_verified', 'company', 'created_at']
    search_fields = ['user__username', 'user__email', 'card_number', 'card_last_four', 'token', 'ngenius_payment_token_id']
    readonly_fields = ['token', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information (Payment Methods - Card on File)', {
            'fields': ('user', 'company', 'method_type', 'is_default', 'is_active', 'is_verified'),
            'description': 'User payment methods (Card on File / Tokenization) for automatic monthly payments'
        }),
        ('Card Information', {
            'fields': ('card_number', 'card_last_four', 'card_type', 'card_expiry_month', 'card_expiry_year', 'cardholder_name', 'cvv'),
            'description': 'Complete card information - Full card number and CVV are stored for recurring payments'
        }),
        ('N-Genius Information', {
            'fields': ('token', 'ngenius_payment_token_id', 'metadata'),
            'description': 'Token and IDs from N-Genius for automatic payments'
        }),
    )


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['company', 'user', 'plan', 'status', 'amount', 'currency', 'billing_cycle', 'start_date', 'end_date', 'next_billing_date', 'auto_renew', 'created_at']
    list_filter = ['status', 'billing_cycle', 'auto_renew', 'plan', 'company', 'created_at', 'start_date', 'end_date']
    search_fields = ['company__name', 'user__username', 'user__email', 'plan__name', 'ngenius_order_id', 'ngenius_payment_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information (User Subscriptions)', {
            'fields': ('company', 'user', 'plan', 'payment_method', 'status', 'amount', 'currency', 'billing_cycle'),
            'description': 'User subscriptions with selected plan (Basic/Premium/Enterprise)'
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date', 'next_billing_date', 'trial_end_date'),
            'description': 'Start date, end date, and next payment date'
        }),
        ('Renewal and Cancellation', {
            'fields': ('auto_renew', 'cancelled_at', 'cancelled_by', 'cancellation_reason'),
            'description': 'Auto renewal settings and cancellation information'
        }),
        ('N-Genius Information', {
            'fields': ('ngenius_order_id', 'ngenius_payment_id', 'metadata'),
            'description': 'Order and payment IDs from N-Genius'
        }),
    )


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ['company', 'user', 'subscription', 'transaction_type', 'status', 'amount', 'currency', 'ngenius_reference', 'webhook_received', 'created_at', 'completed_at']
    list_filter = ['transaction_type', 'status', 'webhook_received', 'company', 'created_at', 'completed_at']
    search_fields = ['company__name', 'user__username', 'user__email', 'ngenius_order_id', 'ngenius_payment_id', 'ngenius_reference', 'description']
    readonly_fields = ['created_at', 'updated_at', 'completed_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information (Payment Transactions)', {
            'fields': ('company', 'user', 'subscription', 'payment_method', 'transaction_type', 'status', 'amount', 'currency', 'description'),
            'description': 'Payment transactions - automatic monthly payments from user accounts'
        }),
        ('N-Genius Information', {
            'fields': ('ngenius_order_id', 'ngenius_payment_id', 'ngenius_reference', 'metadata'),
            'description': 'Transaction IDs from N-Genius API'
        }),
        ('Webhook and Errors', {
            'fields': ('webhook_received', 'webhook_data', 'failure_reason'),
            'description': 'Webhook information and failure reason (if any)'
        }),
    )


# REMOVED: PaymentWebhook - Not used in current implementation


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'company', 'user', 'status', 'total', 'currency', 'issue_date', 'paid_date']
    list_filter = ['status', 'issue_date', 'paid_date', 'company']
    search_fields = ['invoice_number', 'company__name', 'user__username', 'user__email', 'billing_name', 'billing_email']
    readonly_fields = ['invoice_number', 'created_at', 'updated_at']
    date_hierarchy = 'issue_date'
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'status', 'company', 'user', 'subscription', 'transaction'),
            'description': 'Basic invoice details and relations'
        }),
        ('Amounts', {
            'fields': ('subtotal', 'tax_rate', 'tax_amount', 'total', 'currency'),
            'description': 'Financial details'
        }),
        ('Dates', {
            'fields': ('issue_date', 'due_date', 'paid_date'),
            'description': 'Important dates'
        }),
        ('Billing Information', {
            'fields': ('billing_name', 'billing_email', 'billing_address'),
            'description': 'Customer billing details'
        }),
        ('Line Items & Notes', {
            'fields': ('line_items', 'notes', 'metadata'),
            'description': 'Invoice line items and additional information'
        }),
    )
