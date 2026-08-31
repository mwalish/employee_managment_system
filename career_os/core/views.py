from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db import IntegrityError
from .models import (
    User, Skill, UserSkill, Education, Experience, Certification, Job, Application
)
from .serializers import (
    SignupSerializer, LoginSerializer, ProfileUpdateSerializer,
    UserSerializer, SkillSerializer, UserSkillSerializer,
    EducationSerializer, ExperienceSerializer, CertificationSerializer,
    JobSerializer, ApplicationSerializer
)


# ======================================================
# 🚀 AUTHENTICATION VIEWS
# Handles user registration, login, and profile access
# ====================================================

@api_view(['POST'])                # Only allow POST requests
@permission_classes([permissions.AllowAny])  # Anyone can access this (no login needed)
def signup(request):
    """
    Register a new user account
    - Accepts username, email, full name, password, role, phone
    - Saves user securely with hashed password
    - Returns JWT access/refresh tokens for immediate login
    """
    serializer = SignupSerializer(data=request.data)
    if serializer.is_valid():      # Check if input data is correct
        user = serializer.save()   # Save new user to database
        # Generate JWT tokens for this user
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Registration successful",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    # Return error if data is invalid
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """
    Authenticate existing user
    - Accepts email and password
    - Verifies credentials
    - Returns JWT tokens if login is successful
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Login successful",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserSerializer(user).data
        })
    # Return error if login fails
    return Response({"error": "Invalid email or password"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])  # Only logged-in users can access
def my_profile(request):
    """
    View or update the currently logged-in user's own profile
    - GET: Show full profile details
    - PATCH: Update only allowed fields (partial update)
    """
    user = request.user
    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)
    elif request.method == 'PATCH':
        serializer = ProfileUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==============================================
# 📋 PROFILE MANAGEMENT VIEWS
# Let users manage their own skills, education, experience, etc.
# ==============================================

class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    """
    View-only list of all available skills in the system
    - Any logged-in user can view and search skills
    - No one can add/delete skills here (admin only via Django panel)
    """
    queryset = Skill.objects.all().order_by('name')
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']  # Allow searching by skill name


class UserSkillViewSet(viewsets.ModelViewSet):
    """
    Manage skills added to YOUR OWN profile
    - List, add, update, or delete only your own skills
    - Prevents adding the same skill twice
    """
    serializer_class = UserSkillSerializer
    permission_classes = [permissions.IsAuthenticated]

    # Only return skills belonging to the current user
    def get_queryset(self):
        return UserSkill.objects.filter(user=self.request.user)

    # When saving, automatically link to the current user
    def perform_create(self, serializer):
        try:
            serializer.save(user=self.request.user)
        except IntegrityError:
            return Response(
                {"error": "This skill is already added to your profile"},
                status=status.HTTP_409_CONFLICT
            )


class EducationViewSet(viewsets.ModelViewSet):
    """
    Manage your own academic background
    - View, add, edit, or delete only your education records
    """
    serializer_class = EducationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Education.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExperienceViewSet(viewsets.ModelViewSet):
    """
    Manage your own work history
    - View, add, edit, or delete only your work experience entries
    """
    serializer_class = ExperienceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Experience.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CertificationViewSet(viewsets.ModelViewSet):
    """
    Manage your own professional certificates/licenses
    - View, add, edit, or delete only your certifications
    """
    serializer_class = CertificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Certification.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ==============================================
# 💼 JOBS MANAGEMENT VIEWS
# Control job postings and visibility based on user role
# ==============================================

class JobViewSet(viewsets.ModelViewSet):
    """
    Job management system:
    - Employers: Can create, view, update, delete their own jobs
    - Job Seekers: Can only view jobs that are published
    - Includes search and sorting options
    """
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'company_name', 'location', 'requirements']
    ordering_fields = ['created_at', 'salary_min', 'salary_max']

    # Show different jobs depending on user role
    def get_queryset(self):
        user = self.request.user
        if user.role == 'employer':
            # Employers see only their own jobs
            return Job.objects.filter(employer=user).order_by('-created_at')
        # Job seekers and admins see only published jobs
        return Job.objects.filter(status='published').order_by('-created_at')

    # Only allow employers to post new jobs
    def perform_create(self, serializer):
        if self.request.user.role != 'employer':
            return Response(
                {"error": "Only employers can post jobs"},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer.save(employer=self.request.user)


# ==============================================
# 📩 APPLICATIONS MANAGEMENT VIEWS
# Handle job applications and their status
# ==============================================

class ApplicationViewSet(viewsets.ModelViewSet):
    """
    Application system rules:
    - Job Seekers: View their own applications and apply for jobs
    - Employers: View applications received for their jobs
    - No duplicate applications allowed
    """
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['applied_at', 'status']

    # Show different applications based on user role
    def get_queryset(self):
        user = self.request.user
        if user.role == 'job_seeker':
            # Job seekers see only their own applications
            return Application.objects.filter(job_seeker=user).order_by('-applied_at')
        elif user.role == 'employer':
            # Employers see applications for their own jobs
            return Application.objects.filter(job__employer=user).order_by('-applied_at')
        return Application.objects.none()

    # Only job seekers can apply, and only once per job
    def perform_create(self, serializer):
        if self.request.user.role != 'job_seeker':
            return Response(
                {"error": "Only job seekers can apply for jobs"},
                status=status.HTTP_403_FORBIDDEN
            )
        try:
            serializer.save(job_seeker=self.request.user)
        except IntegrityError:
            return Response(
                {"error": "You have already applied for this job"},
                status=status.HTTP_409_CONFLICT
            )