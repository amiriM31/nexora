from django.core.management.base import BaseCommand
from apps.wallet.services import prepare_daily_payouts

class Command(BaseCommand):
    help = 'Prepare daily payout batches (no external transfer).'

    def handle(self, *args, **options):
        batches = prepare_daily_payouts()
        self.stdout.write(self.style.SUCCESS(f'Prepared {len(batches)} payout batch(es).'))
        for b in batches:
            self.stdout.write(f'- {b.id} provider={b.provider} currency={b.currency} total={b.total_amount} status={b.status}')
