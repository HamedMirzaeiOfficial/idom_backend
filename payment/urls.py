from django.urls import path
from . import views
from . import views_recurring

app_name = 'payment'

urlpatterns = [
    path('', views.payment_page, name='payment_page'),
    path('create-subscription/', views.create_subscription, name='create_subscription'),
    path('save-method/', views.save_payment_method, name='save_payment_method'),
    path('webhook/', views.payment_webhook, name='payment_webhook'),
    path('success/', views.payment_success, name='payment_success'),
    path('failed/', views.payment_failed, name='payment_failed'),
    # Recurring Payments
    path('setup-recurring/', views_recurring.setup_recurring_payment, name='setup_recurring_payment'),
    path('subscription/', views_recurring.subscription_details, name='subscription_details'),
    path('subscription/<int:subscription_id>/cancel/', views_recurring.cancel_subscription, name='cancel_subscription'),
    path('webhook/ngenius/', views_recurring.ngenius_webhook, name='ngenius_webhook'),
]

