"""
API URLs for loans app
"""
from django.urls import path
from . import api_views

app_name = 'loans_api'

urlpatterns = [
    # User loans
    path('', api_views.LoanListCreateView.as_view(), name='list-create'),
    path('<int:pk>/', api_views.LoanDetailView.as_view(), name='detail'),
    path('stats/', api_views.loan_stats_view, name='stats'),
    path('eligibility/', api_views.loan_eligibility_view, name='eligibility'),
    path('<int:loan_id>/repayments/', api_views.create_loan_repayment_view, name='create-repayment'),
    
    # Admin endpoints
    path('admin/all/', api_views.admin_all_loans_view, name='admin-all'),
    path('admin/<int:loan_id>/status/', api_views.admin_update_loan_status_view, name='admin-update-status'),
]
