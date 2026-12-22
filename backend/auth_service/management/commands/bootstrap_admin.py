"""Create the first active admin user + organization for self-hosted installs."""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from auth_service.models import Organization, User


class Command(BaseCommand):
    help = (
        "Create an organization and an active admin user without requiring "
        "open registration or an email provider."
    )

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True, help="Admin email / login")
        parser.add_argument("--password", required=True, help="Admin password")
        parser.add_argument(
            "--org",
            default="Local Workspace",
            help="Organization name (default: Local Workspace)",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        email = options["email"].strip().lower()
        password = options["password"]
        org_name = options["org"].strip()

        user = User.objects.filter(email=email).first()
        if user:
            if not user.organization:
                user.organization = self._get_or_create_org(org_name)
            user.is_active = True
            user.role = User.Role.ADMIN
            user.set_password(password)
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f"Updated existing user {email} as admin of {user.organization.name}."
                )
            )
            return

        org = self._get_or_create_org(org_name)
        User.objects.create_user(
            email=email,
            password=password,
            organization=org,
            role=User.Role.ADMIN,
            is_active=True,
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Created organization '{org.name}' and active admin user '{email}'."
            )
        )

    @staticmethod
    def _get_or_create_org(name: str) -> Organization:
        base_slug = slugify(name) or "workspace"
        slug = base_slug
        counter = 1
        while Organization.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return Organization.objects.create(name=name, slug=slug)
