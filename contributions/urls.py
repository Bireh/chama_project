from django.urls import path
from . import views, mpesa_views

app_name = 'contributions'

urlpatterns = [
    path('', views.contribution_list, name='list'),
    path('make/', views.make_contribution, name='make'),
    path('<int:pk>/', views.contribution_detail, name='detail'),
    
    # M-Pesa endpoints
    path('mpesa/initiate/', mpesa_views.initiate_mpesa_payment, name='mpesa_initiate'),
    path('mpesa/callback/', mpesa_views.mpesa_callback, name='mpesa_callback'),
    path('mpesa/status/<int:contribution_id>/', mpesa_views.check_payment_status, name='mpesa_status'),
]

