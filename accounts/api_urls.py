"""
API URLs for accounts app
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import api_views

app_name = 'accounts_api'

urlpatterns = [
    # Authentication
    path('register/', api_views.RegisterView.as_view(), name='register'),
    path('login/', api_views.login_view, name='login'),
    path('logout/', api_views.logout_view, name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('me/', api_views.current_user_view, name='current_user'),
    
    # Profile
    path('profile/', api_views.ProfileDetailView.as_view(), name='profile'),
]
