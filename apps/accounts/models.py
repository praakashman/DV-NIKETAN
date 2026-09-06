"""UserProfile — maps an authenticated Clerk user to application data.
Authorization (roles) is managed here in Django; authentication is delegated
to Clerk. A nullable link to a local Django user exists purely so the site
can be exercised in local development without Clerk credentials."""
from django.conf import settings
from django.db import models

from apps.core.validators import validate_image_file


class UserProfile(models.Model):
    ROLE_PENDING = "pending"
    ROLE_STUDENT = "student"
    ROLE_TEACHER = "teacher"
    ROLE_STAFF = "staff"
    ROLE_PRINCIPAL = "principal"
    ROLE_ADMIN = "admin"
    ROLE_CHOICES = [
        (ROLE_PENDING, "Pending approval"),
        (ROLE_STUDENT, "Student"),
        (ROLE_TEACHER, "Teacher"),
        (ROLE_STAFF, "Staff"),
        (ROLE_PRINCIPAL, "Principal / Management"),
        (ROLE_ADMIN, "Admin"),
    ]
    DASHBOARD_ROLES = (ROLE_STUDENT, ROLE_TEACHER, ROLE_STAFF, ROLE_PRINCIPAL, ROLE_ADMIN)

    clerk_user_id = models.CharField(
        max_length=64, unique=True, blank=True, null=True, help_text="Clerk user id (user_xxx)."
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="profile",
        help_text="Optional local-development login link. Unused when Clerk is enabled.",
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=32, blank=True)
    photo = models.FileField(upload_to="profiles/", blank=True, validators=[validate_image_file])
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"

    @property
    def is_approved(self):
        """Approved roles may access their dashboard. 'pending' users cannot."""
        return self.role in self.DASHBOARD_ROLES

    @property
    def dashboard_url_name(self):
        return {
            self.ROLE_STUDENT: "accounts:dashboard_student",
            self.ROLE_TEACHER: "accounts:dashboard_teacher",
            self.ROLE_STAFF: "accounts:dashboard_staff",
            self.ROLE_PRINCIPAL: "accounts:dashboard_management",
            self.ROLE_ADMIN: "accounts:dashboard_management",
        }.get(self.role)
