"""Pull raw DynamicEvent rows for the last 7 days using cursor pagination.

The dynamic-events table is huge. Offset/Limit degrades badly past the first
few pages, so the API exposes a `LastId` cursor. Sort by Id descending, remember
the smallest Id in each page, and pass it as `LastId` to fetch the next page.

Plan-gated — requires the 'dynamic_events' quota.
"""
from datetime import date, timedelta

from _client import session, request_with_retry, fetch_my_limits, skip_if_not

s = session()
limits = fetch_my_limits(s)
if skip_if_not(limits, "dynamic_events", "dynamic events"):
    raise SystemExit(0)

to_day = date.today()
from_day = to_day - timedelta(days=7)

PAGE_SIZE = 100
MAX_PAGES = 5  # safety cap for this demo — remove for a real pull

base_params = {
    "FromDay": from_day.isoformat(),      # YYYY-MM-DD — events endpoints use day granularity
    "ToDay": to_day.isoformat(),
    "Limit": PAGE_SIZE,
    "OrderBy.Column": "Id",
    "OrderBy.Dir": "Descending",          # newest first, required for cursor paging
}

last_id = None
total_pulled = 0
page_num = 0

print(f"Pulling DynamicEvent rows from {from_day} to {to_day}, {PAGE_SIZE} per page")
print()

while page_num < MAX_PAGES:
    page_num += 1
    params = dict(base_params)
    if last_id is not None:
        params["LastId"] = last_id  # server returns rows with Id < LastId

    r = request_with_retry(
        s, "GET", "/v1/integrations/accounts/events/dynamic", params=params,
    )
    rows = (r.json().get("data") or [])

    if not rows:
        print(f"  page {page_num}: empty, done.")
        break

    for row in rows[:5]:
        print(
            f"  id={row.get('id')}  {row.get('date', '-')[:19]}  "
            f"type={row.get('eventType', '-')}  "
            f"acct={row.get('accountId', '-')}  "
            f"value={row.get('value', '-')} {row.get('currencyCode') or ''}  "
            f"click={row.get('clickId') or '-'}  "
            f"tracker={row.get('tracker') or '-'}"
        )
    if len(rows) > 5:
        print(f"  ... plus {len(rows) - 5} more rows on this page")

    total_pulled += len(rows)

    # Advance the cursor: the smallest Id on this page (rows are sorted desc).
    last_id = min((row["id"] for row in rows if row.get("id") is not None), default=None)
    if last_id is None:
        print("  no rows carried an 'id' — cannot advance cursor.")
        break
    if len(rows) < PAGE_SIZE:
        print(f"  page {page_num}: got {len(rows)} < {PAGE_SIZE} — last page.")
        break

    print(f"  page {page_num}: {len(rows)} rows, next cursor LastId={last_id}")

print()
print(f"Pulled {total_pulled} rows across {page_num} page(s).")
print("Bump MAX_PAGES or remove it for a full pull. For very large ranges prefer")
print("POST /v1/integrations/accounts/events/dynamic/export (see docs/08-exports.md).")
