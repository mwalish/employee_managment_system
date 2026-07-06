from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import (
    User, Skill, UserSkill, Education, Experience, Certification, Job, Application
)


# ==============================================
# AUTHENTICATION & USER SERIALIZERS
# ==============================================

# Used when creating a new user / signing up
class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'full_name', 'password', 'role', 'phone']

    def create(self, validated_data):
        # Use Django's built-in method to safely hash the password
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            full_name=validated_data['full_name'],
            role=validated_data.get('role', 'job_seeker'),
            phone=validated_data.get('phone'),
            password=validated_data['password']
        )
        return user


# Used when logging in
class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        # Find user by email, then authenticate
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid email or password")

        user = authenticate(username=user.username, password=data['password'])
        if not user or not user.is_active:
            raise serializers.ValidationError("Invalid email or password")

        return {"user": user}


# Used when updating profile details
class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['full_name', 'phone', 'career_goal', 'target_salary', 'desired_location']


# ==============================================
# PROFILE DETAIL SERIALIZERS
# ==============================================

class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'description']


class UserSkillSerializer(serializers.ModelSerializer):
    # Show skill name directly instead of just ID
    skill_name = serializers.ReadOnlyField(source='skill.name')

    class Meta:
        model = UserSkill
        fields = ['id', 'skill', 'skill_name', 'proficiency']
        read_only_fields = ['user']


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = '__all__'
        read_only_fields = ['user']


class ExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experience
        fields = '__all__'
        read_only_fields = ['user']


class CertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certification
        fields = '__all__'
        read_only_fields = ['user']


# Full User serializer with all related profile data
class UserSerializer(serializers.ModelSerializer):
    user_skills = UserSkillSerializer(many=True, read_only=True)
    education = EducationSerializer(many=True, read_only=True)
    experience = ExperienceSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'role', 'phone',
            'career_goal', 'target_salary', 'desired_location', 'credits',
            'user_skills', 'education', 'experience', 'certifications'
        ]


# ==============================================
# JOBS & APPLICATIONS SERIALIZERS
# ==============================================

class JobSerializer(serializers.ModelSerializer):
    # Show employer's name instead of just ID
    employer_name = serializers.ReadOnlyField(source='employer.full_name')

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ['employer', 'created_at', 'updated_at']


class ApplicationSerializer(serializers.ModelSerializer):
    # Add extra readable fields for responses
    job_title = serializers.ReadOnlyField(source='job.title')
    company_name = serializers.ReadOnlyField(source='job.company_name')
    applicant_name = serializers.ReadOnlyField(source='job_seeker.full_name')

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ['job_seeker', 'status', 'applied_at', 'updated_at']