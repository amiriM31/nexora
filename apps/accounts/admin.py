from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Profile

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('NEXORA', {'fields': ('role','country','language','timezone','is_verified','referral_code','referred_by')}),
    )
    list_display = ('username','email','role','country','is_verified')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user','display_name','ai_autopilot_enabled')
