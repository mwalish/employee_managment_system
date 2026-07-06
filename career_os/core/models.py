from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


# ==============================================
# USER MODEL
# Purpose: Stores all user accounts, their roles, and personal details.
# Distinguishes between Job Seekers, Employers, and Admins.
# ==============================================
class User(AbstractUser):
    ROLE_CHOICES = (
        ('job_seeker', 'Job Seeker'),
        ('employer', 'Employer'),
        ('admin', 'Admin'),
    )
    
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='job_seeker')
    phone = models.CharField(max_length=20, blank=True, null=True)
    career_goal = models.TextField(blank=True, null=True)
    target_salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    desired_location = models.CharField(max_length=200, blank=True, null=True)
    credits = models.IntegerField(default=0)

    # Fixes conflict with Django's default permission system
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_user_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_user_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )

    def __str__(self):
        return f"{self.full_name} ({self.role})"


# ==============================================
# SKILL MODEL
# Purpose: A master list of all possible skills (e.g. Python, Accounting, Marketing).
# Used to standardize skills across all users and jobs.
# ==============================================
class Skill(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


# ==============================================
# USER SKILL MODEL
# Purpose: Links a specific user to a skill, and records their proficiency level.
# Ensures a user can’t add the same skill more than once.
# ==============================================
class UserSkill(models.Model):
    PROFICIENCY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    proficiency = models.CharField(max_length=20, choices=PROFICIENCY_CHOICES, default='beginner')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'skill'], name='unique_user_skill')
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.skill.name}"


# ==============================================
# EDUCATION MODEL
# Purpose: Stores a user’s academic background — schools, degrees, and study periods.
# ==============================================
class Education(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='education')
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=150)
    field_of_study = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.degree} at {self.institution}"


# ==============================================
# EXPERIENCE MODEL
# Purpose: Records a user’s work history — companies, positions, and dates of employment.
# ==============================================
class Experience(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='experience')
    company = models.CharField(max_length=200)
    position = models.CharField(max_length=150)
    location = models.CharField(max_length=100, blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.position} at {self.company}"


# ==============================================
# CERTIFICATION MODEL
# Purpose: Stores professional courses, licenses, or certificates earned by the user.
# ==============================================
class Certification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certifications')
    name = models.CharField(max_length=200)
    issuing_organization = models.CharField(max_length=200)
    issue_date = models.DateField()
    expiration_date = models.DateField(blank=True, null=True)
    credential_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name


# ==============================================
# JOB MODEL
# Purpose: Represents a job opening posted by an employer.
# Includes details like title, salary, location, and status.
# ==============================================
class Job(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
    ]
    EMPLOYMENT_TYPE = [
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('freelance', 'Freelance'),
    ]
    employer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='posted_jobs')
    title = models.CharField(max_length=255)
    company_name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    description = models.TextField()
    requirements = models.TextField(blank=True, null=True)
    salary_min = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    employment_type = models.CharField(max_length=30, choices=EMPLOYMENT_TYPE, default='full_time')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='published')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.company_name}"


# ==============================================
# APPLICATION MODEL
# Purpose: Tracks when a job seeker applies for a job.
# Stores cover letter, resume, and current status of the application.
# Ensures a user can only apply once to the same job.
# ==============================================
class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('hired', 'Hired'),
    ]
    job_seeker = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='my_applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True, default=None)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['job_seeker', 'job'], name='unique_application')
        ]

    def __str__(self):
        return f"{self.job_seeker.full_name} → {self.job.title}"