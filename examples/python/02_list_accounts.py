"""List your affiliate accounts with their program, software, and network context.

Uses GET /v1/composites/accounts. This is the fastest way to answer
"what do I have?" as a new integrator.
"""
from _client import session, request_with_retry

s = session()

offset, limit = 0, 50
seen = 0
total = None

print(f"  {'ID':>6}  {'STATUS':<10}  {'ACCOUNT':<25}  {'PROGRAM':<30}  {'SOFTWARE':<15}  {'NETWORK':<15}")
print(f"  {'-' * 6}  {'-' * 10}  {'-' * 25}  {'-' * 30}  {'-' * 15}  {'-' * 15}")

while True:
    r = request_with_retry(
        s, "GET", "/v1/composites/accounts",
        params={"offset": offset, "limit": limit, "sortBy": "accountName"},
    )
    body = r.json()
    rows = body.get("data") or []
    if total is None:
        total = body.get("total", len(rows))
    if not rows:
        break

    for row in rows:
        net = (row.get("network") or {}).get("name") or "-"
        print(
            f"  {row.get('accountId', '-'):>6}  "
            f"{str(row.get('status') or '-'):<10}  "
            f"{(row.get('accountName') or '')[:25]:<25}  "
            f"{(row.get('affiliateProgramName') or '')[:30]:<30}  "
            f"{(row.get('softwareName') or '')[:15]:<15}  "
            f"{net[:15]:<15}"
        )
        seen += 1

    offset += len(rows)
    if len(rows) < limit or seen >= (total or 0):
        break

print()
print(f"Printed {seen} of {total} accounts.")
