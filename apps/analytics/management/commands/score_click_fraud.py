from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Count
from apps.affiliates.models import ClickEvent

class Command(BaseCommand):
    help = 'Simple rule-based fraud scoring for clicks (automation, no AI key required).'

    def handle(self, *args, **options):
        # mark repeated IP+link bursts as suspicious
        recent = timezone.now() - timezone.timedelta(hours=24)
        qs = ClickEvent.objects.filter(created_at__gte=recent)
        suspicious = (
            qs.values('tracked_link_id','ip_hash')
              .annotate(c=Count('id'))
              .filter(c__gte=10, ip_hash__gt='')
        )
        updated = 0
        for row in suspicious:
            updated += qs.filter(tracked_link_id=row['tracked_link_id'], ip_hash=row['ip_hash'], is_bot=False).update(
                is_bot=True, fraud_score=0.9
            )
        # very fast duplicate user-agent-less clicks
        ua_empty = qs.filter(user_agent_short='').update(fraud_score=0.5)
        self.stdout.write(self.style.SUCCESS(f'Fraud scoring done. bot-marked={updated}, ua_empty_scored={ua_empty}'))
