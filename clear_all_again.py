import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from payment.models import UserSubscription, PaymentTransaction, PaymentMethod, Invoice

print("="*60)
print("Clearing ALL Payment Data (for fresh start)")
print("="*60)

subs = UserSubscription.objects.all()
print(f"[DELETE] {subs.count()} subscriptions")
subs.delete()

trans = PaymentTransaction.objects.all()
print(f"[DELETE] {trans.count()} transactions")
trans.delete()

methods = PaymentMethod.objects.all()
print(f"[DELETE] {methods.count()} payment methods")
methods.delete()

invoices = Invoice.objects.all()
print(f"[DELETE] {invoices.count()} invoices")
invoices.delete()

print("\n[SUCCESS] Ready for fresh CIT payment!")
print("="*60)

