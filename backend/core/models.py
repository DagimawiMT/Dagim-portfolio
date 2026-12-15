"""Database models for the portfolio content.

Content is created and edited in the Django Admin, never in code, so every
model has ordering rules and a short, readable ``__str__``.
"""

import re

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class Skill(models.Model):
    """A technology or tool the owner can use."""

    class Category(models.TextChoices):
        FRONTEND = "frontend", "Frontend"
        BACKEND = "backend", "Backend"
        DATABASE = "database", "Database"
        MOBILE = "mobile", "Mobile"
        TOOLS = "tools", "Tools"
        OTHER = "other", "Other"

    class Proficiency(models.IntegerChoices):
        BEGINNER = 1, "Beginner"
        INTERMEDIATE = 2, "Intermediate"
        ADVANCED = 3, "Advanced"
        EXPERT = 4, "Expert"

    name = models.CharField(max_length=100)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
    )
    proficiency = models.PositiveSmallIntegerField(
        choices=Proficiency.choices,
        null=True,
        blank=True,
        help_text="Optional. Leave empty if the level does not matter.",
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers come first.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive skills are hidden from the site.",
    )

    class Meta:
        ordering = ("display_order", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("name", "category"),
                name="unique_skill_name_per_category",
            )
        ]

    def __str__(self) -> str:
        return self.name


class Technology(models.Model):
    """A tool or language used in a project, e.g. "React" or "PostgreSQL"."""

    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ("name",)
        verbose_name_plural = "technologies"

    def __str__(self) -> str:
        return self.name


class Project(models.Model):
    """A portfolio project."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200,
        unique=True,
        help_text="URL-friendly name. It is filled from the title automatically.",
    )
    short_description = models.CharField(
        max_length=300,
        help_text="One or two lines shown in the project list.",
    )
    full_description = models.TextField(help_text="The full project story.")
    technologies = models.ManyToManyField(
        Technology,
        blank=True,
        related_name="projects",
        help_text="Pick existing technologies, or add new ones with the green + button.",
    )
    github_url = models.URLField(blank=True)
    live_demo_url = models.URLField(blank=True)
    image = models.ImageField(upload_to="projects/", blank=True)
    is_featured = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers come first.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive projects are hidden from the site.",
    )

    class Meta:
        ordering = ("display_order", "-created_at")

    def __str__(self) -> str:
        return self.title


class Experience(models.Model):
    """A job, internship, or other work experience."""

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full time"
        PART_TIME = "part_time", "Part time"
        CONTRACT = "contract", "Contract"
        FREELANCE = "freelance", "Freelance"
        INTERNSHIP = "internship", "Internship"
        VOLUNTEER = "volunteer", "Volunteer"
        OTHER = "other", "Other"

    organization = models.CharField(
        max_length=200,
        help_text="Company or organization name.",
    )
    position = models.CharField(max_length=200)
    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices,
        blank=True,
    )
    location = models.CharField(max_length=200, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(
        null=True,
        blank=True,
        help_text="Leave empty while the role is current.",
    )
    is_current = models.BooleanField(
        default=False,
        help_text="Tick this for the role you have now.",
    )
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers come first.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive entries are hidden from the site.",
    )

    class Meta:
        ordering = ("display_order", "-start_date")
        verbose_name_plural = "experience"
        constraints = [
            models.CheckConstraint(
                condition=Q(is_current=False) | Q(end_date__isnull=True),
                name="experience_current_has_no_end_date",
            ),
            models.CheckConstraint(
                condition=Q(end_date__isnull=True) | Q(end_date__gte=F("start_date")),
                name="experience_end_date_not_before_start_date",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}

        if self.is_current and self.end_date:
            errors["end_date"] = "Leave the end date empty while the role is current."

        if not self.is_current and not self.end_date:
            errors["end_date"] = "Add an end date, or mark the role as current."

        if self.start_date and self.end_date and self.end_date < self.start_date:
            errors["end_date"] = "The end date cannot be earlier than the start date."

        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        return f"{self.position} at {self.organization}"


class Education(models.Model):
    """A degree, diploma, or course."""

    institution = models.CharField(max_length=200)
    qualification = models.CharField(
        max_length=200,
        help_text="Degree or certificate, for example BSc in Computer Science.",
    )
    field_of_study = models.CharField(max_length=200, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers come first.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Inactive entries are hidden from the site.",
    )

    class Meta:
        ordering = ("display_order", "-end_date")
        verbose_name_plural = "education"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(end_date__isnull=True)
                    | Q(start_date__isnull=True)
                    | Q(end_date__gte=F("start_date"))
                ),
                name="education_end_date_not_before_start_date",
            )
        ]

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError(
                {"end_date": "The end date cannot be earlier than the start date."}
            )

    def __str__(self) -> str:
        return f"{self.qualification} at {self.institution}"


class ContactMessage(models.Model):
    """A message sent from the contact form."""

    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    is_read = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.name} <{self.email}>"


# Appearance settings

# The colour the site uses until the owner saves another one.
DEFAULT_PRIMARY_COLOR = "#2563EB"

HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")


def validate_hex_color(value: str) -> None:
    """Accept only a six-digit hexadecimal colour, such as ``#2563EB``."""
    if not HEX_COLOR_PATTERN.fullmatch(value or ""):
        raise ValidationError(
            "Enter a six-digit hexadecimal color, for example #2563EB."
        )


class SiteAppearance(models.Model):
    """The single record that holds the website appearance settings.

    There is one global record, always ``id=1``: ``save()`` forces that key and
    a database constraint rejects any other one. More appearance fields can be
    added here later without a second row.
    """

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    primary_color = models.CharField(
        max_length=7,
        default=DEFAULT_PRIMARY_COLOR,
        validators=[validate_hex_color],
        help_text="Six-digit hexadecimal color with the leading #, for example #2563EB.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "website appearance"
        verbose_name_plural = "website appearance"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(id=1),
                name="siteappearance_single_row",
            )
        ]

    def __str__(self) -> str:
        return f"Website appearance ({self.primary_color})"

    def save(self, *args, **kwargs):
        # One global record: every save writes row 1. The row may not exist yet,
        # so the save is an UPDATE and Django inserts when no row is matched.
        self.pk = 1
        if self.primary_color:
            self.primary_color = self.primary_color.upper()
        self._state.adding = False
        kwargs.pop("force_insert", None)
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "SiteAppearance":
        """The saved record, or an unsaved one that carries the defaults."""
        return cls.objects.filter(pk=1).first() or cls()
