from django.core.management.base import BaseCommand
from apps.wallet.models import PayoutBatch
from apps.wallet.services import process_batch

class Command(BaseCommand):
    help = 'Process ready payout batches. Default is dry-run (no real transfer).'

    def add_arguments(self, parser):
        parser.add_argument('--execute', action='store_true', help='Execute manual/simulated processing (NOT real provider transfer).')
        parser.add_argument('--batch', help='Batch UUID')

    def handle(self, *args, **options):
        dry_run = not options['execute']
        qs = PayoutBatch.objects.filter(status__in=['ready','draft'])
        if options.get('batch'):
            qs = qs.filter(id=options['batch'])
        count = 0
        for batch in qs:
            process_batch(batch, dry_run=dry_run)
            count += 1
        mode = 'DRY-RUN' if dry_run else 'EXECUTE-MANUAL'
        self.stdout.write(self.style.SUCCESS(f'Processed {count} batch(es) [{mode}].'))
