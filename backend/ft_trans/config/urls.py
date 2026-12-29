from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from apps.core.views import GlobalSearchView
from .health import health

urlpatterns = [
    path('api/health/', health),
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
    path('api/account/', include('apps.users.account_urls')),
    path('api/employees/', include('apps.users.employees_urls')),
    path('api/clients/', include('apps.clients.urls')),
    path('api/vehicles/', include('apps.vehicles.urls')),
    path('api/reservations/', include('apps.reservations.urls')),
    path('api/company/', include('apps.company.urls')),
    path('api/search', GlobalSearchView.as_view(), name='search'),
    path('api/schema', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs', SpectacularSwaggerView.as_view(url_name='schema'), name='docs'),
]

if settings.DEBUG:
    urlpatterns += static(
        prefix=settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )