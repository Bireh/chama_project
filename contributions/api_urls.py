"""
API URLs for contributions app
"""
from django.urls import path
from . import api_views
from . import mpesa_views

app_name = 'contributions_api'

urlpatterns = [
    # Contributions
    path('', api_views.ContributionListCreateView.as_view(), name='list-create'),
    path('<int:pk>/', api_views.ContributionDetailView.as_view(), name='detail'),
    path('stats/', api_views.contribution_stats_view, name='stats'),
    path('all/', api_views.all_contributions_view, name='all'),
    
    # M-Pesa
    path('mpesa/initiate/', api_views.initiate_mpesa_payment_api, name='mpesa-initiate'),
    path('mpesa/callback/', mpesa_views.mpesa_callback, name='mpesa-callback'),
    path('mpesa/status/<int:contribution_id>/', api_views.check_mpesa_status_api, name='mpesa-status'),
]
