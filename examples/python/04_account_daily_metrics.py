"""Pull daily KPIs per account for the last 30 days.

Uses GET /v1/reports/account-daily-metrics with from/to filters in UTC.
Paginates with offset/limit until no more rows come back.
"""
from datetime import datetime, timedelta, timezone

from _client import session, request_with_retry

s = session()

to_dt = datetime.now(timezone.utc).replace(microsecond=0)
from_dt = to_dt - timedelta(days=30)

params_base = {
    "from": from_dt.isoformat().replace("+00:00", "Z"),
    "to": to_dt.isoformat().replace("+00:00", "Z"),
    "convertToCurrency": "USD",
    "sortBy": "date",
}

offset, limit = 0, 100
printed = 0
print(f"Daily metrics from {params_base['from']} to {params_base['to']} (converted to USD)")
print()
print(f"  {'DATE':<12}  {'ACCOUNT':>8}  {'CLICKS':>8}  {'CONVERSIONS':>12}  {'REVENUE':>12}")
print(f"  {'-' * 12}  {'-' * 8}  {'-' * 8}  {'-' * 12}  {'-' * 12}")

while True:
    r = request_with_retry(
        s, "GET", "/v1/reports/account-daily-metrics",
        params={**params_base, "offset": offset, "limit": limit},
    )
    body = r.json()
    rows = body.get("data") or []
    if not rows:
        break
    for row in rows:
        date = (row.get("date") or "")[:10]
        clicks = row.get("clicks") or row.get("totalClicks") or 0
        conversions = row.get("conversions") or row.get("totalConversions") or 0
        revenue = row.get("revenue") or row.get("totalRevenue") or 0
        print(
            f"  {date:<12}  {row.get('accountId', '-'):>8}  {clicks:>8}  {conversions:>12}  {revenue:>12}"
        )
        printed += 1
    offset += len(rows)
    if len(rows) < limit:
        break

print()
print(f"Printed {printed} rows.")
