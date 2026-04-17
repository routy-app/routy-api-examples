"""List brand links with their attached tracker.

Uses GET /v1/composites/accounts/links. The 'accountTracker' field tells you
which tracker value to feed into your tracking URL so clicks are attributed
correctly.
"""
from _client import session, request_with_retry

s = session()

r = request_with_retry(
    s, "GET", "/v1/composites/accounts/links",
    params={"offset": 0, "limit": 25, "sortBy": "-createdAt"},
)
body = r.json()
rows = body.get("data") or []
total = body.get("total", len(rows))

if not rows:
    print("No brand links found on this account.")
else:
    for row in rows:
        account_name = (row.get("account") or {}).get("name") or "-"
        tracker = row.get("accountTracker") or {}
        tracker_desc = (
            f"{tracker.get('friendlyName') or tracker.get('name') or '-'}={tracker.get('value') or '-'}"
            if tracker
            else "(no tracker attached)"
        )
        print(f"link id={row.get('id')}  [{row.get('statusId', '-')}]  {row.get('name', '-')}")
        print(f"  brand:    {row.get('brandName', '-')}  (id={row.get('brandId')})")
        print(f"  account:  {account_name}")
        print(f"  url:      {row.get('url', '-')}")
        print(f"  tracker:  {tracker_desc}")
        print()

print(f"Printed {len(rows)} of {total} links.")
