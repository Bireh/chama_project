"""
API Views for dashboard app
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.db.models import Sum, Count
from django.contrib.auth.models import User
from contributions.models import Contribution
from contributions.serializers import ContributionSerializer
from loans.models import Loan
from loans.serializers import LoanSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats_view(request):
    """Get dashboard statistics for current user"""
    # User's contributions
    user_contributions = Contribution.objects.filter(user=request.user, payment_status='COMPLETED')
    total_contributions = user_contributions.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # User's loans
    user_loans = Loan.objects.filter(user=request.user)
    total_loans = user_loans.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Loan status counts
    loan_status = {
        'pending': user_loans.filter(status='PENDING').count(),
        'approved': user_loans.filter(status='APPROVED').count(),
        'rejected': user_loans.filter(status='REJECTED').count(),
        'paid': user_loans.filter(status='PAID').count(),
    }
    
    # Recent activity
    recent_contributions = ContributionSerializer(
        user_contributions.order_by('-date')[:5], many=True
    ).data
    recent_loans = LoanSerializer(
        user_loans.order_by('-application_date')[:5], many=True
    ).data
    
    return Response({
        'total_contributions': total_contributions,
        'contribution_count': user_contributions.count(),
        'total_loans': total_loans,
        'loan_count': user_loans.count(),
        'loan_status': loan_status,
        'recent_contributions': recent_contributions,
        'recent_loans': recent_loans
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_dashboard_stats_view(request):
    """Get admin dashboard statistics"""
    # Total users
    total_users = User.objects.count()
    
    # Total contributions
    all_contributions = Contribution.objects.filter(payment_status='COMPLETED')
    total_contributions = all_contributions.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Total loans
    all_loans = Loan.objects.all()
    total_loans = all_loans.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Loan status counts
    loan_status = {
        'pending': all_loans.filter(status='PENDING').count(),
        'approved': all_loans.filter(status='APPROVED').count(),
        'rejected': all_loans.filter(status='REJECTED').count(),
        'paid': all_loans.filter(status='PAID').count(),
    }
    
    # Recent activity
    recent_contributions = ContributionSerializer(
        all_contributions.order_by('-date')[:10], many=True
    ).data
    recent_loans = LoanSerializer(
        all_loans.order_by('-application_date')[:10], many=True
    ).data
    
    # Total pending loans amount
    pending_loans_amount = all_loans.filter(status='PENDING').aggregate(Sum('amount'))['amount__sum'] or 0
    
    return Response({
        'total_users': total_users,
        'total_contributions': total_contributions,
        'contribution_count': all_contributions.count(),
        'total_loans': total_loans,
        'loan_count': all_loans.count(),
        'loan_status': loan_status,
        'pending_loans_amount': pending_loans_amount,
        'recent_contributions': recent_contributions,
        'recent_loans': recent_loans
    })


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_users_list_view(request):
    """Get list of all users with their stats"""
    users = User.objects.all()
    user_list = []
    
    for user in users:
        user_contributions = Contribution.objects.filter(user=user, payment_status='COMPLETED')
        total_contributions = user_contributions.aggregate(Sum('amount'))['amount__sum'] or 0
        
        user_loans = Loan.objects.filter(user=user)
        total_loans = user_loans.aggregate(Sum('amount'))['amount__sum'] or 0
        active_loans = user_loans.filter(status__in=['PENDING', 'APPROVED']).count()
        
        user_list.append({
            'id': user.id,
            'username': user.username,
            'full_name': f"{user.first_name} {user.last_name}",
            'email': user.email,
            'date_joined': user.date_joined.isoformat(),
            'total_contributions': total_contributions,
            'total_loans': total_loans,
            'active_loans': active_loans
        })
    
    return Response(user_list)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_user_detail_view(request, user_id):
    """Get detailed information about a specific user"""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({
            'error': 'User not found'
        }, status=404)
    
    # User's contributions
    user_contributions = Contribution.objects.filter(user=user, payment_status='COMPLETED')
    total_contributions = user_contributions.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # User's loans
    user_loans = Loan.objects.filter(user=user)
    total_loans = user_loans.aggregate(Sum('amount'))['amount__sum'] or 0
    
    return Response({
        'user': {
            'id': user.id,
            'username': user.username,
            'full_name': f"{user.first_name} {user.last_name}",
            'email': user.email,
            'date_joined': user.date_joined.isoformat(),
        },
        'total_contributions': total_contributions,
        'contribution_count': user_contributions.count(),
        'total_loans': total_loans,
        'loan_count': user_loans.count(),
        'contributions': ContributionSerializer(user_contributions.order_by('-date'), many=True).data,
        'loans': LoanSerializer(user_loans.order_by('-application_date'), many=True).data
    })
