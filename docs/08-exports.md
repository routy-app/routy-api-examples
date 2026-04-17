# Exports — async bulk data

Exports are the right tool when a list endpoint would return too many rows to paginate comfortably. You submit a job, wait, download.

Two ways to wait. **Use the webhook pattern in production.**

## Endpoints

| Action | HTTP | Path |
|--------|------|------|
| Start a click-history export | `POST` | `/v1/clicks/export` |
| Start a page-view export | `POST` | `/v1/page-views/export` |
| Start a dynamic-events export | `POST` | `/v1/integrations/accounts/events/dynamic/export` |
| Start a tracker-events export | `POST` | `/v1/integrations/accounts/events/trackers/export` |
| Start a month-events export | `POST` | `/v1/integrations/accounts/events/months/export` |
| Check job status | `GET` | `/v1/exports/{id}` |
| Download completed job | `GET` | `/v1/exports/{id}/download` |
| Cancel a running job | `GET` | `/v1/exports/{id}/cancel` |
| List your recent jobs | `GET` | `/v1/exports` |

Every `POST .../export` returns a job with an `id` in its response body. That id is what you poll and download against.

## Job status values

- `Queued` — accepted, not started yet.
- `InProgress` — running.
- `Completed` — download is ready.
- `Failed` — something went wrong server-side. Inspect the job for the error.
- `Cancelled` — you or someone on your team cancelled it.

## Request bodies

### `ExportClicksRequest` (`POST /v1/clicks/export`)

```json
{
  "from": "2026-04-01T00:00:00Z",
  "to": "2026-04-30T23:59:59Z",
  "callbackUrl": "https://your-app.example.com/webhooks/routy-export",
  "format": "csv"
}
```

- `from` / `to` — required, ISO UTC.
- `format` — `"csv"` or `"json"`. Default is CSV.
- `callbackUrl` — optional. If set, Routy will POST to this URL when the job finishes. You can skip polling entirely.

### `ExportPageViewsRequest` (`POST /v1/page-views/export`)

```json
{
  "affiliateId": 87,
  "from": "2026-04-01T00:00:00Z",
  "to": "2026-04-30T23:59:59Z",
  "trafficSourceId": 3,
  "callbackUrl": "https://your-app.example.com/webhooks/routy-export",
  "format": "csv"
}
```

Same shape, plus `affiliateId` (required) and `trafficSourceId` (optional).

## Pull pattern (polling)

For local scripts, one-off pulls, or when you can't expose a webhook endpoint.

```python
s = session()
job = request_with_retry(s, "POST", "/v1/clicks/export", json={
    "from": "2026-04-01T00:00:00Z",
    "to":   "2026-04-30T23:59:59Z",
    "format": "csv",
}).json()["data"]

job_id = job["id"]
while True:
    status = request_with_retry(s, "GET", f"/v1/exports/{job_id}").json()["data"]
    if status["status"] in ("Completed", "Failed", "Cancelled"):
        break
    time.sleep(3)

if status["status"] != "Completed":
    raise RuntimeError(f"Export {job_id} ended as {status['status']}")

dl = request_with_retry(s, "GET", f"/v1/exports/{job_id}/download").json()["data"]
download_url = dl["downloadUri"]
```

Poll every 3–5 seconds. Don't poll every 100ms — you'll hit the rate limit before the job even starts.

## Push pattern (callbackUrl) — preferred in production

Set `callbackUrl` on the `POST` request. Routy will POST to that URL when the job reaches `Completed` or `Failed`. Your handler then calls `GET /v1/exports/{id}/download` and grabs the URL.

Upsides:
- No polling, no wasted requests, no rate-limit pressure.
- You scale naturally: 100 concurrent exports don't mean 100 polling loops.

Downsides:
- You need an HTTPS endpoint reachable from Routy.
- You're responsible for idempotency — Routy may retry the webhook.

If you're integrating against a warehouse or a cron system, webhook + a durable queue is the cleanest shape.

## Cancelling

A queued or in-progress job can be cancelled via `GET /v1/exports/{id}/cancel`. The job transitions to `Cancelled` and no download is produced. Completed jobs cannot be cancelled.
