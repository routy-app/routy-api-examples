"""Token sanity check. Fetches /v1/my/limits and prints your plan's quotas.

If this script prints a table of quotas, your API token is working.
"""
from _client import session, fetch_my_limits

s = session()
payload = fetch_my_limits(s)
quotas = payload.get("data", {}).get("quotas") or payload.get("quotas", [])

print(f"Token OK. Your plan includes {len(quotas)} quota entries:")
print()
print(f"  {'QUOTA':<35}  {'LIMIT':>12}  {'USED':>12}")
print(f"  {'-' * 35}  {'-' * 12}  {'-' * 12}")
for q in sorted(quotas, key=lambda x: x.get("name", "")):
    name = q.get("name") or "?"
    limit = q.get("limit")
    used = q.get("used")
    limit_s = f"{limit:,}" if isinstance(limit, (int, float)) else "-"
    used_s = f"{used:,}" if isinstance(used, (int, float)) else "-"
    print(f"  {name:<35}  {limit_s:>12}  {used_s:>12}")

rate = payload.get("data", {}).get("rateLimit") or payload.get("rateLimit")
if rate:
    print()
    print("Rate limits:")
    for k, v in rate.items():
        print(f"  {k}: {v}")
