from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand

from recipes_app.models import Admin


class Command(BaseCommand):
    help = "Create or update an admin login: python manage.py create_admin <name> <password>"

    def add_arguments(self, parser):
        parser.add_argument("name")
        parser.add_argument("password")

    def handle(self, *args, **opts):
        Admin.objects.update_or_create(
            a_name=opts["name"],
            defaults={"a_password": make_password(opts["password"])},
        )
        self.stdout.write(self.style.SUCCESS("Admin '%s' is ready." % opts["name"]))
