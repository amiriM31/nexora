import hashlib, secrets
from django.http import HttpResponse, HttpResponseRedirect, Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from .models import TrackedLink, ClickEvent, Offer
from apps.ai_hub.services import generate_marketing_copy

def index(request):
    return redirect('offers_public')

def track_redirect(request, code):
    link = TrackedLink.objects.filter(code=code, is_active=True).select_related('offer', 'user').first()
    if not link:
        raise Http404('Link not found')
    ip = (request.META.get('HTTP_X_FORWARDED_FOR','').split(',')[0] or request.META.get('REMOTE_ADDR','') or '').strip()
    ip_hash = hashlib.sha256(ip.encode('utf-8')).hexdigest()[:40] if ip else ''
    ua = request.META.get('HTTP_USER_AGENT','')[:255]
    device = 'mobile' if any(x in ua.lower() for x in ['mobile','android','iphone']) else 'desktop'
    ClickEvent.objects.create(
        tracked_link=link,
        offer=link.offer,
        owner=link.user,
        ip_hash=ip_hash,
        country=request.META.get('HTTP_CF_IPCOUNTRY','')[:2],
        device=device,
        referrer=request.META.get('HTTP_REFERER','')[:500],
        user_agent_short=ua,
        session_id=request.session.session_key or '',
    )
    return HttpResponseRedirect(link.target_url)

def offers_public(request):
    offers = Offer.objects.filter(status='active').order_by('-created_at')
    q = (request.GET.get('q') or '').strip()
    if q:
        offers = offers.filter(title__icontains=q)
    return render(request, 'affiliates/offers.html', {'offers': offers, 'q': q})

def offer_detail(request, slug):
    offer = get_object_or_404(Offer, slug=slug, status='active')
    user_link = None
    marketing_copy = None
    if request.user.is_authenticated:
        user_link = TrackedLink.objects.filter(user=request.user, offer=offer, is_active=True).first()
        if request.method == 'POST':
            action = request.POST.get('action')
            if action == 'create_link' and not user_link:
                code = (slugify(request.user.username)[:8] or 'u') + '-' + secrets.token_hex(3)
                user_link = TrackedLink.objects.create(
                    user=request.user, offer=offer, code=code, target_url=offer.affiliate_url_template,
                    utm_source='nexora', utm_medium='affiliate', utm_campaign=offer.slug[:50], is_active=True
                )
                messages.success(request, 'تم إنشاء رابط التتبع الخاص بك.')
            elif action == 'gen_copy':
                lang = request.POST.get('lang','ar')
                marketing_copy = generate_marketing_copy(offer, lang=lang)
                if user_link:
                    marketing_copy = marketing_copy.replace('{{TRACK_LINK}}', request.build_absolute_uri(f'/r/{user_link.code}/'))
                else:
                    marketing_copy = marketing_copy.replace('{{TRACK_LINK}}', request.build_absolute_uri(f'/offers/{offer.slug}/'))
    return render(request, 'affiliates/offer_detail.html', {'offer': offer, 'user_link': user_link, 'marketing_copy': marketing_copy})
