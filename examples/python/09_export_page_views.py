"""Export the last 7 days of page views as CSV, polling for completion.

Requires affiliateId. The script picks the first affiliate visible from
/v1/composites/accounts if you don't set AFFILIATE_ID in your env.
"""
import os
import time
from datetime import datetime, timedelta, timezone

from _client import session, request_with_retry, fetch_my_limits, skip_if_not

s = session()
limits = fetch_my_limits(s)
if skip_if_not(limits, "view-session", "page-view export"):
    raise SystemExit(0)

affiliate_id = os.environ.get("AFFILIATE_ID")
if not affiliate_id:
    r = request_with_retry(s, "GET", "/v1/composites/accounts", params={"limit": 1})
    rows = (r.json().get("data") or [])
    if not rows:
        raise SystemExit("No accounts visible on this token — cannot pick an affiliateId.")
    affiliate_id = rows[0].get("affiliateId")
    print(f"Using affiliateId={affiliate_id} (from first visible account). Override with AFFILIATE_ID=... in env.")

to_dt = datetime.now(timezone.utc).replace(microsecond=0)
from_dt = to_dt - timedelta(days=7)

body = {
    "affiliateId": int(affiliate_id),
    "from": from_dt.isoformat().replace("+00:00", "Z"),
    "to": to_dt.isoformat().replace("+00:00", "Z"),
    "format": "csv",
}

print(f"Submitting page-view export for affiliateId={body['affiliateId']}, {body['from']} .. {body['to']}")
job = request_with_retry(s, "POST", "/v1/page-views/export", json=body).json()
job = job.get("data") or job
job_id = job["id"]
print(f"  job id: {job_id}  (initial status: {job.get('status')})")

terminal = {"Completed", "Failed", "Cancelled"}
poll_every_s = 3
waited = 0
while True:
    status = (request_with_retry(s, "GET", f"/v1/exports/{job_id}").json().get("data") or {})
    state = status.get("status")
    print(f"  status after {waited}s: {state}")
    if state in terminal:
        break
    time.sleep(poll_every_s)
    waited += poll_every_s
    if waited > 600:
        raise SystemExit("Timed out waiting 10 minutes for export to finish.")

if state != "Completed":
    raise SystemExit(f"Export ended as {state}.")

dl = (request_with_retry(s, "GET", f"/v1/exports/{job_id}/download").json().get("data") or {})
print()
print(f"Download URL: {dl.get('downloadUri') or dl.get('url') or '(inspect response)'}")
