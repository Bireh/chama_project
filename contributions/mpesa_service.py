"""
M-Pesa Daraja API Integration Service
Handles STK Push, authentication, and transaction queries
"""
import requests
import json
from datetime import datetime
from base64 import b64encode
from decouple import config
from django.conf import settings


class MpesaService:
    """Service class for M-Pesa Daraja API integration"""
    
    def __init__(self):
        self.environment = config('MPESA_ENVIRONMENT', default='sandbox')
        
        # Sandbox URLs
        if self.environment == 'sandbox':
            self.base_url = 'https://sandbox.safaricom.co.ke'
        else:
            self.base_url = 'https://api.safaricom.co.ke'
        
        self.consumer_key = config('MPESA_CONSUMER_KEY', default='')
        self.consumer_secret = config('MPESA_CONSUMER_SECRET', default='')
        self.shortcode = config('MPESA_SHORTCODE', default='174379')
        self.passkey = config('MPESA_PASSKEY', default='bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919')
        self.callback_url = config('MPESA_CALLBACK_URL', default='')
    
    def get_access_token(self):
        """
        Generate access token for M-Pesa API
        Returns: access token string or None
        """
        api_url = f'{self.base_url}/oauth/v1/generate?grant_type=client_credentials'
        
        try:
            response = requests.get(
                api_url,
                auth=(self.consumer_key, self.consumer_secret)
            )
            response.raise_for_status()
            json_response = response.json()
            return json_response.get('access_token')
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {e}")
            return None
    
    def generate_password(self):
        """
        Generate password for STK Push
        Format: base64(Shortcode + Passkey + Timestamp)
        """
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        data_to_encode = f"{self.shortcode}{self.passkey}{timestamp}"
        encoded = b64encode(data_to_encode.encode())
        return encoded.decode('utf-8'), timestamp
    
    def stk_push(self, phone_number, amount, account_reference, transaction_desc="Chama Contribution"):
        """
        Initiate STK Push (Lipa Na M-Pesa Online)
        
        Args:
            phone_number: Phone number in format 254XXXXXXXXX
            amount: Amount to be paid
            account_reference: Reference for the transaction
            transaction_desc: Description of the transaction
        
        Returns:
            dict: API response
        """
        access_token = self.get_access_token()
        if not access_token:
            return {
                'success': False,
                'message': 'Failed to get access token'
            }
        
        api_url = f'{self.base_url}/mpesa/stkpush/v1/processrequest'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        password, timestamp = self.generate_password()
        
        # Format phone number
        if phone_number.startswith('0'):
            phone_number = '254' + phone_number[1:]
        elif phone_number.startswith('+'):
            phone_number = phone_number[1:]
        
        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': int(amount),
            'PartyA': phone_number,
            'PartyB': self.shortcode,
            'PhoneNumber': phone_number,
            'CallBackURL': self.callback_url,
            'AccountReference': account_reference,
            'TransactionDesc': transaction_desc
        }
        
        try:
            response = requests.post(api_url, json=payload, headers=headers)
            response.raise_for_status()
            json_response = response.json()
            
            if json_response.get('ResponseCode') == '0':
                return {
                    'success': True,
                    'message': json_response.get('CustomerMessage'),
                    'merchant_request_id': json_response.get('MerchantRequestID'),
                    'checkout_request_id': json_response.get('CheckoutRequestID')
                }
            else:
                return {
                    'success': False,
                    'message': json_response.get('ResponseDescription', 'Transaction failed')
                }
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f'Request failed: {str(e)}'
            }
    
    def query_transaction_status(self, checkout_request_id):
        """
        Query the status of a transaction
        
        Args:
            checkout_request_id: CheckoutRequestID from STK Push response
        
        Returns:
            dict: Transaction status
        """
        access_token = self.get_access_token()
        if not access_token:
            return {
                'success': False,
                'message': 'Failed to get access token'
            }
        
        api_url = f'{self.base_url}/mpesa/stkpushquery/v1/query'
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        password, timestamp = self.generate_password()
        
        payload = {
            'BusinessShortCode': self.shortcode,
            'Password': password,
            'Timestamp': timestamp,
            'CheckoutRequestID': checkout_request_id
        }
        
        try:
            response = requests.post(api_url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'message': f'Query failed: {str(e)}'
            }
