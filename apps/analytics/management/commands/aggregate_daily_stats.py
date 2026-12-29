from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.utils import timezone
from apps.affiliates.models import ClickEvent, Conversion
from apps.analytics.models import DailyStat

class Command(BaseCommand):
    help = 'Aggregate daily click/conversion/commission stats per user.'

    def add_arguments(self, parser):
        parser.add_argument('--date', help='YYYY-MM-DD (default today)')

    def handle(self, *args, **options):
        User = get_user_model()
        date_str = options.get('date')
        day = timezone.datetime.fromisoformat(date_str).date() if date_str else timezone.localdate()
        for user in User.objects.filter(is_active=True):
            clicks_qs = ClickEvent.objects.filter(owner=user, created_at__date=day)
            clicks = clicks_qs.count()
            unique_clicks = clicks_qs.values('ip_hash','session_id').distinct().count()
            conv_qs = Conversion.objects.filter(tracked_link__user=user, created_at__date=day)
            conversions = conv_qs.count()
            commission = conv_qs.aggregate(v=Sum('commission_amount'))['v'] or 0
            revenue = conv_qs.aggregate(v=Sum('amount'))['v'] or 0
            DailyStat.objects.update_or_create(
                owner=user, date=day,
                defaults={
                    'clicks': clicks,
                    'unique_clicks': unique_clicks,
                    'conversions': conversions,
                    'revenue': revenue,
                    'commission': commission,
                }
            )
        self.stdout.write(self.style.SUCCESS(f'Daily stats aggregated for {day}.'))
