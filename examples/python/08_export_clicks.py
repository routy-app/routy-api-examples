"""Export the last 7 days of clicks as CSV, polling for completion.

Flow:
  1. POST /v1/clicks/export     -> returns { id, status: 'Queued' }
  2. GET  /v1/exports/{id}      -> poll until status is terminal
  3. GET  /v1/exports/{id}/download -> get the signed download URL

In production, set callbackUrl in the request body and skip polling.
"""
import time
from datetime import datetime, timedelta, timezone

from _client import session, request_with_retry, fetch_my_limits, skip_if_not

s = session()
limits = fetch_my_limits(s)
if skip_if_not(limits, "clicks", "click export"):
    raise SystemExit(0)

to_dt = datetime.now(timezone.utc).replace(microsecond=0)
from_dt = to_dt - timedelta(days=7)

body = {
    "from": from_dt.isoformat().replace("+00:00", "Z"),
    "to": to_dt.isoformat().replace("+00:00", "Z"),
    "format": "csv",
}

print(f"Submitting click export for {body['from']} .. {body['to']} ...")
job = request_with_retry(s, "POST", "/v1/clicks/export", json=body).json()
job = job.get("data") or job
job_id = job["id"]
print(f"  job id: {job_id}  (initial status: {job.get('status')})")

terminal = {"Completed", "Failed", "Cancelled"}
poll_every_s = 3
waited = 0
while True:
    status_body = request_with_retry(s, "GET", f"/v1/exports/{job_id}").json()
    status = (status_body.get("data") or status_body)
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

dl = request_with_retry(s, "GET", f"/v1/exports/{job_id}/download").json()
dl = dl.get("data") or dl
print()
print(f"Download URL: {dl.get('downloadUri') or dl.get('url') or '(inspect response)'}")
print("Fetch that URL to get the CSV.")
