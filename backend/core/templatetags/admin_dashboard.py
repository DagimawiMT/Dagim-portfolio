"""Dashboard panels for the Django Admin index page.

Everything here is built for one request and filtered by the signed-in user's
permissions, so an editor only sees the models they may open. Contact message
bodies are never loaded or shown: only sender, subject and date.
"""

from __future__ import annotations

from django import template
from django.urls import NoReverseMatch, reverse

from core.models import ContactMessage, Education, Experience, Project, Skill, Technology

register = template.Library()

RECENT_LIMIT = 5

# Models that get a count card, with the icon for the card.
STAT_MODELS = (
    (Project, "fas fa-diagram-project"),
    (Skill, "fas fa-code"),
    (Technology, "fas fa-microchip"),
    (Experience, "fas fa-briefcase"),
    (Education, "fas fa-graduation-cap"),
    (ContactMessage, "fas fa-envelope"),
)

# Models that get a "New ..." button, when the user may add records.
ADD_MODELS = (Project, Skill, Technology, Experience, Education)


def _has_perm(user, action: str, model) -> bool:
    """True when the user has `action` (view/add/change) on this model."""
    opts = model._meta
    return user.has_perm(f"{opts.app_label}.{action}_{opts.model_name}")


def _admin_url(action: str, model, *args) -> str | None:
    """Reverse an admin URL, or None when the view does not exist."""
    name = f"admin:{model._meta.app_label}_{model._meta.model_name}_{action}"
    try:
        return reverse(name, args=args)
    except NoReverseMatch:
        return None


def _stat_cards(user) -> list[dict]:
    """One card per model the user may view."""
    cards = []
    for model, icon in STAT_MODELS:
        if not _has_perm(user, "view", model):
            continue
        cards.append(
            {
                "label": model._meta.verbose_name_plural.title(),
                "icon": icon,
                "count": model._default_manager.count(),
                "url": _admin_url("changelist", model),
                "unread": (
                    ContactMessage.objects.filter(is_read=False).count()
                    if model is ContactMessage
                    else None
                ),
            }
        )
    return cards


def _recent_messages(user) -> list[dict] | None:
    """Latest messages, without the message body. None when not permitted."""
    if not _has_perm(user, "view", ContactMessage):
        return None
    can_change = _has_perm(user, "change", ContactMessage)
    rows = ContactMessage.objects.values(
        "pk", "name", "subject", "created_at", "is_read"
    ).order_by("-created_at")[:RECENT_LIMIT]
    return [
        {
            "name": row["name"],
            "subject": row["subject"] or "(no subject)",
            "created_at": row["created_at"],
            "is_read": row["is_read"],
            "url": _admin_url("change", ContactMessage, row["pk"]) if can_change else None,
        }
        for row in rows
    ]


def _recent_projects(user) -> list[dict] | None:
    """Projects touched most recently. None when not permitted."""
    if not _has_perm(user, "view", Project):
        return None
    can_change = _has_perm(user, "change", Project)
    rows = Project.objects.values(
        "pk", "title", "updated_at", "created_at", "is_active"
    ).order_by("-updated_at")[:RECENT_LIMIT]
    return [
        {
            "title": row["title"],
            "updated_at": row["updated_at"],
            "is_active": row["is_active"],
            "url": _admin_url("change", Project, row["pk"]) if can_change else None,
        }
        for row in rows
    ]


def _quick_links(user) -> list[dict]:
    """Shortcuts to create content, plus the message inbox."""
    links = []
    for model in ADD_MODELS:
        if not _has_perm(user, "add", model):
            continue
        links.append(
            {
                "label": f"New {model._meta.verbose_name}",
                "icon": "fa-plus",
                "url": _admin_url("add", model),
            }
        )
    if _has_perm(user, "view", ContactMessage):
        links.append(
            {
                "label": "Contact messages",
                "icon": "fa-envelope-open-text",
                "url": _admin_url("changelist", ContactMessage),
            }
        )
        links.append(
            {
                "label": "Unread messages",
                "icon": "fa-envelope",
                "url": f"{_admin_url('changelist', ContactMessage)}?is_read__exact=0",
            }
        )
    return links


@register.simple_tag(takes_context=True)
def dashboard_panels(context) -> dict:
    """Build every dashboard panel for the current request."""
    request = context.get("request")
    user = getattr(request, "user", None)
    if user is None or not user.is_active:
        return {"stats": [], "recent_messages": None, "recent_projects": None, "quick_links": []}
    return {
        "stats": _stat_cards(user),
        "recent_messages": _recent_messages(user),
        "recent_projects": _recent_projects(user),
        "quick_links": _quick_links(user),
    }
