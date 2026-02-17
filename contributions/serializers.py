"""
Serializers for contributions app
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Contribution


class ContributionSerializer(serializers.ModelSerializer):
    """Serializer for Contribution model"""
    user = serializers.StringRelatedField(read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = Contribution
        fields = [
            'id', 'user', 'username', 'amount', 'date', 'transaction_id', 
            'payment_method', 'notes', 'payment_status', 'phone_number',
            'mpesa_receipt_number', 'merchant_request_id', 'checkout_request_id'
        ]
        read_only_fields = [
            'user', 'date', 'payment_status', 'mpesa_receipt_number',
            'merchant_request_id', 'checkout_request_id'
        ]


class MpesaPaymentRequestSerializer(serializers.Serializer):
    """Serializer for M-Pesa payment requests"""
    phone_number = serializers.CharField(max_length=15, required=True)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=1, required=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        # Remove spaces and special characters
        cleaned = value.replace(' ', '').replace('-', '').replace('+', '')
        
        # Check if starts with 254 or 0
        if not (cleaned.startswith('254') or cleaned.startswith('0')):
            raise serializers.ValidationError("Phone number must start with 254 or 0")
        
        # Check length
        if cleaned.startswith('254') and len(cleaned) != 12:
            raise serializers.ValidationError("Phone number with 254 must be 12 digits")
        elif cleaned.startswith('0') and len(cleaned) != 10:
            raise serializers.ValidationError("Phone number with 0 must be 10 digits")
        
        return cleaned


class ContributionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating manual contributions (non-M-Pesa)"""
    class Meta:
        model = Contribution
        fields = ['amount', 'payment_method', 'transaction_id', 'notes']
    
    def validate_payment_method(self, value):
        """Ensure M-Pesa method uses the M-Pesa endpoint"""
        if value == 'MPESA':
            raise serializers.ValidationError("Use the M-Pesa payment endpoint for M-Pesa payments")
        return value
