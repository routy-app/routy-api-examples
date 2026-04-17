"""Pull TrackerEvent rows — one per tracker hit, without per-click identifiers.

Unlike /events/dynamic, the tracker-events table is small enough that standard
offset/limit paging is fine.

Plan-gated — requires both 'events' and 'affiliate-trackers' quotas.
"""
from datetime import date, timedelta

from _client import session, request_with_retry, fetch_my_limits, skip_if_not

s = session()
limits = fetch_my_limits(s)
if skip_if_not(limits, "events", "tracker events") or skip_if_not(
    limits, "affiliate-trackers", "tracker events"
):
    raise SystemExit(0)

to_day = date.today()
from_day = to_day - timedelta(days=7)

r = request_with_retry(
    s, "GET", "/v1/integrations/accounts/events/trackers",
    params={
        "FromDay": from_day.isoformat(),   # YYYY-MM-DD
        "ToDay": to_day.isoformat(),
        "Offset": 0,
        "Limit": 50,
    },
)
body = r.json()
rows = body.get("data") or []
total = body.get("total", len(rows))

print(f"Showing {len(rows)} of {total} TrackerEvent rows ({from_day} .. {to_day})")
print()
for row in rows[:20]:
    print(
        f"  {row.get('date', '-')[:19]}  "
        f"type={row.get('eventType', '-')}  "
        f"acct={row.get('accountId', '-')}  "
        f"tracker={row.get('tracker') or '-'} (id={row.get('accountTrackerId') or '-'})  "
        f"brand={row.get('brand') or '-'}  "
        f"value={row.get('value', '-')} {row.get('currencyCode') or ''}"
    )
