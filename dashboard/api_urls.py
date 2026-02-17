"""
API URLs for dashboard app
"""
from django.urls import path
from . import api_views

app_name = 'dashboard_api'

urlpatterns = [
    # User dashboard
    path('stats/', api_views.dashboard_stats_view, name='stats'),
    
    # Admin dashboard
    path('admin/stats/', api_views.admin_dashboard_stats_view, name='admin-stats'),
    path('admin/users/', api_views.admin_users_list_view, name='admin-users'),
    path('admin/users/<int:user_id>/', api_views.admin_user_detail_view, name='admin-user-detail'),
]
