from django.contrib import admin
from .models import AffiliateNetwork, Offer, TrackedLink, ClickEvent, Conversion

@admin.register(AffiliateNetwork)
class AffiliateNetworkAdmin(admin.ModelAdmin):
    list_display = ('name','slug','api_type','is_active')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('title','network','commission_type','commission_value','currency','status','ai_generated')
    list_filter = ('status','commission_type','ai_generated')
    search_fields = ('title','slug')

@admin.register(TrackedLink)
class TrackedLinkAdmin(admin.ModelAdmin):
    list_display = ('code','user','offer','is_active','created_at')
    search_fields = ('code',)

@admin.register(ClickEvent)
class ClickEventAdmin(admin.ModelAdmin):
    list_display = ('tracked_link','owner','country','is_bot','fraud_score','created_at')
    list_filter = ('is_bot','country')

@admin.register(Conversion)
class ConversionAdmin(admin.ModelAdmin):
    list_display = ('offer','tracked_link','commission_amount','currency','status','source','created_at')
    list_filter = ('status','source')
