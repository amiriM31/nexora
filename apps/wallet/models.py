import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone

class Wallet(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wallet')
    balance_available = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    balance_pending = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')
    minimum_payout = models.DecimalField(max_digits=14, decimal_places=2, default=50)
    auto_payout_enabled = models.BooleanField(default=False)
    payout_frequency = models.CharField(max_length=20, default='daily')  # daily/weekly/monthly/manual
    def __str__(self): return f"Wallet({self.user})"

class LedgerEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='ledger_entries')
    type = models.CharField(max_length=30)  # commission/bonus/payout/order_fee/adjustment/hold/release
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=100, blank=True)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at']

class PayoutMethod(models.Model):
    class Provider(models.TextChoices):
        BANK='bank','Bank Transfer'
        PAYPAL='paypal','PayPal'
        PAYONEER='payoneer','Payoneer'
        STRIPE='stripe','Stripe'
        MANUAL='manual','Manual'
    class Status(models.TextChoices):
        PENDING='pending','Pending verification'
        VERIFIED='verified','Verified'
        DISABLED='disabled','Disabled'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payout_methods')
    provider = models.CharField(max_length=20, choices=Provider.choices, default=Provider.MANUAL)
    label = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=2, blank=True)
    currency = models.CharField(max_length=10, default='USD')
    account_holder_name = models.CharField(max_length=120, blank=True)
    account_details_masked = models.CharField(max_length=255, blank=True)  # never store secrets/plain full details in MVP
    details_encrypted = models.TextField(blank=True)  # placeholder for encrypted payload
    is_default = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.user} {self.provider} {self.currency}"

class PayoutRequest(models.Model):
    class Status(models.TextChoices):
        REQUESTED='requested','Requested'
        APPROVED='approved','Approved'
        PROCESSING='processing','Processing'
        PAID='paid','Paid'
        FAILED='failed','Failed'
        REJECTED='rejected','Rejected'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payout_requests')
    payout_method = models.ForeignKey(PayoutMethod, null=True, blank=True, on_delete=models.SET_NULL)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    method = models.CharField(max_length=50, blank=True)  # legacy/simple label
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    tx_ref = models.CharField(max_length=120, blank=True)
    idempotency_key = models.CharField(max_length=120, unique=True, blank=True, null=True)
    failure_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class PayoutBatch(models.Model):
    class Status(models.TextChoices):
        DRAFT='draft','Draft'
        READY='ready','Ready'
        SENT='sent','Sent'
        COMPLETED='completed','Completed'
        PARTIAL='partial','Partial'
        FAILED='failed','Failed'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    provider = models.CharField(max_length=20, default='manual')
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    scheduled_for = models.DateField(default=timezone.localdate)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class PayoutTransaction(models.Model):
    class Status(models.TextChoices):
        QUEUED='queued','Queued'
        SENT='sent','Sent'
        PAID='paid','Paid'
        FAILED='failed','Failed'
        SKIPPED='skipped','Skipped'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    batch = models.ForeignKey(PayoutBatch, null=True, blank=True, on_delete=models.SET_NULL, related_name='transactions')
    payout_request = models.OneToOneField(PayoutRequest, on_delete=models.CASCADE, related_name='transaction')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payout_transactions')
    provider = models.CharField(max_length=20, default='manual')
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.QUEUED)
    provider_ref = models.CharField(max_length=120, blank=True)
    idempotency_key = models.CharField(max_length=120, unique=True)
    error_message = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class KYCProfile(models.Model):
    class Status(models.TextChoices):
        NOT_STARTED='not_started','Not started'
        PENDING='pending','Pending'
        VERIFIED='verified','Verified'
        REJECTED='rejected','Rejected'
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='kyc_profile')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NOT_STARTED)
    legal_name = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=2, blank=True)
    document_type = models.CharField(max_length=50, blank=True)
    document_ref = models.CharField(max_length=120, blank=True)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

class FinancialAuditLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=100)
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=100, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at']
