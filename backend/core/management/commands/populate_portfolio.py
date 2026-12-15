"""Insert the owner's real portfolio content into the database.

This command is a one-time bootstrap. Every record is looked up by its natural
key (a skill name and category, a project slug, and so on), so running the
command again does not make duplicates. A record that already exists is left
alone, and nothing is ever deleted.

The content lives here only to fill an empty database. After the first run,
edit everything in the Django Admin.

Usage:
    python manage.py populate_portfolio
    python manage.py populate_portfolio --dry-run
"""

from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Education, Experience, Project, Skill, Technology

# (name, category, display_order). Proficiency stays empty on purpose:
# there is no agreed level for any of these skills.
SKILLS = [
    ("JavaScript", Skill.Category.FRONTEND, 1),
    ("HTML5", Skill.Category.FRONTEND, 2),
    ("CSS3", Skill.Category.FRONTEND, 3),
    ("React", Skill.Category.FRONTEND, 4),
    ("Node.js", Skill.Category.BACKEND, 1),
    ("Express.js", Skill.Category.BACKEND, 2),
    ("REST APIs", Skill.Category.BACKEND, 3),
    ("MongoDB", Skill.Category.DATABASE, 1),
    ("React Native", Skill.Category.MOBILE, 1),
    ("Android Development", Skill.Category.MOBILE, 2),
    ("Git", Skill.Category.TOOLS, 1),
    ("GitHub", Skill.Category.TOOLS, 2),
    ("Android Studio", Skill.Category.TOOLS, 3),
    ("Visual Studio Code", Skill.Category.TOOLS, 4),
    ("npm", Skill.Category.TOOLS, 5),
]

HEALTH_CORNER_DESCRIPTION = (
    "Health Corner is an undergraduate group project developed at the "
    "University of Gondar. It focuses on preventive healthcare and family "
    "wellness through features such as activity tracking, women's health, "
    "children's health, nutrition, sleep management, facility location, AI "
    "wellness guidance, community interaction, and reminders.\n\n"
    "The AI component provides general wellness guidance and is not intended "
    "to diagnose or treat medical conditions.\n\n"
    "Frontend repository: https://github.com/DagimawiMT/health-corner-frontend\n"
    "Backend repository: https://github.com/DagimawiMT/health-corner-backend"
)

MAYA_DESCRIPTION = (
    "Designed and developed a website for a photography and videography "
    "studio concept, including a gallery, services, packages, blog, contact "
    "section, and content management/admin panel.\n\n"
    "The project was developed and presented as a proposal to a potential "
    "client. It was not finalized as a commissioned client project."
)

# The project model has one GitHub URL, so the frontend repository is the
# main link and the backend repository is written in the description.
PROJECTS = [
    {
        "lookup": {"slug": "health-corner"},
        "defaults": {
            "title": "Health Corner",
            "short_description": (
                "An AI-integrated healthcare support system focused on "
                "preventive wellness and family health management."
            ),
            "full_description": HEALTH_CORNER_DESCRIPTION,
            "github_url": "https://github.com/DagimawiMT/health-corner-frontend",
            "live_demo_url": "",
            "is_featured": True,
            "display_order": 1,
        },
        "technologies": [
            "React Native",
            "Node.js",
            "Express.js",
            "MongoDB",
            "Socket.IO",
        ],
    },
    {
        "lookup": {"slug": "maya-pictures-studio-web"},
        "defaults": {
            "title": "Maya Pictures – Studio Web",
            "short_description": (
                "A photography and videography studio website developed and "
                "presented as a proposed client solution."
            ),
            "full_description": MAYA_DESCRIPTION,
            "github_url": "",
            "live_demo_url": "https://studio-web-2uel.vercel.app/",
            "is_featured": True,
            "display_order": 2,
        },
        # No technology is recorded: none can be verified from the project
        # information, so nothing is claimed here.
        "technologies": [],
    },
]

EXPERIENCES = [
    {
        "lookup": {
            "organization": "CDHI",
            "position": "Software Developer Intern",
            "start_date": date(2026, 1, 1),
        },
        "defaults": {
            "employment_type": Experience.EmploymentType.INTERNSHIP,
            "end_date": date(2026, 3, 31),
            "is_current": False,
            "description": (
                "Assisted with Bahmni EMR customization and deployment at local "
                "healthcare facilities. Supported pharmacy management system "
                "development, helped train healthcare staff at Maraki and "
                "Mntwab health facilities, and assisted with LAN installation, "
                "configuration, network troubleshooting, computer maintenance, "
                "software installation, and technical support."
            ),
            "display_order": 1,
        },
    },
]

EDUCATION = [
    {
        "lookup": {
            "institution": "University of Gondar",
            "qualification": "Bachelor of Science (BSc)",
        },
        "defaults": {
            "field_of_study": "Computer Science",
            "display_order": 1,
        },
    },
    {
        "lookup": {
            "institution": "Gondar Polytechnic College",
            "qualification": "Level V",
        },
        "defaults": {
            "field_of_study": "Electrical/Electronic Equipment Servicing",
            "display_order": 2,
        },
    },
]


class Command(BaseCommand):
    help = (
        "Insert the owner's real portfolio content. Safe to run more than "
        "once: existing records are kept and nothing is deleted."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be created without writing to the database.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        report = {}

        with transaction.atomic():
            for model in (Skill, Technology, Project, Experience, Education):
                report[model._meta.verbose_name_plural] = {"created": 0, "existing": 0}

            self._insert_skills(report, dry_run)
            technology_by_name = self._insert_technologies(report, dry_run)
            self._insert_projects(report, dry_run, technology_by_name)
            self._insert_experiences(report, dry_run)
            self._insert_education(report, dry_run)

            if dry_run:
                transaction.set_rollback(True)

        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run: nothing was saved."))

        self.stdout.write("")
        for label, counts in report.items():
            self.stdout.write(
                f"{label}: {counts['created']} created, "
                f"{counts['existing']} already present"
            )

    def _insert_skills(self, report, dry_run):
        for name, category, display_order in SKILLS:
            skill, created = Skill.objects.get_or_create(
                name=name,
                category=category,
                defaults={"display_order": display_order},
            )
            self._count(report, Skill._meta.verbose_name_plural, created)
            self._log("Skill", skill, created)

    def _insert_technologies(self, report, dry_run):
        """Create every technology a project uses, and return them by name."""
        names = sorted(
            {name for project in PROJECTS for name in project["technologies"]}
        )
        technology_by_name = {}
        for name in names:
            technology, created = Technology.objects.get_or_create(name=name)
            technology_by_name[name] = technology
            self._count(report, Technology._meta.verbose_name_plural, created)
            self._log("Technology", technology, created)
        return technology_by_name

    def _insert_projects(self, report, dry_run, technology_by_name):
        label = Project._meta.verbose_name_plural
        for project_data in PROJECTS:
            project, created = Project.objects.get_or_create(
                **project_data["lookup"],
                defaults=project_data["defaults"],
            )
            self._count(report, label, created)
            self._log("Project", project, created)

            # Only a new project gets its technologies. A project that is
            # already there keeps whatever the Admin says.
            if created and project_data["technologies"]:
                project.technologies.set(
                    technology_by_name[name] for name in project_data["technologies"]
                )

    def _insert_experiences(self, report, dry_run):
        label = Experience._meta.verbose_name_plural
        for entry in EXPERIENCES:
            experience, created = Experience.objects.get_or_create(
                **entry["lookup"],
                defaults=entry["defaults"],
            )
            self._count(report, label, created)
            self._log("Experience", experience, created)

    def _insert_education(self, report, dry_run):
        label = Education._meta.verbose_name_plural
        for entry in EDUCATION:
            education, created = Education.objects.get_or_create(
                **entry["lookup"],
                defaults=entry["defaults"],
            )
            self._count(report, label, created)
            self._log("Education", education, created)

    @staticmethod
    def _count(report, label, created):
        report[label]["created" if created else "existing"] += 1

    def _log(self, kind, instance, created):
        action = "Created" if created else "Kept   "
        self.stdout.write(f"{action} {kind.lower()}: {instance}")
