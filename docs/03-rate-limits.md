# Rate Limits

The API enforces request-rate ceilings. Hit the ceiling and you get `429 Too Many Requests`. Your code should expect this and back off.

## Your limits

Rate limits are tied to your subscription plan. Read them from `GET /v1/my/limits` — do not hardcode numbers, they change per plan and over time.

The response includes a `RateLimitInfo` block with three ceilings:

```json
{
  "rateLimit": {
    "requestsPerMinute": 600,
    "requestsPerHour": 20000,
    "requestsPerDay": 200000
  }
}
```

Whichever ceiling you trip first triggers the 429.

## Handling 429

The response includes a `Retry-After` header, in seconds. Respect it.

```
HTTP/1.1 429 Too Many Requests
Retry-After: 12
```

Minimum correct handling: sleep `Retry-After` seconds, then retry. If `Retry-After` is missing, fall back to exponential backoff (1s, 2s, 4s, 8s...) with a ceiling of ~60s.

## Python recipe

Already wired into `examples/python/_client.py` as `request_with_retry`. Every example script uses it.

```python
def request_with_retry(s, method, path, max_retries=5, **kw):
    for attempt in range(max_retries):
        r = s.request(method, f"{BASE_URL}{path}", **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        wait = int(r.headers.get("Retry-After", min(2 ** attempt, 60)))
        time.sleep(wait)
    r.raise_for_status()
```

## Rules of thumb

- **Never** poll exports every 100ms. 3–5 seconds is plenty. Use `callbackUrl` in production (see [08-exports.md](08-exports.md)).
- **Serialize** long paginated pulls. Don't fan out 50 concurrent pages of the same endpoint.
- **Cache** account/program/brand lookups client-side — they don't change minute-to-minute.
- If you need high-throughput event ingestion, use the export endpoints, not the list endpoints in a tight loop.

## Common mistakes

| Symptom | Cause |
|---------|-------|
| Sudden 429 wave at the top of every hour | A cron job firing at `:00` with no jitter. Add a random 0–60s offset. |
| 429 only from production, never from local | Another process on the same token. Generate a separate token per environment. |
| Backoff loop never exits | `max_retries` too low for the burst — raise it, or slow the caller. |
