import os
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth import get_user_model

def index(request):
    return HttpResponse('NEXORA - accounts app ready.')

def setup_admin(request):
    key = request.GET.get('key','')
    secret = os.environ.get('ADMIN_SETUP_KEY') or os.environ.get('DJANGO_ADMIN_PASSWORD') or 'Nexora@2026'
    if key != secret:
        return HttpResponseForbidden('Forbidden')
    User = get_user_model()
    username = os.environ.get('DJANGO_ADMIN_USERNAME', 'mustapha')
    email = os.environ.get('DJANGO_ADMIN_EMAIL', 'admin@nexora.global')
    password = os.environ.get('DJANGO_ADMIN_PASSWORD') or 'Nexora@2026'
    if User.objects.filter(username=username).exists():
        u = User.objects.get(username=username)
        u.set_password(password)
        u.is_staff = True
        u.is_superuser = True
        u.save()
        return HttpResponse('Admin password reset/confirmed')
    User.objects.create_superuser(username=username, email=email, password=password)
    return HttpResponse('Admin created')
