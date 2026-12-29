from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from .models import Wallet, LedgerEntry, PayoutMethod, PayoutRequest, PayoutBatch, PayoutTransaction, FinancialAuditLog

PROVIDERS_BY_COUNTRY = {
    # MVP routing rules (editable). Real eligibility must be confirmed with providers.
    'US': ['stripe','paypal','payoneer','bank'],
    'FR': ['stripe','paypal','payoneer','bank'],
    'DZ': ['payoneer','bank','manual'],  # verify eligibility with provider
}
DEFAULT_PROVIDERS = ['payoneer','paypal','bank','manual']

def get_or_create_wallet(user):
    wallet, _ = Wallet.objects.get_or_create(user=user, defaults={'currency':'USD'})
    return wallet

def choose_provider(user, method: PayoutMethod|None):
    if method and method.provider:
        return method.provider
    country = getattr(getattr(user, 'kyc_profile', None), 'country', '') or ''
    options = PROVIDERS_BY_COUNTRY.get(country.upper(), DEFAULT_PROVIDERS)
    return options[0]

def log_financial(action, actor=None, reference_type='', reference_id='', payload=None):
    FinancialAuditLog.objects.create(actor=actor, action=action, reference_type=reference_type, reference_id=str(reference_id), payload=payload or {})

@transaction.atomic
def create_payout_request(user, amount, payout_method=None, actor=None):
    wallet = get_or_create_wallet(user)
    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValueError('Amount must be positive')
    if amount < wallet.minimum_payout:
        raise ValueError(f'Minimum payout is {wallet.minimum_payout}')
    if amount > wallet.balance_available:
        raise ValueError('Insufficient available balance')

    method = payout_method or PayoutMethod.objects.filter(user=user, is_default=True, status='verified').first()
    provider = choose_provider(user, method)
    currency = (method.currency if method else wallet.currency) or 'USD'
    today = timezone.localdate().isoformat()
    idem = f"payout:{user.pk}:{currency}:{amount}:{today}:{provider}"

    req, created = PayoutRequest.objects.get_or_create(
        idempotency_key=idem,
        defaults={
            'user': user,
            'payout_method': method,
            'amount': amount,
            'currency': currency,
            'method': provider,
            'status': PayoutRequest.Status.REQUESTED,
        }
    )
    if not created:
        return req, False

    # hold funds (move available -> pending)
    wallet.balance_available -= amount
    wallet.balance_pending += amount
    wallet.save(update_fields=['balance_available','balance_pending'])
    LedgerEntry.objects.create(wallet=wallet, type='payout_hold', amount=-amount, reference_type='payout_request', reference_id=str(req.id), note=f'Hold for payout {provider}')
    log_financial('payout_requested', actor=actor, reference_type='payout_request', reference_id=req.id, payload={'amount': str(amount), 'currency': currency, 'provider': provider})
    return req, True

@transaction.atomic
def prepare_daily_payouts(date=None, actor=None):
    date = date or timezone.localdate()
    created_batches = []
    # only users with auto payout enabled and sufficient available balance
    wallets = Wallet.objects.select_related('user').filter(auto_payout_enabled=True, balance_available__gt=0)
    by_group = {}
    for w in wallets:
        if w.balance_available < w.minimum_payout:
            continue
        method = PayoutMethod.objects.filter(user=w.user, is_default=True, status='verified').first()
        provider = choose_provider(w.user, method)
        currency = (method.currency if method else w.currency) or 'USD'
        key = (provider, currency)
        by_group.setdefault(key, []).append((w, method))
    for (provider, currency), items in by_group.items():
        batch = PayoutBatch.objects.create(provider=provider, currency=currency, status=PayoutBatch.Status.READY, scheduled_for=date)
        total = Decimal('0')
        for w, method in items:
            try:
                req, created = create_payout_request(w.user, w.balance_available, payout_method=method, actor=actor)
            except Exception:
                continue
            tx_idem = f"tx:{req.id}"
            tx, _ = PayoutTransaction.objects.get_or_create(
                idempotency_key=tx_idem,
                defaults={'batch': batch, 'payout_request': req, 'user': w.user, 'provider': provider, 'amount': req.amount, 'currency': req.currency, 'status': PayoutTransaction.Status.QUEUED}
            )
            if tx.batch_id is None:
                tx.batch = batch; tx.save(update_fields=['batch'])
            total += req.amount
        batch.total_amount = total
        batch.save(update_fields=['total_amount'])
        created_batches.append(batch)
        log_financial('payout_batch_prepared', actor=actor, reference_type='payout_batch', reference_id=batch.id, payload={'provider':provider,'currency':currency,'total':str(total)})
    return created_batches

@transaction.atomic
def process_batch(batch: PayoutBatch, actor=None, dry_run=True):
    # MVP: no real money transfer. Mark as SENT/PAID in manual mode only when dry_run=False.
    txs = list(batch.transactions.select_related('payout_request','user'))
    for tx in txs:
        req = tx.payout_request
        if tx.status in (PayoutTransaction.Status.PAID, PayoutTransaction.Status.SENT):
            continue
        if dry_run:
            tx.status = PayoutTransaction.Status.QUEUED
            tx.error_message = 'Dry run: no external transfer executed.'
            tx.save(update_fields=['status','error_message','updated_at'])
            continue
        # Manual/simulated processing only. Real providers require approved API integration.
        tx.status = PayoutTransaction.Status.SENT
        tx.provider_ref = f"MANUAL-{tx.idempotency_key[-12:]}"
        tx.save(update_fields=['status','provider_ref','updated_at'])
        req.status = PayoutRequest.Status.PROCESSING
        req.tx_ref = tx.provider_ref
        req.save(update_fields=['status','tx_ref','updated_at'])
    batch.status = PayoutBatch.Status.SENT if not dry_run else PayoutBatch.Status.READY
    batch.save(update_fields=['status'])
    log_financial('payout_batch_processed', actor=actor, reference_type='payout_batch', reference_id=batch.id, payload={'dry_run':dry_run,'count':len(txs)})
    return batch
