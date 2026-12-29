# NEXORA

**NEXORA – Global Digital Commerce & Opportunities**  
*TRADE • EARN • GROW*

A World of Digital Opportunities.

## What this is
An independent Django platform (MVP scaffold) for:
- Affiliate marketing & referral tracking (clicks/conversions)
- Partner/marketer program
- Digital commerce / digital products & services
- Memberships & rewards
- AI-assisted automation (optional)

> This project is fully independent from `C:\ARCHIVES-ENPO-MA`.

## Quick start (Windows / dev)
```powershell
cd C:\NEXORA
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements/dev.txt
copy .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open: http://127.0.0.1:8000/ and http://127.0.0.1:8000/admin/

## Project layout
- `config/` Django config (split settings: base/dev/prod)
- `apps/accounts` users, profiles, roles, referral code
- `apps/affiliates` offers, tracked links, clicks, conversions, `/r/<code>` redirect
- `apps/marketplace` products, orders
- `apps/wallet` wallet, ledger, payouts
- `apps/memberships` plans, subscriptions, rewards
- `apps/ai_hub` AI provider config, task logs, insights
- `apps/analytics` daily stats/dashboard
- `apps/cms` landing pages
- `apps/notifications` notifications
- `apps/integrations` payment/affiliate integrations

## MVP automation (AI optional)
- AI offer import (paste URL -> extract offer)
- AI copy generation (ads/posts/landing)
- AI smart recommendations
- AI fraud scoring for clicks
- AI daily insights

Set `AI_PROVIDER` and `AI_API_KEY` to enable. Without them, the platform should use rule-based defaults.

## Monetization (planned)
- Affiliate commissions
- Pro/Business subscriptions
- Marketplace fees
- Featured offers

## Notes
- Start on free tiers (DB/hosting/Cloudflare). Upgrade when revenue grows.
- Respect affiliate program rules, privacy/GDPR, and anti-fraud requirements.
