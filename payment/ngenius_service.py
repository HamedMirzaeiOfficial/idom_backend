"""
N-Genius Payment API Service for Recurring Payments
Based on: https://docs.ngenius-payments.com/reference/recurring-payments-via-api
"""
import requests
import json
from django.conf import settings
from decimal import Decimal


class NGeniusService:
    """Service for interacting with N-Genius Payment API"""
    
    def __init__(self):
        self.api_key = getattr(settings, 'NGENIUS_API_KEY', '')
        self.outlet_id = getattr(settings, 'NGENIUS_OUTLET_ID', '')
        self.base_url = getattr(settings, 'NGENIUS_BASE_URL', 'https://api-gateway.sandbox.ngenius-payments.com')
        self.access_token = None
    
    def get_access_token(self):
        """Request access token from N-Genius"""
        url = f"{self.base_url}/identity/auth/access-token"
        headers = {
            'Authorization': f'Basic {self.api_key}',
            'Content-Type': 'application/vnd.ni-identity.v1+json'
        }
        
        try:
            response = requests.post(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            self.access_token = data.get('access_token')
            return self.access_token
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to get access token: {str(e)}")
    
    def _get_headers(self):
        """Get headers with access token"""
        if not self.access_token:
            self.get_access_token()
        
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/vnd.ni-payment.v2+json',
            'Accept': 'application/vnd.ni-payment.v2+json'
        }
    
    def create_recurring_payment_order(self, amount, currency, frequency, card_details, company_name, customer_email=None):
        """
        Create a recurring payment order
        
        Args:
            amount: Payment amount (Decimal)
            currency: Currency code (e.g., 'AED')
            frequency: 'daily', 'weekly', 'monthly', 'annually'
            card_details: Dict with card_number, expiry_month, expiry_year, cvv, cardholder_name
            company_name: Company name for order reference
            customer_email: Optional customer email
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders"
        headers = self._get_headers()
        
        # Convert amount to minor units (cents/pennies)
        amount_in_minor = int(float(amount) * 100)
        
        # Map frequency to N-Genius format
        frequency_map = {
            'daily': 'DAILY',
            'weekly': 'WEEKLY',
            'monthly': 'MONTHLY',
            'annually': 'ANNUAL'
        }
        
        order_data = {
            "action": "SALE",
            "amount": {
                "currencyCode": currency,
                "value": amount_in_minor
            },
            "billingAddress": {
                "firstName": card_details.get('cardholder_name', '').split()[0] if card_details.get('cardholder_name') else '',
                "lastName": ' '.join(card_details.get('cardholder_name', '').split()[1:]) if card_details.get('cardholder_name') and len(card_details.get('cardholder_name', '').split()) > 1 else '',
            },
            "emailAddress": customer_email or '',
            "merchantOrderReference": f"REC-{company_name.replace(' ', '-')}-{frequency}",
            "recurring": {
                "frequency": frequency_map.get(frequency.lower(), 'MONTHLY'),
                "type": "MIT"
            },
            "paymentMethods": ["CARD"],
            "language": "en"
        }
        
        try:
            response = requests.post(url, headers=headers, json=order_data)
            response.raise_for_status()
            order_response = response.json()
            
            # Now process card payment for this order
            order_ref = order_response.get('_links', {}).get('payment', {}).get('href', '').split('/')[-1]
            payment_result = self.process_card_payment(order_ref, card_details)
            
            return {
                'order': order_response,
                'payment': payment_result,
                'order_ref': order_ref
            }
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to create recurring payment order: {str(e)}")
    
    def process_card_payment(self, order_ref, card_details):
        """
        Process card payment for an order
        
        Args:
            order_ref: Order reference from create_recurring_payment_order
            card_details: Dict with card_number, expiry_month, expiry_year, cvv, cardholder_name
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments"
        headers = self._get_headers()
        
        # Extract expiry month and year
        expiry_month = str(card_details.get('expiry_month', '')).zfill(2)
        expiry_year = str(card_details.get('expiry_year', ''))[-2:]  # Last 2 digits
        
        payment_data = {
            "paymentMethod": {
                "type": "CARD",
                "card": {
                    "number": card_details.get('card_number', '').replace(' ', '').replace('-', ''),
                    "expiry": {
                        "month": expiry_month,
                        "year": expiry_year
                    },
                    "securityCode": str(card_details.get('cvv', ''))
                }
            }
        }
        
        try:
            response = requests.post(url, headers=headers, json=payment_data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to process card payment: {str(e)}")
    
    def get_order_status(self, order_ref):
        """Retrieve order status from N-Genius"""
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}"
        headers = self._get_headers()
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to get order status: {str(e)}")
    
    def cancel_recurring_payment(self, order_ref):
        """Cancel a recurring payment order"""
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}"
        headers = self._get_headers()
        
        try:
            response = requests.delete(url, headers=headers)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to cancel recurring payment: {str(e)}")

