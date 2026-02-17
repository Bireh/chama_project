from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Contribution(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contributions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)
    transaction_id = models.CharField(max_length=50, blank=True, null=True)
    payment_method = models.CharField(max_length=50, choices=[
        ('CASH', 'Cash'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('MPESA', 'M-Pesa'),
        ('CHEQUE', 'Cheque')
    ], default='CASH')
    notes = models.TextField(blank=True, null=True)
    
    # M-Pesa specific fields
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='COMPLETED')
    phone_number = models.CharField(max_length=15, blank=True, null=True, help_text='Phone number for M-Pesa payment')
    mpesa_receipt_number = models.CharField(max_length=50, blank=True, null=True, help_text='M-Pesa transaction receipt')
    merchant_request_id = models.CharField(max_length=100, blank=True, null=True)
    checkout_request_id = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username} - ${self.amount} on {self.date.strftime('%Y-%m-%d')}"

