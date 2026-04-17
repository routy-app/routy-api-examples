"""Pull MonthEvent aggregates for the last 6 months.

Plan-gated — requires 'events' quota. Use this instead of aggregating
DynamicEvent client-side when you want month-over-month trend lines.
"""
from datetime import date, timedelta

from _client import session, request_with_retry, fetch_my_limits, skip_if_not

s = session()
limits = fetch_my_limits(s)
if skip_if_not(limits, "events", "month events"):
    raise SystemExit(0)

to_day = date.today()
from_day = to_day - timedelta(days=180)

r = request_with_retry(
    s, "GET", "/v1/integrations/accounts/events/months",
    params={
        "FromDay": from_day.isoformat(),   # YYYY-MM-DD
        "ToDay": to_day.isoformat(),
        "Offset": 0,
        "Limit": 200,
    },
)
body = r.json()
rows = body.get("data") or []

print(f"Showing {len(rows)} MonthEvent rows ({from_day} .. {to_day})")
print()
print(f"  {'MONTH':<10}  {'ACCOUNT':>8}  {'TYPE':>6}  {'VALUE':>14}  {'CCY':<4}")
print(f"  {'-' * 10}  {'-' * 8}  {'-' * 6}  {'-' * 14}  {'-' * 4}")
for row in rows:
    print(
        f"  {(row.get('month') or '')[:10]:<10}  "
        f"{row.get('accountId', '-'):>8}  "
        f"{row.get('eventType', '-'):>6}  "
        f"{row.get('value', 0):>14}  "
        f"{(row.get('currencyCode') or '-'):<4}"
    )
