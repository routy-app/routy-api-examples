# API Conventions

These rules hold across almost every Routy endpoint. Skim this once and the rest of the API stops surprising you.

## Base URL

```
https://platform.routy.app/api
```

All paths in these docs start with `/v1/...`, so the full URL is `https://platform.routy.app/api/v1/...`.

## Pagination

Offset-based, not page-based.

| Param | Meaning |
|-------|---------|
| `offset` | Number of records to skip. Default 0. |
| `limit` | Max records to return. Varies by endpoint; 25–100 is a safe default. |

A paginated response includes the rows plus a `total` count so you can loop until you've seen everything:

```json
{
  "data": [ ... ],
  "total": 347,
  "pageSize": 50
}
```

Do not loop with `limit=100000` to grab everything in one shot. It wastes bandwidth, eats rate limit, and some endpoints cap server-side anyway.

## Sorting

Two common flavors depending on the endpoint. Both show up in the generated spec:

- `sortBy=createdAt` + `sortDirection=desc`
- `sortBy=-createdAt` (prefix `-` for descending, `+` or nothing for ascending)

When in doubt, the combined `sortBy` + `sortDirection` pair works everywhere.

## Date filters

ISO-8601 UTC strings. Example:

```
from=2026-03-01T00:00:00Z&to=2026-03-31T23:59:59Z
```

If you pass a local timestamp, convert to UTC first. The server always interprets `from` / `to` as UTC.

## Array filters

Repeat the key:

```
?accountId=12&accountId=17&status=Enabled&status=New
```

Not comma-separated. `accountId=12,17` will fail on most endpoints.

## Currency conversion

Metric endpoints accept `convertToCurrency=USD` (or any ISO currency code) to normalize money fields.

## Response envelope

Most endpoints return:

```json
{
  "data": { ... } | [ ... ],
  "success": true,
  "message": null,
  "errors": null
}
```

List endpoints add `total`, `pageSize`, and sometimes `nextCursor`.

## Content type

All POST bodies are JSON: `Content-Type: application/json`. All responses are JSON unless you explicitly ask for something else (e.g. an export download URL resolves to a file).
