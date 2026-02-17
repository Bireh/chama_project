from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    
    # Original template-based URLs
    path('accounts/', include('accounts.urls')),
    path('contributions/', include('contributions.urls')),
    path('loans/', include('loans.urls')),
    path('dashboard/', include('dashboard.urls')),
    
    # API URLs
    path('api/auth/', include('accounts.api_urls')),
    path('api/contributions/', include('contributions.api_urls')),
    path('api/loans/', include('loans.api_urls')),
    path('api/dashboard/', include('dashboard.api_urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

