"""
API Views for loans app
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Sum
from django.utils import timezone
from .models import Loan, LoanRepayment
from .serializers import (
    LoanSerializer, LoanApplicationSerializer, 
    LoanRepaymentSerializer, LoanRepaymentCreateSerializer,
    LoanStatusUpdateSerializer
)
from contributions.models import Contribution


class LoanListCreateView(generics.ListCreateAPIView):
    """List all loans for current user or create new loan application"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Loan.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return LoanApplicationSerializer
        return LoanSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Calculate user's contribution total
        total_contributions = Contribution.objects.filter(
            user=request.user, payment_status='COMPLETED'
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        # Maximum loan amount (3x contributions)
        max_loan_amount = total_contributions * 3
        
        loan_amount = serializer.validated_data['amount']
        if loan_amount > max_loan_amount:
            return Response({
                'error': f'Loan amount exceeds your eligible amount of {max_loan_amount}',
                'max_loan_amount': max_loan_amount,
                'total_contributions': total_contributions
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create loan
        loan = serializer.save(user=request.user)
        
        return Response(
            LoanSerializer(loan).data,
            status=status.HTTP_201_CREATED
        )


class LoanDetailView(generics.RetrieveAPIView):
    """Retrieve a specific loan"""
    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Loan.objects.filter(user=self.request.user)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_stats_view(request):
    """Get loan statistics for current user"""
    loans = Loan.objects.filter(user=request.user)
    total_loans = loans.aggregate(Sum('amount'))['amount__sum'] or 0
    
    status_counts = {
        'pending': loans.filter(status='PENDING').count(),
        'approved': loans.filter(status='APPROVED').count(),
        'rejected': loans.filter(status='REJECTED').count(),
        'paid': loans.filter(status='PAID').count(),
    }
    
    return Response({
        'total_loans': total_loans,
        'loan_count': loans.count(),
        'status_counts': status_counts,
        'recent_loans': LoanSerializer(
            loans.order_by('-application_date')[:5], many=True
        ).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def loan_eligibility_view(request):
    """Check loan eligibility for current user"""
    total_contributions = Contribution.objects.filter(
        user=request.user, payment_status='COMPLETED'
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    max_loan_amount = total_contributions * 3
    
    return Response({
        'total_contributions': total_contributions,
        'max_loan_amount': max_loan_amount,
        'is_eligible': total_contributions > 0
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_loan_repayment_view(request, loan_id):
    """Create a repayment for a specific loan"""
    try:
        loan = Loan.objects.get(id=loan_id, user=request.user)
    except Loan.DoesNotExist:
        return Response({
            'error': 'Loan not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    if loan.status != 'APPROVED':
        return Response({
            'error': 'Can only make repayments on approved loans'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    serializer = LoanRepaymentCreateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # Create repayment
    repayment = serializer.save(loan=loan)
    
    # Check if loan is fully repaid
    total_repaid = loan.repayments.aggregate(Sum('amount'))['amount__sum'] or 0
    if total_repaid >= loan.total_repayment_amount():
        loan.status = 'PAID'
        loan.save()
    
    return Response(
        LoanRepaymentSerializer(repayment).data,
        status=status.HTTP_201_CREATED
    )


# Admin views
@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_all_loans_view(request):
    """Get all loans (admin only)"""
    status_filter = request.query_params.get('status', None)
    
    loans = Loan.objects.all().select_related('user')
    
    if status_filter and status_filter != 'ALL':
        loans = loans.filter(status=status_filter)
    
    return Response(LoanSerializer(loans, many=True).data)


@api_view(['PATCH'])
@permission_classes([IsAdminUser])
def admin_update_loan_status_view(request, loan_id):
    """Update loan status (admin only)"""
    try:
        loan = Loan.objects.get(id=loan_id)
    except Loan.DoesNotExist:
        return Response({
            'error': 'Loan not found'
        }, status=status.HTTP_404_NOT_FOUND)
    
    serializer = LoanStatusUpdateSerializer(loan, data=request.data, partial=True)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    loan = serializer.save()
    
    # Set approved date if status changed to APPROVED
    if loan.status == 'APPROVED' and not loan.approved_date:
        loan.approved_date = timezone.now()
        loan.save()
    
    return Response(LoanSerializer(loan).data)
