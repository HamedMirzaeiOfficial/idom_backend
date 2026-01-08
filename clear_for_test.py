import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from payment.models import UserSubscription, PaymentTransaction, PaymentMethod, Invoice

print("="*60)
print("Clearing for fresh test")
print("="*60)

UserSubscription.objects.all().delete()
PaymentTransaction.objects.all().delete()
PaymentMethod.objects.all().delete()
Invoice.objects.all().delete()

print("[SUCCESS] Ready for CIT payment with savedCard.cardToken!")
print("="*60)

