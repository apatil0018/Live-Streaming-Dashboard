from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.core.urls')),
    path('streams/', include('apps.streams.urls')),
    path('chat/', include('apps.chat.urls')),
    path('analytics/', include('apps.analytics.urls')),
    path('support/', include('apps.support.urls')),
] 

# ✅ ADD THIS BLOCK
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
