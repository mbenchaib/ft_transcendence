from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from .health import health

urlpatterns = [
    path('api/health/', health),
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
    path('api/account/', include('apps.users.account_urls')),
    path('api/employees/', include('apps.users.employees_urls')),
    path('api/clients/', include('apps.clients.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        prefix=settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )