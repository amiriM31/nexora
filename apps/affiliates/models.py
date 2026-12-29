import uuid
from django.conf import settings
from django.db import models

class AffiliateNetwork(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    website = models.URLField(blank=True)
    api_type = models.CharField(max_length=50, blank=True)  # manual/impact/cj/amazon
    api_config = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Offer(models.Model):
    class CommissionType(models.TextChoices):
        PERCENT='percent','Percent'
        FIXED='fixed','Fixed'
        CPA='cpa','CPA'
        CPC='cpc','CPC'
    class Status(models.TextChoices):
        DRAFT='draft','Draft'
        ACTIVE='active','Active'
        PAUSED='paused','Paused'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    network = models.ForeignKey(AffiliateNetwork, null=True, blank=True, on_delete=models.SET_NULL)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='offers')
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, blank=True)
    country_scope = models.JSONField(default=list, blank=True)
    source_url = models.URLField()
    affiliate_url_template = models.URLField(help_text='Destination/affiliate URL')
    commission_type = models.CharField(max_length=20, choices=CommissionType.choices, default=CommissionType.PERCENT)
    commission_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    ai_generated = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class TrackedLink(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tracked_links')
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name='tracked_links')
    code = models.CharField(max_length=32, unique=True)
    target_url = models.URLField()
    utm_source = models.CharField(max_length=100, blank=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    smart_routing_enabled = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.code

class ClickEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tracked_link = models.ForeignKey(TrackedLink, on_delete=models.CASCADE, related_name='clicks')
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name='clicks')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_clicks')
    ip_hash = models.CharField(max_length=128, blank=True)
    country = models.CharField(max_length=2, blank=True)
    city = models.CharField(max_length=100, blank=True)
    device = models.CharField(max_length=50, blank=True)
    os = models.CharField(max_length=50, blank=True)
    browser = models.CharField(max_length=50, blank=True)
    referrer = models.URLField(blank=True)
    user_agent_short = models.CharField(max_length=255, blank=True)
    is_bot = models.BooleanField(default=False)
    fraud_score = models.FloatField(default=0)
    session_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        indexes = [models.Index(fields=['created_at']), models.Index(fields=['owner','created_at'])]

class Conversion(models.Model):
    class Status(models.TextChoices):
        PENDING='pending','Pending'
        APPROVED='approved','Approved'
        REJECTED='rejected','Rejected'
        PAID='paid','Paid'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tracked_link = models.ForeignKey(TrackedLink, null=True, blank=True, on_delete=models.SET_NULL, related_name='conversions')
    click_event = models.ForeignKey(ClickEvent, null=True, blank=True, on_delete=models.SET_NULL, related_name='conversions')
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name='conversions')
    external_id = models.CharField(max_length=120, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    source = models.CharField(max_length=30, default='manual')  # webhook/manual/api
    happened_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
