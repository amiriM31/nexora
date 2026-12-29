from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.utils import timezone
from apps.affiliates.models import ClickEvent, Conversion
from apps.ai_hub.services import generate_daily_insight_for_user

class Command(BaseCommand):
    help = 'Generate daily AI/rule-based insights for users (safe to run by cron).'

    def handle(self, *args, **options):
        User = get_user_model()
        today = timezone.localdate()
        created = 0
        for user in User.objects.filter(is_active=True):
            clicks = ClickEvent.objects.filter(owner=user, created_at__date=today).count()
            conv_qs = Conversion.objects.filter(tracked_link__user=user, created_at__date=today)
            conversions = conv_qs.count()
            commission = conv_qs.aggregate(v=Sum('commission_amount'))['v'] or 0
            from django.db.models import Count
            top_offer = (
                ClickEvent.objects.filter(owner=user, created_at__date=today)
                .values('offer__title').annotate(c=Count('id')).order_by('-c').first()
            )
            metrics = {
                'clicks': clicks,
                'conversions': conversions,
                'commission': float(commission),
                'top_offer': (top_offer or {}).get('offer__title'),
                'date': str(today),
            }
            generate_daily_insight_for_user(user, metrics)
            created += 1
        self.stdout.write(self.style.SUCCESS(f'Insights generated for {created} users.'))
