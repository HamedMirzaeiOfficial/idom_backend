from django.contrib import admin
from .models import (
    SubscriptionPlan, PaymentMethod, UserSubscription,
    PaymentTransaction, PaymentWebhook
)


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'plan_type', 'billing_cycle', 'amount', 'currency', 'trial_days', 'is_active', 'is_featured', 'order']
    list_filter = ['plan_type', 'billing_cycle', 'is_active', 'is_featured', 'company', 'created_at']
    search_fields = ['name', 'description', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information (Subscription Plans)', {
            'fields': ('company', 'name', 'slug', 'description', 'plan_type', 'billing_cycle', 'amount', 'currency'),
            'description': 'Monthly subscription plans for automatic payment from user accounts'
        }),
        ('Features and Limitations', {
            'fields': ('trial_days', 'max_users', 'max_cameras', 'features', 'is_active', 'is_featured', 'order'),
            'description': 'Plan features and limitations'
        }),
    )


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'method_type', 'card_type', 'card_last_four', 'card_expiry_month', 'card_expiry_year', 'is_default', 'is_active', 'is_verified', 'created_at']
    list_filter = ['method_type', 'card_type', 'is_default', 'is_active', 'is_verified', 'company', 'created_at']
    search_fields = ['user__username', 'user__email', 'card_last_four', 'token', 'ngenius_payment_token_id']
    readonly_fields = ['token', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information (Payment Methods - Card on File)', {
            'fields': ('user', 'company', 'method_type', 'is_default', 'is_active', 'is_verified'),
            'description': 'User payment methods (Card on File / Tokenization) for automatic monthly payments'
        }),
        ('Card Information', {
            'fields': ('card_type', 'card_last_four', 'card_expiry_month', 'card_expiry_year', 'cardholder_name'),
            'description': 'Card information (for display to user)'
        }),
        ('N-Genius Information', {
            'fields': ('token', 'ngenius_payment_token_id', 'metadata'),
            'description': 'Token and IDs from N-Genius for automatic payments'
        }),
    )


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['company', 'user', 'plan', 'status', 'amount', 'currency', 'billing_cycle', 'start_date', 'end_date', 'next_billing_date', 'auto_renew', 'created_at']
    list_filter = ['status', 'billing_cycle', 'auto_renew', 'company', 'created_at', 'start_date', 'end_date']
    search_fields = ['company__name', 'user__username', 'user__email', 'plan__name', 'ngenius_order_id', 'ngenius_payment_id']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information (User Subscriptions)', {
            'fields': ('company', 'user', 'plan', 'payment_method', 'status', 'amount', 'currency', 'billing_cycle'),
            'description': 'User subscriptions - automatic monthly payment from user accounts'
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


@admin.register(PaymentWebhook)
class PaymentWebhookAdmin(admin.ModelAdmin):
    list_display = ['event_type', 'webhook_id', 'status', 'related_transaction', 'related_subscription', 'processed_at', 'created_at']
    list_filter = ['event_type', 'status', 'created_at', 'processed_at']
    search_fields = ['webhook_id', 'event_type', 'error_message']
    readonly_fields = ['created_at', 'processed_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Basic Information (Payment Webhooks)', {
            'fields': ('event_type', 'webhook_id', 'payload', 'status'),
            'description': 'Webhooks received from N-Genius to notify about payment status'
        }),
        ('Processing', {
            'fields': ('processed_at', 'error_message', 'related_transaction', 'related_subscription'),
            'description': 'Webhook processing information and relation to transaction/subscription'
        }),
    )
