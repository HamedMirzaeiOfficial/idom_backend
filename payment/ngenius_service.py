"""
N-Genius Payment Gateway Service - Complete Implementation
Based on official N-Genius API documentation
https://docs.ngenius-payments.com/
"""
import requests
import os
from decimal import Decimal
from typing import Dict, Optional, Union
import json
from django.utils import timezone



class NGeniusService:
    """Complete N-Genius payment gateway integration service"""
    
    def __init__(self):
        self.api_key = os.environ.get('NGENIUS_API_KEY', 'ZjQ1ZTk3YTQtNDYxMi00YTE5LWFkMGQtNGI5NTJmZDBmNzAyOjU5YzMzNGZmLTFmMWQtNDdjZS05NTdkLTQxZmE4ZDYxMWRmZA==')
        self.outlet_id = os.environ.get('NGENIUS_OUTLET_ID', '0e47b9fc-f266-47ae-ae56-10395e72a680')
        self.base_url = os.environ.get('NGENIUS_BASE_URL', 'https://api-gateway.sandbox.ngenius-payments.com')
        self.auth_url = f"{self.base_url}/identity/auth/access-token"
        self._access_token = None
        
        if not self.api_key or not self.outlet_id:
            print("N-Genius API credentials not configured properly")
    
    def get_access_token(self, force_refresh: bool = False) -> str:
        """
        Get access token from N-Genius identity service
        Token expires after 5 minutes, so we cache it
        
        Args:
            force_refresh: Force getting a new token even if cached
            
        Returns:
            str: Access token
        """
        print("\n" + "="*80)
        print("[N-GENIUS AUTH] Getting Access Token")
        print("="*80)
        
        if self._access_token and not force_refresh:
            print("[OK] Using cached access token")
            return self._access_token
        
        headers = {
            'Authorization': f'Basic {self.api_key}',
            'Accept': 'application/vnd.ni-identity.v1+json',
            'Content-Type': 'application/vnd.ni-identity.v1+json'
        }
        
        print(f"[REQUEST] URL: {self.auth_url}")
        print(f"[HEADERS] {json.dumps({k: v[:20] + '...' if len(v) > 20 else v for k, v in headers.items()}, indent=2)}")
        
        try:
            print(f"Requesting access token from {self.auth_url}")
            print("[INFO] Sending request to N-Genius...")
            
            response = requests.post(self.auth_url, headers=headers, json={}, timeout=30)
            
            print(f"[RESPONSE] Status: {response.status_code}")
            print(f"[RESPONSE] Headers: {dict(response.headers)}")
            
            response.raise_for_status()
            
            token_data = response.json()
            print(f"[RESPONSE] Data: {json.dumps(token_data, indent=2)[:500]}...")
            
            self._access_token = token_data.get('access_token')
            
            if not self._access_token:
                print("[ERROR] No access token in response!")
                raise Exception("No access token in response")
            
            print(f"[OK] Successfully obtained access token: {self._access_token[:20]}...")
            print("Successfully obtained access token")
            print("="*80 + "\n")
            return self._access_token
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to get access token: {e}")
            print(f"Failed to get access token: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR] Response Status: {e.response.status_code}")
                print(f"[ERROR] Response Body: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            print("="*80 + "\n")
            raise Exception(f"Failed to authenticate with N-Genius: {str(e)}")
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with fresh access token for API calls"""
        token = self.get_access_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/vnd.ni-payment.v2+json',
            'Accept': 'application/vnd.ni-payment.v2+json'
        }
    
    def _amount_to_minor(self, amount: Union[Decimal, float], currency: str = 'AED') -> int:
        """
        Convert amount to minor units (e.g., fils for AED)
        
        Args:
            amount: Amount in major units
            currency: Currency code
            
        Returns:
            int: Amount in minor units
        """
        # For AED: 1 AED = 100 fils
        return int(float(amount) * 100)
    
    # ==================== ORDER OPERATIONS ====================
    
    def create_order(self, amount: Decimal, currency: str = 'AED', 
                    action: str = 'PURCHASE', reference: str = None, 
                    customer_email: str = None, **kwargs) -> Dict:
        """
        Create a payment order
        
        Args:
            amount: Amount in major currency units (e.g., 100.00 for AED 100)
            currency: Currency code (default: AED)
            action: Payment action - PURCHASE, AUTH, SALE, VERIFY
            reference: Merchant order reference
            customer_email: Customer email address
            **kwargs: Additional order parameters (can include recurring, billingAddress, etc.)
            
        Returns:
            dict: Order details including payment URL
        """
        print("\n" + "="*80)
        print("[N-GENIUS ORDER] Creating Payment Order")
        print("="*80)
        
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders"
        headers = self._get_headers()
        
        order_data = {
            "action": action,
            "amount": {
                "currencyCode": currency,
                "value": self._amount_to_minor(amount, currency)
            }
        }
        
        # Add optional fields BEFORE kwargs to allow overriding
        if reference:
            order_data["merchantOrderReference"] = reference
        else:
            # Generate a reference if not provided
            import time
            order_data["merchantOrderReference"] = f"ORDER-{int(time.time())}"
        
        if customer_email:
            order_data["emailAddress"] = customer_email
        
        # Add billing address if provided
        if 'billingAddress' not in kwargs:
            order_data["billingAddress"] = {
                "firstName": "Customer",
                "lastName": "Name"
            }
        
        # Add any additional parameters (this may include 'recurring', 'paymentToken', etc.)
        order_data.update(kwargs)
        
        print(f"[REQUEST] URL: {url}")
        print(f"[AMOUNT] {amount} {currency} ({self._amount_to_minor(amount, currency)} minor units)")
        print(f"[ORDER DATA] {json.dumps(order_data, indent=2)}")
        
        try:
            print(f"Creating order: {json.dumps(order_data, indent=2)}")
            print("[INFO] Sending request to N-Genius...")
            
            response = requests.post(url, headers=headers, json=order_data, timeout=30)
            
            print(f"[RESPONSE] Status: {response.status_code}")
            
            response.raise_for_status()
            
            order_response = response.json()
            print(f"[RESPONSE] Order Response: {json.dumps(order_response, indent=2)}")
            print(f"[OK] Order created successfully!")
            print(f"[ORDER] Reference: {order_response.get('reference', 'N/A')}")
            print(f"[ORDER] ID: {order_response.get('_id', 'N/A')}")
            
            # Extract payment link
            if '_links' in order_response and 'payment' in order_response['_links']:
                payment_link = order_response['_links']['payment']['href']
                print(f"[PAYMENT] Link: {self.base_url}{payment_link}")
            
            print(f"Order created successfully: {order_response.get('reference', 'N/A')}")
            print("="*80 + "\n")
            
            return order_response
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to create order: {e}")
            print(f"Failed to create order: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR] Response Status: {e.response.status_code}")
                print(f"[ERROR] Response Body: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            print("="*80 + "\n")
            raise Exception(f"Failed to create order: {str(e)}")
    
    def get_order(self, order_ref: str) -> Dict:
        """
        Retrieve order details
        
        Args:
            order_ref: Order reference
            
        Returns:
            dict: Order details
        """
        # Remove urn:order: prefix if present (N-Genius API expects only UUID)
        if order_ref.startswith('urn:order:'):
            order_ref = order_ref.replace('urn:order:', '')
            print(f"[INFO] Removed 'urn:order:' prefix, using UUID: {order_ref}")
        
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}"
        headers = self._get_headers()
        
        try:
            print(f"Retrieving order: {order_ref}")
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            order_data = response.json()
            print(f"[FULL ORDER RESPONSE]")
            print(f"  State: {order_data.get('state', 'UNKNOWN')}")
            print(f"  Action: {order_data.get('action', 'N/A')}")
            print(f"  Type: {order_data.get('type', 'N/A')}")
            
            # Check embedded payments
            embedded = order_data.get('_embedded', {})
            payments = embedded.get('payment', [])
            if payments:
                print(f"  Payments found: {len(payments)}")
                for idx, payment in enumerate(payments):
                    print(f"    Payment {idx+1} State: {payment.get('state', 'UNKNOWN')}")
            else:
                print(f"  No embedded payments found")
            
            return order_data
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to get order: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to get order: {str(e)}")
    
    # ==================== CARD OPERATIONS ====================
    
    def get_card_details(self, order_ref: str, payment_ref: str) -> Dict:
        """
        Retrieve saved card details and token for MIT payments
        GET /outlets/{outletId}/orders/{orderRef}/payments/{paymentRef}/card
        
        This endpoint returns savedCard with cardToken needed for MIT!
        """
        # Remove urn: prefixes
        if order_ref.startswith('urn:order:'):
            order_ref = order_ref.replace('urn:order:', '')
        if payment_ref.startswith('urn:payment:'):
            payment_ref = payment_ref.replace('urn:payment:', '')
        
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/card"
        headers = self._get_headers()
        
        try:
            print(f"[GET CARD] Retrieving card details for payment: {payment_ref}")
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            card_data = response.json()
            print(f"[GET CARD] Response keys: {list(card_data.keys())}")
            
            if 'savedCard' in card_data:
                saved_card = card_data['savedCard']
                card_token = saved_card.get('cardToken')
                print(f"[GET CARD SUCCESS] Card Token: {card_token}")
                return card_data
            else:
                print(f"[GET CARD WARNING] No savedCard in response!")
                return card_data
            
        except requests.exceptions.RequestException as e:
            print(f"[GET CARD ERROR] Failed to get card details: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            return {}
    
    def update_card_details(self, order_ref: str, payment_ref: str, 
                           card_data: Dict) -> Dict:
        """
        Update card details for an order
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            card_data: Card details
            
        Returns:
            dict: Updated payment details
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/card"
        headers = self._get_headers()
        
        try:
            print(f"Updating card details for order: {order_ref}")
            response = requests.put(url, headers=headers, json=card_data, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to update card details: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to update card details: {str(e)}")
    
    def verify_card(self, card_data: Dict) -> Dict:
        """
        Verify a card without charging
        
        Args:
            card_data: Card details for verification
            
        Returns:
            dict: Verification result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/card/verify"
        headers = self._get_headers()
        
        try:
            print("Verifying card")
            response = requests.post(url, headers=headers, json=card_data, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to verify card: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to verify card: {str(e)}")
    
    def direct_card_payment(self, order_data: Dict, card_data: Dict) -> Dict:
        """
        Make a direct card payment (requires PCI DSS compliance)
        
        Args:
            order_data: Order information
            card_data: Card details
            
        Returns:
            dict: Payment result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/payment/card"
        headers = self._get_headers()
        
        payload = {
            "order": order_data,
            "card": card_data
        }
        
        try:
            print("Using direct card payment - ensure PCI DSS compliance")
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to process direct card payment: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to process direct card payment: {str(e)}")
    
    # ==================== RECURRING PAYMENT OPERATIONS ====================
    
    def create_mit_payment(self, payment_token: str, amount: Decimal, 
                          currency: str = 'AED', reference: str = None,
                          customer_email: str = None) -> Dict:
        """
        Create a Merchant Initiated Transaction (MIT) using a saved payment token
        This is used for automatic recurring payments
        
        Args:
            payment_token: Previously saved payment token from CIT
            amount: Amount in major currency units
            currency: Currency code (default: AED)
            reference: Merchant order reference
            customer_email: Customer email address
            
        Returns:
            dict: Order details
        """
        print("\n" + "="*80)
        print("[N-GENIUS MIT] Creating Merchant Initiated Transaction")
        print("="*80)
        print(f"[TOKEN] Using payment token: {payment_token[:20]}...")
        
        # Create order with MIT recurring type and payment token
        order_data = {
            "action": "PURCHASE",
            "amount": {
                "currencyCode": currency,
                "value": self._amount_to_minor(amount, currency)
            },
            "merchantOrderReference": reference or f"MIT-{int(timezone.now().timestamp())}",
            "paymentToken": payment_token,
            "recurring": {
                "type": "MIT",
                "agreement": {
                    "type": "UNSCHEDULED"
                }
            }
        }
        
        if customer_email:
            order_data["emailAddress"] = customer_email
        
        # Add minimal billing address
        order_data["billingAddress"] = {
            "firstName": "Customer",
            "lastName": "Name"
        }
        
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders"
        headers = self._get_headers()
        
        print(f"[REQUEST] URL: {url}")
        print(f"[AMOUNT] {amount} {currency} ({self._amount_to_minor(amount, currency)} minor units)")
        print(f"[ORDER DATA] {json.dumps({**order_data, 'paymentToken': payment_token[:20]+'...'}, indent=2)}")
        
        try:
            print(f"Creating MIT payment with token: {payment_token[:20]}...")
            print("[INFO] Sending MIT request to N-Genius...")
            
            response = requests.post(url, headers=headers, json=order_data, timeout=30)
            
            print(f"[RESPONSE] Status: {response.status_code}")
            
            # Log response even if it fails
            try:
                response_json = response.json()
                print(f"[RESPONSE] Body: {json.dumps(response_json, indent=2)}")
            except:
                print(f"[RESPONSE] Body: {response.text}")
            
            response.raise_for_status()
            
            order_response = response.json()
            print(f"[OK] MIT payment order created successfully!")
            print(f"[ORDER] Reference: {order_response.get('reference', 'N/A')}")
            print(f"[ORDER] ID: {order_response.get('_id', 'N/A')}")
            print(f"[ORDER] State: {order_response.get('_embedded', {}).get('payment', [{}])[0].get('state', 'N/A')}")
            
            print(f"MIT payment created successfully: {order_response.get('reference', 'N/A')}")
            print("="*80 + "\n")
            
            return order_response
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Failed to create MIT payment: {e}")
            print(f"Failed to create MIT payment: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"[ERROR] Response Status: {e.response.status_code}")
                print(f"[ERROR] Response Body: {e.response.text}")
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            print("="*80 + "\n")
            raise Exception(f"Failed to create MIT payment: {str(e)}")
    
    # ==================== CAPTURE OPERATIONS ====================
    
    def capture_payment(self, order_ref: str, payment_ref: str, 
                       capture_data: Optional[Dict] = None) -> Dict:
        """
        Capture an authorized payment
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            capture_data: Optional capture details (amount, etc.)
            
        Returns:
            dict: Capture result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/captures"
        headers = self._get_headers()
        
        try:
            print(f"Capturing payment: {payment_ref}")
            response = requests.post(url, headers=headers, json=capture_data or {}, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to capture payment: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to capture payment: {str(e)}")
    
    def get_capture(self, order_ref: str, payment_ref: str, capture_id: str) -> Dict:
        """
        Get capture details
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            capture_id: Capture ID
            
        Returns:
            dict: Capture details
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/captures/{capture_id}"
        headers = self._get_headers()
        
        try:
            print(f"Retrieving capture: {capture_id}")
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to get capture: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to get capture: {str(e)}")
    
    def void_capture(self, order_ref: str, payment_ref: str, capture_id: str) -> Dict:
        """
        Void/cancel a capture
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            capture_id: Capture ID
            
        Returns:
            dict: Void result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/captures/{capture_id}"
        headers = self._get_headers()
        
        try:
            print(f"Voiding capture: {capture_id}")
            response = requests.delete(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to void capture: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to void capture: {str(e)}")
    
    # ==================== REFUND OPERATIONS ====================
    
    def refund_capture(self, order_ref: str, payment_ref: str, 
                      capture_id: str, refund_data: Optional[Dict] = None) -> Dict:
        """
        Refund a captured payment
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            capture_id: Capture ID
            refund_data: Optional refund details (amount, reason, etc.)
            
        Returns:
            dict: Refund result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/captures/{capture_id}/refund"
        headers = self._get_headers()
        
        try:
            print(f"Refunding capture: {capture_id}")
            response = requests.post(url, headers=headers, json=refund_data or {}, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to refund capture: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to refund capture: {str(e)}")
    
    def refund_purchase(self, order_id: str, payment_id: str, 
                       purchase_id: str, refund_data: Optional[Dict] = None) -> Dict:
        """
        Refund a purchase (SALE/PURCHASE action)
        
        Args:
            order_id: Order ID
            payment_id: Payment ID
            purchase_id: Purchase ID
            refund_data: Optional refund details
            
        Returns:
            dict: Refund result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_id}/payments/{payment_id}/purchases/{purchase_id}/refund"
        headers = self._get_headers()
        
        try:
            print(f"Refunding purchase: {purchase_id}")
            response = requests.post(url, headers=headers, json=refund_data or {}, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to refund purchase: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to refund purchase: {str(e)}")
    
    def get_refund(self, order_ref: str, payment_ref: str, refund_id: str) -> Dict:
        """
        Get refund details
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            refund_id: Refund ID
            
        Returns:
            dict: Refund details
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/refund/{refund_id}"
        headers = self._get_headers()
        
        try:
            print(f"Retrieving refund: {refund_id}")
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to get refund: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to get refund: {str(e)}")
    
    def void_refund(self, order_ref: str, payment_ref: str, refund_id: str) -> Dict:
        """
        Void/cancel a refund
        
        Args:
            order_ref: Order reference
            payment_ref: Payment reference
            refund_id: Refund ID
            
        Returns:
            dict: Void result
        """
        url = f"{self.base_url}/transactions/outlets/{self.outlet_id}/orders/{order_ref}/payments/{payment_ref}/refund/{refund_id}"
        headers = self._get_headers()
        
        try:
            print(f"Voiding refund: {refund_id}")
            response = requests.delete(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to void refund: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to void refund: {str(e)}")
    
    # ==================== RECURRING PAYMENTS ====================
    
    def create_recurring_payment_order(self, amount: Decimal, currency: str, 
                                      frequency: str, card_details: dict, 
                                      company_name: str, customer_email: str) -> Dict:
        """
        Create a recurring payment order
        Note: N-Genius uses Hosted Payment Page for recurring payments
        
        Args:
            amount: Payment amount
            currency: Currency code
            frequency: Billing frequency
            card_details: Card information (not used in hosted flow)
            company_name: Company name for reference
            customer_email: Customer email
            
        Returns:
            dict: Order details with payment link
        """
        import time
        reference = f"REC-{company_name.replace(' ', '-')[:20]}-{int(time.time())}"
        
        # Create order with hosted payment page
        order = self.create_order(
            amount=amount,
            currency=currency,
            action='PURCHASE',
            reference=reference,
            customer_email=customer_email
        )
        
        # Extract payment URL
        payment_link = None
        if '_links' in order and 'payment' in order['_links']:
            payment_link = order['_links']['payment']['href']
        
        return {
            'order': order,
            'payment': {
                '_id': order.get('_id', ''),
                'state': order.get('state', 'STARTED'),
                'reference': order.get('reference', ''),
                'payment_link': payment_link
            },
            'order_ref': order.get('reference', ''),
            'payment_url': f"{self.base_url}{payment_link}" if payment_link else None
        }
    
    def get_order_status(self, order_ref: str) -> Dict:
        """Alias for get_order for backward compatibility"""
        return self.get_order(order_ref)
    
    def cancel_recurring_payment(self, order_ref: str) -> bool:
        """
        Cancel a recurring payment
        Note: Actual implementation depends on N-Genius subscription features
        
        Args:
            order_ref: Order reference
            
        Returns:
            bool: Success status
        """
        print(f"Cancelling recurring payment: {order_ref}")
        # This is a placeholder - actual cancellation may require different endpoint
        return True
    
    def process_card_payment_direct(self, payment_link: str, card_details: dict) -> Dict:
        """
        Process card payment directly using payment link
        WARNING: Requires PCI DSS compliance
        
        Args:
            payment_link: Payment link from order (_links.payment.href)
            card_details: Dict with card_number, expiry_month, expiry_year, cvv
            
        Returns:
            dict: Payment result with state and paymentToken
        """
        # The link is already a full URL, don't prepend base_url
        url = payment_link if payment_link.startswith('http') else f"{self.base_url}{payment_link}"
        headers = self._get_headers()
        
        # Format card data
        expiry_month = str(card_details.get('expiry_month', '')).zfill(2)
        expiry_year = str(card_details.get('expiry_year', ''))
        if len(expiry_year) == 4:
            expiry_year = expiry_year[-2:]  # Get last 2 digits
        
        payload = {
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
            print(f"Processing direct card payment via {url}")
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            payment_result = response.json()
            print(f"Payment processed: {payment_result.get('state', 'UNKNOWN')}")
            
            return payment_result
            
        except requests.exceptions.RequestException as e:
            print(f"Failed to process card payment: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to process card payment: {str(e)}")


    def create_recurring_payment(
        self,
        amount: Union[Decimal, float, int],
        currency: str,
        email: str,
        card_number: str,
        expiry_month: int,
        expiry_year: int,
        cvv: str,
        cardholder_name: str,
        frequency: str = 'MONTHLY',
        merchant_order_ref: Optional[str] = None
    ) -> Dict:
        """
        Creates a recurring payment subscription with N-Genius.
        N-Genius will automatically charge the card at the specified frequency.
        
        API: POST /recurring-payment/outlets/{outletId}/orders
        Docs: https://docs.ngenius-payments.com/reference/recurring-payments-via-api
        
        Args:
            amount: Payment amount
            currency: Currency code (e.g., 'AED', 'USD')
            email: Customer email
            card_number: Full card number (e.g., '4012001037141112')
            expiry_month: Expiry month (1-12)
            expiry_year: Expiry year (4 digits, e.g., 2025)
            cvv: Card CVV
            cardholder_name: Cardholder name
            frequency: Payment frequency ('DAILY', 'WEEKLY', 'MONTHLY', 'ANNUALLY')
            merchant_order_ref: Optional merchant order reference
            
        Returns:
            Dict: N-Genius response containing recurring payment details
        """
        print("\n" + "="*80)
        print("[N-GENIUS RECURRING] Creating Recurring Payment Subscription")
        print("="*80)
        
        # Get access token
        access_token = self.get_access_token()
        
        # Construct URL
        url = f"{self.base_url}/recurring-payment/outlets/{self.outlet_id}/orders"
        
        # Convert amount to minor units
        amount_minor = int(Decimal(str(amount)) * 100)
        
        # Format expiry as YYYY-MM
        expiry_str = f"{expiry_year}-{expiry_month:02d}"
        
        # Generate merchant order reference if not provided
        if not merchant_order_ref:
            merchant_order_ref = f"REC-{timezone.now().strftime('%Y%m%d%H%M%S')}"
        
        # Construct payload
        payload = {
            "order": {
                "action": "PURCHASE",
                "channel": "MoTo",  # Mail Order/Telephone Order
                "type": "RECURRING",
                "frequency": frequency.upper(),
                "emailAddress": email,
                "amount": {
                    "currencyCode": currency,
                    "value": amount_minor
                },
                "merchantOrderReference": merchant_order_ref
            },
            "payment": {
                "pan": card_number,
                "expiry": expiry_str,
                "cvv": cvv,
                "cardholderName": cardholder_name
            }
        }
        
        # Headers
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/vnd.ni-recurring-payment.v1+json',
            'Accept': 'application/vnd.ni-recurring-payment.v1+json'
        }
        
        print(f"[REQUEST] URL: {url}")
        print(f"[AMOUNT] {amount} {currency} ({amount_minor} minor units)")
        print(f"[FREQUENCY] {frequency}")
        print(f"[ORDER DATA] {json.dumps(payload, indent=2)}")
        print(f"Creating recurring payment for {email}...")
        
        try:
            print("[INFO] Sending recurring payment request to N-Genius...")
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            print(f"[RESPONSE] Status: {response.status_code}")
            print(f"[RESPONSE] Body: {json.dumps(response.json(), indent=2)}")
            
            response.raise_for_status()
            
            result = response.json()
            state = result.get('state', 'UNKNOWN')
            recurring_ref = result.get('reference', 'N/A')
            recurring_id = result.get('_id', 'N/A')
            
            print(f"[OK] Recurring payment created successfully!")
            print(f"[RECURRING] Reference: {recurring_ref}")
            print(f"[RECURRING] ID: {recurring_id}")
            print(f"[RECURRING] State: {state}")
            print("="*80 + "\n")
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"[FAILED] Recurring payment creation failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response status: {e.response.status_code}")
                print(f"Response body: {e.response.text}")
            raise Exception(f"Failed to create recurring payment: {str(e)}")
