from django.contrib import admin
from .models import Wallet, LedgerEntry, PayoutMethod, PayoutRequest, PayoutBatch, PayoutTransaction, KYCProfile, FinancialAuditLog

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user','balance_available','balance_pending','currency','minimum_payout','auto_payout_enabled','payout_frequency')

@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ('wallet','type','amount','reference_type','reference_id','created_at')
    list_filter = ('type',)

@admin.register(PayoutMethod)
class PayoutMethodAdmin(admin.ModelAdmin):
    list_display = ('user','provider','currency','country','status','is_default','created_at')
    list_filter = ('provider','status','currency')

@admin.register(PayoutRequest)
class PayoutRequestAdmin(admin.ModelAdmin):
    list_display = ('user','amount','currency','status','method','payout_method','tx_ref','created_at')
    list_filter = ('status','currency')

@admin.register(PayoutBatch)
class PayoutBatchAdmin(admin.ModelAdmin):
    list_display = ('id','provider','currency','status','scheduled_for','total_amount','created_at')
    list_filter = ('provider','status','currency')

@admin.register(PayoutTransaction)
class PayoutTransactionAdmin(admin.ModelAdmin):
    list_display = ('id','user','provider','amount','currency','status','provider_ref','idempotency_key')
    list_filter = ('provider','status','currency')
    search_fields = ('idempotency_key','provider_ref')

@admin.register(KYCProfile)
class KYCProfileAdmin(admin.ModelAdmin):
    list_display = ('user','status','country','legal_name','updated_at')
    list_filter = ('status','country')

@admin.register(FinancialAuditLog)
class FinancialAuditLogAdmin(admin.ModelAdmin):
    list_display = ('created_at','actor','action','reference_type','reference_id')
    list_filter = ('action',)
    readonly_fields = ('created_at','actor','action','reference_type','reference_id','payload')
