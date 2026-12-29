from django.conf import settings
from django.utils import timezone
from .models import AITaskLog, AIProviderConfig, AIInsight

def ai_enabled():
    # Enabled if env/config provides provider+key, else rule-based fallback still works
    if getattr(settings, 'AI_API_KEY', '') and getattr(settings, 'AI_PROVIDER', ''):
        return True
    return AIProviderConfig.objects.filter(is_active=True).exclude(api_key_encrypted='').exists()

def log_task(task_type, input_data=None, output_data=None, status='ok', user=None, tokens_cost=0):
    return AITaskLog.objects.create(
        user=user,
        task_type=task_type,
        input=input_data or {},
        output=output_data or {},
        status=status,
        tokens_cost=tokens_cost,
    )

def rule_based_insight(metrics):
    clicks = metrics.get('clicks', 0)
    conversions = metrics.get('conversions', 0)
    commission = metrics.get('commission', 0)
    top_offer = metrics.get('top_offer') or 'N/A'
    rate = (conversions / clicks * 100) if clicks else 0
    suggestions = []
    if clicks == 0:
        suggestions.append('ابدأ بنشر أول رابط تتبع على قناة واحدة (واتساب/تلغرام/موقع).')
    if clicks > 0 and conversions == 0:
        suggestions.append('النقرات موجودة بدون تحويلات: جرّب عرضًا أقرب للجمهور أو حسّن نص الإعلان.')
    if rate > 0:
        suggestions.append(f'معدل التحويل الحالي {rate:.2f}% — ركّز على العرض الأفضل.')
    suggestions.append(f'أفضل عرض حاليًا: {top_offer}.')
    summary = (
        f"ملخص اليوم: {clicks} نقرة، {conversions} تحويل، عمولة {commission}. "
        + ' '.join(suggestions)
    )
    return summary

def generate_daily_insight_for_user(user, metrics):
    # Rule-based by default (no external AI call required). If AI is configured later, plug provider here.
    summary = rule_based_insight(metrics)
    provider = getattr(settings, 'AI_PROVIDER', '') or 'rules'
    insight = AIInsight.objects.create(
        user=user,
        period=timezone.localdate(),
        summary_text=summary,
        metrics=metrics,
    )
    log_task('insight', input_data={'metrics': metrics}, output_data={'summary': summary, 'provider': provider}, status='ok', user=user)
    return insight

def generate_marketing_copy(offer, lang='ar'):
    title = offer.title
    commission = f"{offer.commission_value}{'%' if offer.commission_type=='percent' else ' ' + offer.currency}"
    templates = {
        'en': "🔥 " + title + "\nDiscover a global opportunity: " + title + ".\n✅ Useful offer with global demand.\n💰 Commission: " + commission + ".\n👉 Link: {TRACK_LINK}\n#NEXORA #Affiliate #DigitalOpportunity #OnlineBusiness",
        'fr': "🔥 " + title + "\nDécouvrez une opportunité mondiale : " + title + ".\n✅ Offre utile / forte demande.\n💰 Commission : " + commission + ".\n👉 Lien : {TRACK_LINK}\n#NEXORA #Affiliation #BusinessEnLigne",
        'ar': "🔥 " + title + "\nفرصة رقمية عالمية: " + title + ".\n✅ عرض مطلوب وله طلب عالمي.\n💰 العمولة: " + commission + ".\n👉 الرابط: {TRACK_LINK}\n#NEXORA #تسويق_بالعمولة #ربح_من_الإنترنت #فرص_رقمية",
        'hi': "🔥 " + title + "\nवैश्विक डिजिटल अवसर: " + title + ".\n✅ उपयोगी ऑफर, ज्यादा मांग।\n💰 कमीशन: " + commission + ".\n👉 लिंक: {TRACK_LINK}\n#NEXORA #Affiliate #OnlineEarning #DigitalIndia",
        'zh': "🔥 " + title + "\n全球数字机会：" + title + "\n✅ 实用产品，全球需求高。\n💰 佣金：" + commission + "\n👉 链接：{TRACK_LINK}\n#NEXORA #Affiliate #OnlineBusiness #DigitalOpportunity",
        'pt': "🔥 " + title + "\nOportunidade digital global: " + title + ".\n✅ Oferta útil com alta demanda.\n💰 Comissão: " + commission + ".\n👉 Link: {TRACK_LINK}\n#NEXORA #Afiliados #RendaOnline",
        'id': "🔥 " + title + "\nPeluang digital global: " + title + ".\n✅ Penawaran berguna, permintaan tinggi.\n💰 Komisi: " + commission + ".\n👉 Link: {TRACK_LINK}\n#NEXORA #Affiliate #PeluangDigital",
    }
    text = templates.get(lang, templates['en'])
    log_task('copy', input_data={'offer': str(offer.id), 'lang': lang}, output_data={'text': text}, status='ok')
    return text
