"""
M-Pesa specific views for handling payments and callbacks
"""
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import Contribution
from .mpesa_service import MpesaService


@login_required
@require_http_methods(["POST"])
def initiate_mpesa_payment(request):
    """
    Initiate M-Pesa STK Push payment
    """
    try:
        data = json.loads(request.body)
        phone_number = data.get('phone_number')
        amount = data.get('amount')
        
        if not phone_number or not amount:
            return JsonResponse({
                'success': False,
                'message': 'Phone number and amount are required'
            }, status=400)
        
        # Validate amount
        try:
            amount = float(amount)
            if amount <= 0:
                return JsonResponse({
                    'success': False,
                    'message': 'Amount must be greater than zero'
                }, status=400)
        except ValueError:
            return JsonResponse({
                'success': False,
                'message': 'Invalid amount'
            }, status=400)
        
        # Create pending contribution record
        contribution = Contribution.objects.create(
            user=request.user,
            amount=amount,
            payment_method='MPESA',
            payment_status='PENDING',
            phone_number=phone_number,
            notes=data.get('notes', '')
        )
        
        # Initiate STK Push
        mpesa_service = MpesaService()
        account_reference = f"CONTRIB{contribution.id}"
        
        response = mpesa_service.stk_push(
            phone_number=phone_number,
            amount=amount,
            account_reference=account_reference,
            transaction_desc=f"Contribution by {request.user.username}"
        )
        
        if response.get('success'):
            # Update contribution with M-Pesa request IDs
            contribution.merchant_request_id = response.get('merchant_request_id')
            contribution.checkout_request_id = response.get('checkout_request_id')
            contribution.save()
            
            return JsonResponse({
                'success': True,
                'message': response.get('message'),
                'contribution_id': contribution.id,
                'checkout_request_id': response.get('checkout_request_id')
            })
        else:
            # Mark contribution as failed
            contribution.payment_status = 'FAILED'
            contribution.notes = f"{contribution.notes}\nError: {response.get('message')}"
            contribution.save()
            
            return JsonResponse({
                'success': False,
                'message': response.get('message')
            }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Server error: {str(e)}'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def mpesa_callback(request):
    """
    Handle M-Pesa payment callback
    This endpoint receives notifications from Safaricom when payment is processed
    """
    try:
        data = json.loads(request.body)
        
        # Extract callback data
        stk_callback = data.get('Body', {}).get('stkCallback', {})
        merchant_request_id = stk_callback.get('MerchantRequestID')
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode')
        result_desc = stk_callback.get('ResultDesc')
        
        # Find the contribution
        try:
            contribution = Contribution.objects.get(
                checkout_request_id=checkout_request_id
            )
        except Contribution.DoesNotExist:
            return JsonResponse({
                'ResultCode': 1,
                'ResultDesc': 'Contribution not found'
            })
        
        # Process result
        if result_code == 0:
            # Payment successful
            callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
            
            # Extract M-Pesa receipt number and phone number
            mpesa_receipt = None
            phone_number = None
            
            for item in callback_metadata:
                if item.get('Name') == 'MpesaReceiptNumber':
                    mpesa_receipt = item.get('Value')
                elif item.get('Name') == 'PhoneNumber':
                    phone_number = item.get('Value')
            
            contribution.payment_status = 'COMPLETED'
            contribution.mpesa_receipt_number = mpesa_receipt
            contribution.transaction_id = mpesa_receipt
            if phone_number:
                contribution.phone_number = phone_number
            contribution.notes = f"{contribution.notes}\nPayment completed: {result_desc}"
            contribution.save()
        else:
            # Payment failed
            contribution.payment_status = 'FAILED'
            contribution.notes = f"{contribution.notes}\nPayment failed: {result_desc}"
            contribution.save()
        
        # Acknowledge receipt of callback
        return JsonResponse({
            'ResultCode': 0,
            'ResultDesc': 'Callback processed successfully'
        })
    
    except Exception as e:
        print(f"Error processing M-Pesa callback: {e}")
        return JsonResponse({
            'ResultCode': 1,
            'ResultDesc': f'Error: {str(e)}'
        })


@login_required
@require_http_methods(["GET"])
def check_payment_status(request, contribution_id):
    """
    Check the status of a payment
    """
    contribution = get_object_or_404(Contribution, id=contribution_id, user=request.user)
    
    # If payment is still pending, query M-Pesa API
    if contribution.payment_status == 'PENDING' and contribution.checkout_request_id:
        mpesa_service = MpesaService()
        response = mpesa_service.query_transaction_status(contribution.checkout_request_id)
        
        # You can update the contribution based on the query response if needed
        # This is optional as the callback should handle status updates
    
    return JsonResponse({
        'success': True,
        'payment_status': contribution.payment_status,
        'mpesa_receipt': contribution.mpesa_receipt_number,
        'amount': str(contribution.amount),
        'date': contribution.date.isoformat()
    })
