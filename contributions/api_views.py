"""
API Views for contributions app
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum
from .models import Contribution
from .serializers import (
    ContributionSerializer, ContributionCreateSerializer,
    MpesaPaymentRequestSerializer
)
from .mpesa_service import MpesaService


class ContributionListCreateView(generics.ListCreateAPIView):
    """List all contributions for current user or create new contribution"""
    serializer_class = ContributionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Contribution.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ContributionCreateSerializer
        return ContributionSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user, payment_status='COMPLETED')


class ContributionDetailView(generics.RetrieveAPIView):
    """Retrieve a specific contribution"""
    serializer_class = ContributionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Contribution.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def contribution_stats_view(request):
    """Get contribution statistics for current user"""
    contributions = Contribution.objects.filter(user=request.user, payment_status='COMPLETED')
    total = contributions.aggregate(Sum('amount'))['amount__sum'] or 0
    count = contributions.count()
    
    return Response({
        'total_contributions': total,
        'contribution_count': count,
        'recent_contributions': ContributionSerializer(
            contributions.order_by('-date')[:5], many=True
        ).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def all_contributions_view(request):
    """Get all users' contributions summary (for members page)"""
    from django.contrib.auth.models import User
    
    users = User.objects.all()
    summary = []
    
    for user in users:
        user_contributions = Contribution.objects.filter(user=user, payment_status='COMPLETED')
        total = user_contributions.aggregate(Sum('amount'))['amount__sum'] or 0
        count = user_contributions.count()
        
        summary.append({
            'user_id': user.id,
            'username': user.username,
            'full_name': f"{user.first_name} {user.last_name}",
            'total_contributions': total,
            'contribution_count': count
        })
    
    return Response(summary)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_mpesa_payment_api(request):
    """Initiate M-Pesa payment via API"""
    serializer = MpesaPaymentRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    phone_number = serializer.validated_data['phone_number']
    amount = serializer.validated_data['amount']
    notes = serializer.validated_data.get('notes', '')
    
    # Create pending contribution
    contribution = Contribution.objects.create(
        user=request.user,
        amount=amount,
        payment_method='MPESA',
        payment_status='PENDING',
        phone_number=phone_number,
        notes=notes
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
        contribution.merchant_request_id = response.get('merchant_request_id')
        contribution.checkout_request_id = response.get('checkout_request_id')
        contribution.save()
        
        return Response({
            'success': True,
            'message': response.get('message'),
            'contribution_id': contribution.id,
            'checkout_request_id': response.get('checkout_request_id')
        })
    else:
        contribution.payment_status = 'FAILED'
        contribution.notes = f"{contribution.notes}\nError: {response.get('message')}"
        contribution.save()
        
        return Response({
            'success': False,
            'message': response.get('message')
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_mpesa_status_api(request, contribution_id):
    """Check M-Pesa payment status"""
    try:
        contribution = Contribution.objects.get(id=contribution_id, user=request.user)
    except Contribution.DoesNotExist:
        return Response({
            'error': 'Contribution not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if contribution.payment_status == 'PENDING' and contribution.checkout_request_id:
        mpesa_service = MpesaService()
        response = mpesa_service.query_transaction_status(contribution.checkout_request_id)
    
    return Response({
        'success': True,
        'payment_status': contribution.payment_status,
        'mpesa_receipt': contribution.mpesa_receipt_number,
        'amount': str(contribution.amount),
        'date': contribution.date.isoformat()
    })
