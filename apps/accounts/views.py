import os
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib.auth import get_user_model

def index(request):
    return HttpResponse('NEXORA - accounts app ready.')

def setup_admin(request):
    key = request.GET.get('key','')
    secret = os.environ.get('ADMIN_SETUP_KEY') or os.environ.get('DJANGO_ADMIN_PASSWORD')
    if not secret or key != secret:
        return HttpResponseForbidden('Forbidden')
    User = get_user_model()
    username = os.environ.get('DJANGO_ADMIN_USERNAME', 'admin')
    email = os.environ.get('DJANGO_ADMIN_EMAIL', 'admin@nexora.global')
    password = os.environ.get('DJANGO_ADMIN_PASSWORD')
    if not password:
        return HttpResponse('DJANGO_ADMIN_PASSWORD not set')
    if User.objects.filter(username=username).exists():
        return HttpResponse('Admin already exists')
    User.objects.create_superuser(username=username, email=email, password=password)
    return HttpResponse('Admin created')
