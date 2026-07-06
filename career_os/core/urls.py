"""
URLs for the Core Application
Maps all API features to accessible endpoints
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    # Authentication
    signup,
    login,
    my_profile,

    # Profile & Personal Details
    SkillViewSet,
    UserSkillViewSet,
    EducationViewSet,
    ExperienceViewSet,
    CertificationViewSet,

    # Jobs & Applications
    JobViewSet,
    ApplicationViewSet
)

# ------------------------------
# Router: Automatically creates standard REST routes
# Supports GET, POST, PUT, PATCH, DELETE operations
# ------------------------------
router = DefaultRouter()

# Register all viewsets
router.register(r'skills', SkillViewSet, basename='skill')
router.register(r'my-skills', UserSkillViewSet, basename='my-skill')
router.register(r'education', EducationViewSet, basename='education')
router.register(r'experience', ExperienceViewSet, basename='experience')
router.register(r'certifications', CertificationViewSet, basename='certification')
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'applications', ApplicationViewSet, basename='application')


urlpatterns = [
    # ------------------------------
    # Auth Endpoints
    # ------------------------------
    path('auth/signup/', signup, name='signup'),          # Register new user
    path('auth/login/', login, name='login'),              # Login & get JWT tokens
    path('my-profile/', my_profile, name='my-profile'),   # View/update own profile

    # ------------------------------
    # All other routes from the router
    # ------------------------------
    path('', include(router.urls)),
]