"""School content models: profile, settings, principal's message, mission &
vision, achievements, infrastructure, social links, contact information,
teachers and staff. Everything is editable from Django Admin so the school
can replace placeholder content without touching source code."""
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from apps.core.validators import validate_image_file


class TimeStampedModel(models.Model):
    """Abstract base adding creation/update timestamps."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# ----------------------------------------------------------------------
# Core identity
# ----------------------------------------------------------------------
class SchoolProfile(TimeStampedModel):
    """Single-row editable identity of the school (shown site-wide)."""

    name = models.CharField(max_length=200, default="DV Niketan School")
    tagline = models.CharField(max_length=250, blank=True, help_text="Short slogan shown under the logo.")
    logo = models.FileField(upload_to="school/", blank=True, validators=[validate_image_file])
    cover_image = models.FileField(upload_to="school/", blank=True, validators=[validate_image_file])
    description = models.TextField(
        blank=True,
        help_text="Placeholder text — replace with the official school description.",
    )
    about_summary = models.TextField(blank=True, help_text="Short paragraph used on the About page hero.")
    history = models.TextField(blank=True, help_text="Official school history (placeholder until approved).")
    address = models.CharField(max_length=255, blank=True, default="Birendranagar, Surkhet, Nepal")
    phone = models.CharField(max_length=32, blank=True, help_text="Official phone number (placeholder).")
    secondary_phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True, help_text="Official email address (placeholder).")
    established_year = models.PositiveIntegerField(null=True, blank=True)
    website = models.URLField(blank=True)
    map_embed_url = models.URLField(
        blank=True,
        help_text="Google Maps embed URL. Shown on the contact page and footer map section.",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "School Profile"
        verbose_name_plural = "School Profile"

    def __str__(self):
        return self.name

    @classmethod
    def get_active(cls):
        obj = cls.objects.filter(is_active=True).first()
        return obj if obj else cls.objects.none()


class SiteSettings(TimeStampedModel):
    """Global site behaviour/meta settings (single active row)."""

    meta_description = models.TextField(blank=True, help_text="Default meta description for search engines.")
    og_image = models.FileField(upload_to="school/", blank=True, validators=[validate_image_file])
    footer_about = models.TextField(blank=True, help_text="Short description shown in the footer.")
    footer_copyright = models.CharField(max_length=200, blank=True)
    admission_open = models.BooleanField(
        default=False, help_text="Show the 'Admission Open' badge in the header/hero."
    )
    admission_banner_text = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site settings"

    @classmethod
    def get_active(cls):
        return cls.objects.filter(is_active=True).first()


class PrincipalMessage(TimeStampedModel):
    """Editable message from the principal / head of school."""

    person_name = models.CharField(max_length=150, help_text="Placeholder — replace with the principal's name.")
    designation = models.CharField(max_length=150, default="Principal")
    photo = models.FileField(upload_to="school/principal/", blank=True, validators=[validate_image_file])
    message = models.TextField(help_text="Placeholder message until official text is provided.")
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Principal's Message"
        verbose_name_plural = "Principal's Message"

    def __str__(self):
        return f"{self.person_name} — {self.designation}"


class MissionVision(TimeStampedModel):
    """Mission / vision / core-values statements."""

    KIND_MISSION = "mission"
    KIND_VISION = "vision"
    KIND_VALUES = "values"
    KIND_CHOICES = [
        (KIND_MISSION, "Mission"),
        (KIND_VISION, "Vision"),
        (KIND_VALUES, "Core Value"),
    ]

    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    title = models.CharField(max_length=200)
    body = models.TextField()
    icon = models.CharField(max_length=60, blank=True, help_text="Bootstrap icon name, e.g. bi-bullseye.")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["kind", "order"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"


class Achievement(TimeStampedModel):
    """Awards, results and milestones (all placeholder until approved)."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    image = models.FileField(upload_to="school/achievements/", blank=True, validators=[validate_image_file])
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "-year"]

    def __str__(self):
        return self.title


class Infrastructure(TimeStampedModel):
    """Facilities / why-choose-us cards."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.FileField(upload_to="school/infrastructure/", blank=True, validators=[validate_image_file])
    icon = models.CharField(max_length=60, blank=True, help_text="Bootstrap icon name, e.g. bi-flask.")
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Infrastructure"
        ordering = ["order"]

    def __str__(self):
        return self.title


class SocialLink(TimeStampedModel):
    """Configurable social media links — never hard-coded in templates."""

    PLATFORMS = [
        ("facebook", "Facebook"),
        ("instagram", "Instagram"),
        ("youtube", "YouTube"),
        ("twitter", "X / Twitter"),
        ("tiktok", "TikTok"),
        ("linkedin", "LinkedIn"),
        ("other", "Other"),
    ]
    platform = models.CharField(max_length=30, choices=PLATFORMS)
    url = models.URLField()
    label = models.CharField(max_length=100, blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.label or self.get_platform_display()


class ContactInformation(TimeStampedModel):
    """Public contact block, fully editable from admin."""

    label = models.CharField(max_length=100, default="Main Office", help_text="e.g. Main Office, Reception.")
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=32, blank=True, help_text="Placeholder — replace with official number.")
    email = models.EmailField(blank=True, help_text="Placeholder — replace with official address.")
    office_hours = models.CharField(max_length=200, blank=True, help_text="e.g. Sun–Fri, 9:00 AM – 4:00 PM")
    map_embed_url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Contact Information"
        ordering = ["order"]

    def __str__(self):
        return self.label


# ----------------------------------------------------------------------
# People
# ----------------------------------------------------------------------
class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PersonQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class Teacher(TimeStampedModel):
    """Teaching staff member. Contact details are optional and only shown
    publicly when the school explicitly publishes them."""

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    photo = models.FileField(upload_to="teachers/", blank=True, validators=[validate_image_file])
    designation = models.CharField(max_length=150, blank=True)
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="teachers"
    )
    qualification = models.CharField(max_length=255, blank=True)
    experience = models.CharField(max_length=150, blank=True, help_text="e.g. 8 years")
    bio = models.TextField(blank=True)
    email = models.EmailField(blank=True, help_text="Leave blank to keep private.")
    phone = models.CharField(max_length=32, blank=True, help_text="Leave blank to keep private.")
    show_email_publicly = models.BooleanField(default=False)
    show_phone_publicly = models.BooleanField(default=False)
    subjects = models.ManyToManyField("academics.Subject", blank=True, related_name="teachers")
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    objects = PersonQuerySet.as_manager()

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug, i = base, 2
            while Teacher.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("school:teacher_detail", kwargs={"slug": self.slug})


class Staff(TimeStampedModel):
    """Non-teaching staff member."""

    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    photo = models.FileField(upload_to="staff/", blank=True, validators=[validate_image_file])
    position = models.CharField(max_length=150, blank=True)
    department = models.ForeignKey(
        Department, null=True, blank=True, on_delete=models.SET_NULL, related_name="staff_members"
    )
    qualification = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    objects = PersonQuerySet.as_manager()

    class Meta:
        verbose_name_plural = "Staff"
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            slug, i = base, 2
            while Staff.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{i}"
                i += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("school:staff_detail", kwargs={"slug": self.slug})
