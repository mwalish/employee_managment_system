"""
URL configuration for career_os project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Django Admin Panel URL
    path('admin/', admin.site.urls),

    # Include all API routes from the 'core' app
    # This means all core URLs will be available at the root (e.g. /auth/login/, /jobs/, etc.)
    # If you prefer /api/ prefix, change this to: path('api/', include('core.urls'))
    path('', include('core.urls')),
]

# Serve uploaded files (resumes, profile images) only in development mode
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)