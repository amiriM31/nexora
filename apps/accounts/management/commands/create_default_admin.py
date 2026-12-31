import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Create default admin from env vars (safe for free deploy).'

    def handle(self, *args, **options):
        User = get_user_model()
        username = os.environ.get('DJANGO_ADMIN_USERNAME', 'admin')
        email = os.environ.get('DJANGO_ADMIN_EMAIL', 'admin@nexora.global')
        password = os.environ.get('DJANGO_ADMIN_PASSWORD')
        if not password:
            self.stdout.write('DJANGO_ADMIN_PASSWORD not set; skipping.')
            return
        if User.objects.filter(username=username).exists():
            self.stdout.write('Admin already exists; skipping.')
            return
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f'Admin created: {username}'))
