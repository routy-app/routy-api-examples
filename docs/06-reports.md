# Reports — aggregated metrics

Reports endpoints return pre-aggregated KPIs. If you want raw event rows, see [07-events.md](07-events.md). If you want CSV/JSON bulk exports, see [08-exports.md](08-exports.md).

## Decision table

| You want… | Endpoint |
|-----------|----------|
| KPIs per account per day (clicks / conversions / revenue) | `GET /v1/reports/account-daily-metrics` |
| Daily totals across all your accounts | `GET /v1/reports/days` |
| Raw click-event rows | `GET /v1/reports/events/clicks` |
| Raw conversion-event rows | `GET /v1/reports/events/conversions` |

## `GET /v1/reports/account-daily-metrics`

Most-requested endpoint for "give me my dashboard."

**Useful filters:**
- `accountId[]` — one or many.
- `trafficSourceId[]`
- `affiliateId[]`
- `from=2026-04-01T00:00:00Z&to=2026-04-30T23:59:59Z` (UTC)
- `convertToCurrency=USD`
- `offset`, `limit`, `sortBy`, `sortDirection` — standard paging.

**Example:**

```bash
curl -H 'Authorization: ApiKey $TOKEN' \
  'https://platform.routy.app/api/v1/reports/account-daily-metrics?from=2026-04-01T00:00:00Z&to=2026-04-30T23:59:59Z&convertToCurrency=USD&limit=100'
```

A row represents one (account, day) pair. Loop with `offset`/`limit` until `data.length < limit` or you've pulled `total` rows.

## `GET /v1/reports/days`

Same idea, aggregated across accounts. Smaller payload when you don't care about the per-account split.

## Date-range sanity

- `from` / `to` are UTC. If your business day is in CET, convert before sending — the server won't.
- A request with `from` > `to` returns empty, not an error. Double-check ordering.
- Ranges longer than ~90 days can be slow. For multi-month pulls, consider an export (see [08-exports.md](08-exports.md)).

## Currency

If your accounts report in different currencies, pass `convertToCurrency=USD` (or any ISO-4217 code). Conversions use the server's latest exchange rates.

## Pagination worked example

See `examples/python/04_account_daily_metrics.py` for a runnable version. The shape is:

```python
offset, limit = 0, 100
while True:
    r = request_with_retry(s, "GET", "/v1/reports/account-daily-metrics",
                           params={"from": f, "to": t, "offset": offset, "limit": limit})
    rows = r.json().get("data", [])
    if not rows:
        break
    for row in rows:
        process(row)
    offset += len(rows)
    if len(rows) < limit:
        break
```
