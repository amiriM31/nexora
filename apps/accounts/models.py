import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        MARKETER = 'marketer', 'Marketer'
        PARTNER = 'partner', 'Partner'
        VENDOR = 'vendor', 'Vendor'
        CUSTOMER = 'customer', 'Customer'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=2, blank=True)
    language = models.CharField(max_length=10, default='en')
    timezone = models.CharField(max_length=64, default='UTC')
    role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.MARKETER)
    is_verified = models.BooleanField(default=False)
    referral_code = models.CharField(max_length=20, unique=True, blank=True, null=True)
    referred_by = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='referrals')

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    def __str__(self):
        return self.username or str(self.email)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=120, blank=True)
    avatar = models.URLField(blank=True)
    bio = models.TextField(blank=True)
    payout_method = models.CharField(max_length=50, blank=True)
    payout_details = models.JSONField(default=dict, blank=True)
    ai_autopilot_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"Profile({self.user})"
