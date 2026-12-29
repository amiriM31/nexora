from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import render
from django.utils import timezone
from apps.affiliates.models import ClickEvent, Conversion, TrackedLink, Offer
from apps.ai_hub.models import AIInsight

@login_required
def index(request):
    user = request.user
    today = timezone.localdate()
    clicks_qs = ClickEvent.objects.filter(owner=user)
    today_clicks = clicks_qs.filter(created_at__date=today)
    conv_qs = Conversion.objects.filter(tracked_link__user=user)
    today_conv = conv_qs.filter(created_at__date=today)

    stats = {
        'clicks_total': clicks_qs.count(),
        'clicks_today': today_clicks.count(),
        'unique_today': today_clicks.values('ip_hash','session_id').distinct().count(),
        'conversions_total': conv_qs.count(),
        'conversions_today': today_conv.count(),
        'commission_total': conv_qs.aggregate(v=Sum('commission_amount'))['v'] or 0,
        'commission_pending': conv_qs.filter(status='pending').aggregate(v=Sum('commission_amount'))['v'] or 0,
        'commission_approved': conv_qs.filter(status='approved').aggregate(v=Sum('commission_amount'))['v'] or 0,
        'links_total': TrackedLink.objects.filter(user=user).count(),
        'offers_active': Offer.objects.filter(status='active').count(),
    }

    top_offers = (
        clicks_qs.values('offer__title').annotate(clicks=Count('id')).order_by('-clicks')[:5]
    )
    recent_clicks = clicks_qs.select_related('offer', 'tracked_link').order_by('-created_at')[:15]
    recent_conversions = conv_qs.select_related('offer', 'tracked_link').order_by('-created_at')[:10]
    latest_insight = AIInsight.objects.filter(user=user).order_by('-created_at').first()

    # 7-day series (simple)
    last7 = []
    for i in range(6, -1, -1):
        day = today - timezone.timedelta(days=i)
        last7.append({
            'date': day.strftime('%m-%d'),
            'clicks': clicks_qs.filter(created_at__date=day).count(),
            'conversions': conv_qs.filter(created_at__date=day).count(),
        })

    context = {
        'stats': stats,
        'top_offers': top_offers,
        'recent_clicks': recent_clicks,
        'recent_conversions': recent_conversions,
        'latest_insight': latest_insight,
        'last7': last7,
        'today': today,
    }
    return render(request, 'analytics/dashboard.html', context)
