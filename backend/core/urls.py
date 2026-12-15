"""URL routes for the core app."""

from django.urls import path

from .views import (
    ContactMessageCreateView,
    EducationListView,
    ExperienceListView,
    FeaturedProjectListView,
    HealthCheckView,
    ProjectDetailView,
    ProjectListView,
    SiteAppearanceView,
    SkillListView,
    TechnologyListView,
)

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("appearance/", SiteAppearanceView.as_view(), name="site-appearance"),
    path("skills/", SkillListView.as_view(), name="skill-list"),
    path("technologies/", TechnologyListView.as_view(), name="technology-list"),
    path("projects/", ProjectListView.as_view(), name="project-list"),
    # Listed before the slug route so "featured" is not read as a slug.
    path(
        "projects/featured/",
        FeaturedProjectListView.as_view(),
        name="project-featured-list",
    ),
    path(
        "projects/<slug:slug>/",
        ProjectDetailView.as_view(),
        name="project-detail",
    ),
    path("experience/", ExperienceListView.as_view(), name="experience-list"),
    path("education/", EducationListView.as_view(), name="education-list"),
    path(
        "contact/",
        ContactMessageCreateView.as_view(),
        name="contact-message-create",
    ),
]
