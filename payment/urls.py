from django.urls import path
from . import views
from . import views_callback

app_name = 'payment'

urlpatterns = [
    path('setup-recurring/', views.setup_subscription, name='setup_subscription'),
    path('subscription/', views.view_subscription, name='view_subscription'),
    path('callback/', views_callback.payment_callback, name='payment_callback'),
]
