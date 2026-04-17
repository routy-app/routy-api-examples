# Plans & Features

Not every endpoint is available on every plan. Events, trackers, webhooks, custom domains, partner sub-affiliates — these are plan-gated. If your plan doesn't include a feature, calling its endpoint returns `403 Forbidden`.

The fix is not to try harder. The fix is to check `/v1/my/limits` first and skip features you don't have.

## Check your plan

```bash
curl -H 'Authorization: ApiKey YOUR_TOKEN' \
  https://platform.routy.app/api/v1/my/limits
```

The response lists quotas. Each entry tells you both that the feature is enabled *and* your usage limit for it:

```json
{
  "quotas": [
    { "name": "clicks",         "limit": 1000000, "used": 417203 },
    { "name": "conversions",    "limit": 50000,   "used": 812 },
    { "name": "dynamic_events", "limit": 0 },
    { "name": "webhooks",       "limit": 5 }
  ]
}
```

A quota with `limit: 0` or absent from the list is a feature your plan doesn't include.

## Quota reference

These are the canonical quota keys. Names match backend constants.

| Key | What it gates |
|-----|---------------|
| `accounts` | Affiliate accounts you can have configured. |
| `clicks` | Click events per period. |
| `conversions` | Conversion events per period. |
| `pixels` | Postbacks / pixels. |
| `view-session` | View-session tracking. |
| `webhooks` | Outgoing webhook destinations. |
| `dynamic_events` | `DynamicEvent` rows (the raw per-click event feed). |
| `brand-links` | Brand links you can manage. |
| `branded_link` | Custom domains for cloaked/tracking links. |
| `sub_affilites_partners` | Sub-affiliate / partner accounts. |
| `traffic-sources` | Traffic sources. |
| `events` | Aggregated event rows (Day, Month, Tracker). |
| `affiliate-trackers` | Tracker templates. |
| `link_monitors` | Link uptime monitors. |
| `scheduled_account_integrations` | Scheduled account-integration jobs. |

## Which quota does this endpoint need?

| Endpoint | Quota |
|----------|-------|
| `GET /v1/composites/accounts` | `accounts` |
| `GET /v1/composites/accounts/links` | `brand-links` |
| `GET /v1/reports/account-daily-metrics`, `GET /v1/reports/days` | `clicks` / `conversions` |
| `GET /v1/integrations/accounts/events/dynamic` | `dynamic_events` |
| `GET /v1/integrations/accounts/events/trackers` | `events` + `affiliate-trackers` |
| `GET /v1/integrations/accounts/events/days`, `/months` | `events` |
| `POST /v1/clicks/export` | `clicks` |
| `POST /v1/page-views/export` | `view-session` |

## Pattern: gracefully skip missing features

```python
from _client import session, request_with_retry

s = session()
limits = request_with_retry(s, "GET", "/v1/my/limits").json()
have = {q["name"] for q in limits.get("quotas", []) if q.get("limit", 0) > 0}

if "dynamic_events" not in have:
    print("Skipping dynamic events — not included in your plan.")
else:
    # call /v1/integrations/accounts/events/dynamic
    ...
```

Every example in this repo follows this pattern. If a feature isn't on your plan, the script prints a short note and exits cleanly instead of blowing up with a 403 traceback.
