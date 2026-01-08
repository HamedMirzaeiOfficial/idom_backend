"""
Test N-Genius Recurring Payments API
Tests if N-Genius Sandbox supports automatic recurring payments
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from payment.ngenius_service import NGeniusService
from django.conf import settings

def test_recurring_payment():
    """Test creating a recurring payment with N-Genius"""
    print("\n" + "="*80)
    print("TESTING N-GENIUS RECURRING PAYMENTS API")
    print("="*80)
    
    # Initialize service
    ngenius = NGeniusService()
    
    # Test card details (N-Genius sandbox test card)
    test_data = {
        'amount': 100.00,
        'currency': 'AED',
        'email': 'test@example.com',
        'card_number': '4012001037141112',  # N-Genius test card
        'expiry_month': 12,
        'expiry_year': 2030,  # Changed to future date (was 2025, which might be considered expired)
        'cvv': '123',
        'cardholder_name': 'Test Customer',
        'frequency': 'MONTHLY',  # Try: DAILY, WEEKLY, MONTHLY, ANNUALLY
        'merchant_order_ref': 'TEST-REC-002'  # Changed reference
    }
    
    print("\n[TEST DATA]")
    print(f"  Amount: {test_data['amount']} {test_data['currency']}")
    print(f"  Email: {test_data['email']}")
    print(f"  Card: {test_data['card_number'][-4:]}")
    print(f"  Frequency: {test_data['frequency']}")
    print(f"  Merchant Ref: {test_data['merchant_order_ref']}")
    
    try:
        print("\n[STEP 1] Creating recurring payment...")
        result = ngenius.create_recurring_payment(**test_data)
        
        print("\n" + "="*80)
        print("SUCCESS! Recurring Payment Created")
        print("="*80)
        
        # Extract important info
        state = result.get('state', 'UNKNOWN')
        recurring_id = result.get('_id', 'N/A')
        reference = result.get('reference', 'N/A')
        
        print(f"\n[RESULT]")
        print(f"  State: {state}")
        print(f"  ID: {recurring_id}")
        print(f"  Reference: {reference}")
        
        # Check if active
        if state == 'ACTIVE':
            print("\n[SUCCESS] RECURRING PAYMENT IS ACTIVE!")
            print("   N-Genius will automatically charge this card every month!")
            print("   No need for cron jobs or manual MIT payments!")
        elif state == 'PENDING':
            print("\n[WARNING] RECURRING PAYMENT IS PENDING")
            print("   May need additional action or approval")
        else:
            print(f"\n[ERROR] UNEXPECTED STATE: {state}")
            print("   Check N-Genius dashboard for details")
        
        print("\n" + "="*80)
        print("FULL RESPONSE:")
        print("="*80)
        import json
        print(json.dumps(result, indent=2))
        
        return True
        
    except Exception as e:
        print("\n" + "="*80)
        print("FAILED! Recurring Payment API Not Working")
        print("="*80)
        print(f"\n[ERROR] {e}")
        
        # Check if it's a 404 (endpoint doesn't exist)
        if '404' in str(e):
            print("\n[WARNING] The recurring-payment endpoint doesn't exist!")
            print("   This means N-Genius Sandbox may not support this API.")
            print("   We should stick with CIT + MIT approach.")
        elif '403' in str(e) or '401' in str(e):
            print("\n[WARNING] Authentication error!")
            print("   Your account may not have recurring payments enabled.")
        elif '422' in str(e):
            print("\n[WARNING] Invalid request format!")
            print("   Check the payload structure.")
        
        return False


if __name__ == '__main__':
    print("\n" + "#"*80)
    print("# N-GENIUS RECURRING PAYMENTS API TEST")
    print("#"*80)
    
    success = test_recurring_payment()
    
    print("\n" + "#"*80)
    if success:
        print("# [SUCCESS] TEST PASSED - Recurring Payments API Works!")
        print("#")
        print("# Next Steps:")
        print("#  1. Update views.py to use create_recurring_payment()")
        print("#  2. Remove cron job and management command")
        print("#  3. Let N-Genius handle automatic monthly charges")
    else:
        print("# [FAILED] TEST FAILED - Recurring Payments API Not Available")
        print("#")
        print("# Next Steps:")
        print("#  1. Keep current CIT + MIT approach")
        print("#  2. Keep cron job for monthly processing")
        print("#  3. Contact N-Genius to enable recurring payments")
    print("#"*80 + "\n")

