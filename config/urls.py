from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.cms.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('affiliate/', include('apps.affiliates.urls')),
    path('offers/', include('apps.affiliates.public_urls')),
    path('marketplace/', include('apps.marketplace.urls')),
    path('wallet/', include('apps.wallet.urls')),
    path('memberships/', include('apps.memberships.urls')),
    path('dashboard/', include('apps.analytics.urls')),
    path('r/', include('apps.affiliates.redirect_urls')),
]
