from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from .models import Wallet, PayoutMethod, PayoutRequest, KYCProfile, PayoutBatch
from .services import get_or_create_wallet, create_payout_request

@login_required
def index(request):
    wallet = get_or_create_wallet(request.user)
    kyc, _ = KYCProfile.objects.get_or_create(user=request.user)
    methods = PayoutMethod.objects.filter(user=request.user).order_by('-is_default','-created_at')
    requests = PayoutRequest.objects.filter(user=request.user).order_by('-created_at')[:20]
    batches = PayoutBatch.objects.order_by('-created_at')[:10] if request.user.is_staff else []

    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'add_method':
                PayoutMethod.objects.create(
                    user=request.user,
                    provider=request.POST.get('provider','manual'),
                    label=request.POST.get('label','')[:100],
                    country=request.POST.get('country','')[:2].upper(),
                    currency=request.POST.get('currency','USD')[:10].upper(),
                    account_holder_name=request.POST.get('account_holder_name','')[:120],
                    account_details_masked=request.POST.get('account_details_masked','')[:255],
                    is_default=bool(request.POST.get('is_default')),
                    status='pending',
                )
                messages.success(request, 'Payout method added (pending verification).')
            elif action == 'save_wallet':
                wallet.minimum_payout = Decimal(request.POST.get('minimum_payout') or wallet.minimum_payout)
                wallet.auto_payout_enabled = bool(request.POST.get('auto_payout_enabled'))
                wallet.payout_frequency = request.POST.get('payout_frequency','daily')
                wallet.save()
                messages.success(request, 'Wallet settings saved.')
            elif action == 'request_payout':
                amount = Decimal(request.POST.get('amount') or '0')
                method_id = request.POST.get('payout_method_id') or None
                method = PayoutMethod.objects.filter(user=request.user, id=method_id).first() if method_id else None
                create_payout_request(request.user, amount, payout_method=method, actor=request.user)
                messages.success(request, 'Payout request created (funds held).')
            elif action == 'save_kyc':
                kyc.legal_name = request.POST.get('legal_name','')[:200]
                kyc.country = request.POST.get('country','')[:2].upper()
                kyc.document_type = request.POST.get('document_type','')[:50]
                kyc.document_ref = request.POST.get('document_ref','')[:120]
                kyc.status = 'pending' if kyc.legal_name else kyc.status
                kyc.save()
                messages.success(request, 'KYC info saved (pending review).')
        except (InvalidOperation, ValueError) as e:
            messages.error(request, str(e))
        return redirect('wallet_index')

    return render(request, 'wallet/index.html', {
        'wallet': wallet, 'methods': methods, 'requests': requests, 'kyc': kyc, 'batches': batches,
    })
