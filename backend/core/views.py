"""API views for the core app.

Portfolio content is public and read-only. The contact form is the only write
endpoint, and it accepts POST only. Each view lists its allowed HTTP methods,
so a wrong method gets 405 Method Not Allowed instead of a silent success.
"""

from django.db import connection
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import Education, Experience, Project, SiteAppearance, Skill, Technology
from .serializers import (
    ContactMessageSerializer,
    EducationSerializer,
    ExperienceSerializer,
    ProjectDetailSerializer,
    ProjectListSerializer,
    SiteAppearanceSerializer,
    SkillSerializer,
    TechnologySerializer,
)


class HealthCheckView(APIView):
    """Report that the API is running, and whether the database answers.

    Always returns HTTP 200 so the frontend can tell "server down" apart from
    "server up but database unavailable".
    """

    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(
            {
                "status": "ok",
                "service": "portfolio-backend",
                "database": self._database_status(),
            }
        )

    @staticmethod
    def _database_status() -> str:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            return "unavailable"
        return "ok"


class ReadOnlyListView(generics.ListAPIView):
    """A public list that accepts GET (and HEAD/OPTIONS) and nothing else."""

    http_method_names = ("get", "head", "options")
    authentication_classes = []
    permission_classes = []


class SkillListView(ReadOnlyListView):
    """Active skills, grouped by the frontend using ``category``."""

    serializer_class = SkillSerializer

    def get_queryset(self):
        return Skill.objects.filter(is_active=True)


class TechnologyListView(ReadOnlyListView):
    """Technologies that at least one active project uses."""

    serializer_class = TechnologySerializer

    def get_queryset(self):
        return Technology.objects.filter(projects__is_active=True).distinct()


class ProjectListView(ReadOnlyListView):
    """Active projects, ordered by ``display_order``."""

    serializer_class = ProjectListSerializer

    def get_queryset(self):
        return Project.objects.filter(is_active=True).prefetch_related("technologies")


class FeaturedProjectListView(ProjectListView):
    """Active projects with ``is_featured`` ticked."""

    def get_queryset(self):
        return super().get_queryset().filter(is_featured=True)


class ProjectDetailView(generics.RetrieveAPIView):
    """One active project, looked up by its slug."""

    serializer_class = ProjectDetailSerializer
    lookup_field = "slug"
    http_method_names = ("get", "head", "options")
    authentication_classes = []
    permission_classes = []

    def get_queryset(self):
        return Project.objects.filter(is_active=True).prefetch_related("technologies")


class ExperienceListView(ReadOnlyListView):
    """Active work experience."""

    serializer_class = ExperienceSerializer

    def get_queryset(self):
        return Experience.objects.filter(is_active=True)


class EducationListView(ReadOnlyListView):
    """Active education entries."""

    serializer_class = EducationSerializer

    def get_queryset(self):
        return Education.objects.filter(is_active=True)


class SiteAppearanceView(APIView):
    """The website appearance settings. Public and read-only.

    When no record is saved yet, the answer holds the default settings, so the
    frontend always receives a usable color. A GET never writes to the
    database.
    """

    http_method_names = ("get", "head", "options")
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response(SiteAppearanceSerializer(SiteAppearance.load()).data)


class ContactMessageCreateView(generics.CreateAPIView):
    """Accept one contact message from a visitor. POST only.

    The ``contact`` throttle scope limits how often one anonymous visitor can
    submit. DRF counts per client IP address and returns 429 when the limit is
    reached. The public GET endpoints do not use a throttle scope, so they are
    not limited.
    """

    serializer_class = ContactMessageSerializer
    http_method_names = ("post", "options")
    authentication_classes = []
    permission_classes = []
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "contact"
