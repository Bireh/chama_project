"""
Serializers for loans app
"""
from rest_framework import serializers
from .models import Loan, LoanRepayment


class LoanRepaymentSerializer(serializers.ModelSerializer):
    """Serializer for loan repayments"""
    class Meta:
        model = LoanRepayment
        fields = ['id', 'loan', 'amount', 'payment_date', 'transaction_id', 'payment_method', 'notes']
        read_only_fields = ['loan', 'payment_date']


class LoanSerializer(serializers.ModelSerializer):
    """Serializer for Loan model"""
    user = serializers.StringRelatedField(read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    total_repayment_amount = serializers.ReadOnlyField()
    monthly_payment = serializers.ReadOnlyField()
    repayments = LoanRepaymentSerializer(many=True, read_only=True)
    total_repaid = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()
    
    class Meta:
        model = Loan
        fields = [
            'id', 'user', 'username', 'amount', 'purpose', 'application_date', 
            'status', 'status_display', 'approved_date', 'repayment_period', 
            'interest_rate', 'notes', 'total_repayment_amount', 'monthly_payment',
            'repayments', 'total_repaid', 'remaining_balance'
        ]
        read_only_fields = ['user', 'application_date', 'status', 'approved_date']
    
    def get_total_repaid(self, obj):
        """Calculate total amount repaid"""
        return sum(repayment.amount for repayment in obj.repayments.all())
    
    def get_remaining_balance(self, obj):
        """Calculate remaining balance"""
        total_repaid = self.get_total_repaid(obj)
        return obj.total_repayment_amount() - total_repaid


class LoanApplicationSerializer(serializers.ModelSerializer):
    """Serializer for creating loan applications"""
    class Meta:
        model = Loan
        fields = ['amount', 'purpose', 'repayment_period', 'notes']
    
    def validate_amount(self, value):
        """Validate loan amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Loan amount must be greater than zero")
        return value
    
    def validate_repayment_period(self, value):
        """Validate repayment period is within acceptable range"""
        if value < 1 or value > 36:
            raise serializers.ValidationError("Repayment period must be between 1 and 36 months")
        return value


class LoanStatusUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating loan status (admin only)"""
    class Meta:
        model = Loan
        fields = ['status', 'notes']


class LoanRepaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating loan repayments"""
    class Meta:
        model = LoanRepayment
        fields = ['amount', 'payment_method', 'transaction_id', 'notes']
    
    def validate_amount(self, value):
        """Validate repayment amount is positive"""
        if value <= 0:
            raise serializers.ValidationError("Repayment amount must be greater than zero")
        return value
