import secrets
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from apps.affiliates.models import Offer, TrackedLink

class Command(BaseCommand):
    help = 'Seed demo/global offers and tracked links (idempotent). Replace URLs with your real affiliate links in admin.'

    def add_arguments(self, parser):
        parser.add_argument('--username', default='mustapha')

    def handle(self, *args, **opts):
        User = get_user_model()
        username = opts['username']
        user = User.objects.filter(username=username).first() or User.objects.filter(is_superuser=True).first()
        if not user:
            self.stdout.write(self.style.ERROR('No user found. Create admin first.'))
            return

        offers = [
            ('Booking.com Hotels', 'travel', 'https://www.booking.com/', 'https://www.booking.com/', 25, ['GLOBAL']),
            ('Trip.com Deals', 'travel', 'https://www.trip.com/', 'https://www.trip.com/', 18, ['GLOBAL']),
            ('Agoda Hotels', 'travel', 'https://www.agoda.com/', 'https://www.agoda.com/', 20, ['ASIA']),
            ('Amazon Global', 'ecommerce', 'https://www.amazon.com/', 'https://www.amazon.com/', 12, ['GLOBAL']),
            ('AliExpress', 'ecommerce', 'https://www.aliexpress.com/', 'https://www.aliexpress.com/', 15, ['GLOBAL']),
            ('eBay Deals', 'ecommerce', 'https://www.ebay.com/', 'https://www.ebay.com/', 10, ['GLOBAL']),
            ('Canva Pro', 'digital', 'https://www.canva.com/', 'https://www.canva.com/', 30, ['GLOBAL']),
            ('Shopify', 'digital', 'https://www.shopify.com/', 'https://www.shopify.com/', 40, ['GLOBAL']),
            ('Hostinger Hosting', 'digital', 'https://www.hostinger.com/', 'https://www.hostinger.com/', 35, ['GLOBAL']),
            ('Fiverr Services', 'digital', 'https://www.fiverr.com/', 'https://www.fiverr.com/', 20, ['GLOBAL']),
            ('Notion', 'digital', 'https://www.notion.so/', 'https://www.notion.so/', 15, ['GLOBAL']),
            ('Wise Transfer', 'finance', 'https://wise.com/', 'https://wise.com/', 20, ['GLOBAL']),
            ('Payoneer', 'finance', 'https://www.payoneer.com/', 'https://www.payoneer.com/', 25, ['GLOBAL']),
            ('Coursera', 'education', 'https://www.coursera.org/', 'https://www.coursera.org/', 20, ['GLOBAL']),
            ('Udemy Courses', 'education', 'https://www.udemy.com/', 'https://www.udemy.com/', 15, ['GLOBAL']),
            ('Pictory AI', 'ai', 'https://pictory.ai/', 'https://pictory.ai/', 30, ['GLOBAL']),
            ('Jasper AI', 'ai', 'https://www.jasper.ai/', 'https://www.jasper.ai/', 30, ['GLOBAL']),
        ]

        created = 0
        for title, cat, source_url, aff_url, commission, countries in offers:
            slug = slugify(title)[:200] or secrets.token_hex(4)
            offer, was_created = Offer.objects.get_or_create(
                slug=slug,
                defaults={
                    'owner': user,
                    'title': title,
                    'description': f'{title} offer. Replace affiliate URL with your real tracked affiliate link in admin.',
                    'category': cat,
                    'country_scope': countries,
                    'source_url': source_url,
                    'affiliate_url_template': aff_url,
                    'commission_type': 'percent',
                    'commission_value': commission,
                    'currency': 'USD',
                    'status': 'active',
                    'metadata': {'seeded': True},
                }
            )
            if was_created:
                created += 1
            tl = TrackedLink.objects.filter(user=user, offer=offer).first()
            if not tl:
                code = (slugify(user.username)[:8] or 'u') + '-' + secrets.token_hex(3)
                TrackedLink.objects.create(
                    user=user,
                    offer=offer,
                    code=code,
                    target_url=offer.affiliate_url_template,
                    utm_source='nexora',
                    utm_medium='affiliate',
                    utm_campaign=offer.slug[:50],
                    is_active=True,
                )
        self.stdout.write(self.style.SUCCESS(f'Seed done. New offers: {created}. Total offers: {Offer.objects.count()}. User tracked links: {TrackedLink.objects.filter(user=user).count()}'))
