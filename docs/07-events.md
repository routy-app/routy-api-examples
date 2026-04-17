# Events

Reports are *aggregated*. Events are *rows*. Use events when you need the raw signal — one row per event, with `date`, `eventType`, `value`, `currencyCode`, and identifiers you can join to your own data.

All event endpoints live under `/v1/integrations/accounts/events/*` and are **plan-gated**. Check `/v1/my/limits` first (see [04-plans-and-features.md](04-plans-and-features.md)).

## Two things that differ from the rest of the API

1. **Query parameters are PascalCase.** `AffiliateId`, `AccountId`, `EventTypes`, `FromDay`, `ToDay`, `Limit`, `Offset`, `CurrencyCode`. Not camelCase. Don't send `accountId` here — it will be ignored.
2. **Date filters are day-granular.** `FromDay` / `ToDay` take `YYYY-MM-DD`, not ISO timestamps. The server treats them as inclusive day boundaries.

## Decision table

| You want… | Endpoint | Model | Paging | Plan quota |
|-----------|----------|-------|--------|------------|
| One row per event, with click/tracker context | `GET /v1/integrations/accounts/events/dynamic` | `DynamicEvent` | **Cursor (`LastId`)** | `dynamic_events` |
| One row per tracker event | `GET /v1/integrations/accounts/events/trackers` | `TrackerEvent` | `Limit` + `Offset` | `events` + `affiliate-trackers` |
| Daily totals per account/event-type | `GET /v1/integrations/accounts/events/days` | `DayEvent` | `Limit` + `Offset` | `events` |
| Monthly totals per account/event-type | `GET /v1/integrations/accounts/events/months` | `MonthEvent` | `Limit` + `Offset` | `events` |

All four accept the same core filter vocabulary: `AffiliateId`, `AccountId`, `EventTypes`, `FromDay`, `ToDay`, `CurrencyCode`, `UpdatedAt`.

## `DynamicEvent` — the raw feed (cursor-paginated)

One row per recorded event with click attribution attached. The underlying table is **huge** — offset-based paging gets exponentially slower the deeper you scroll. Use the `LastId` cursor instead.

### Fields of note

| Field | Meaning |
|-------|---------|
| `id` | Monotonic row id. **Use this as the cursor.** |
| `date` | UTC timestamp of the event. |
| `eventType` | Numeric event code (click, conversion, install, etc.). |
| `value` | Monetary value (commissions) or count depending on event type. |
| `currencyCode` | ISO currency, if `value` is money. |
| `clickId` | The click this event attributes to. |
| `trackerId` / `accountTrackerId` / `tracker` | Which tracker caught the click. |
| `brandId` / `brand` | Which brand the event is against. |
| `countryCode` / `regionCode` | Geography, if resolvable. |
| `conversionTypeId` | For conversion events, which conversion type fired. |

### Cursor pagination with `LastId`

The recipe, in words:

1. First request: sort by `Id` descending, no `LastId`. The server returns the N newest rows.
2. Take the **smallest** `id` from that page — call it `last_id`.
3. Next request: same params, add `LastId=<last_id>`. The server returns rows with `id < LastId`.
4. Repeat until you get fewer than `Limit` rows back.

```
GET /v1/integrations/accounts/events/dynamic
    ?FromDay=2026-04-01&ToDay=2026-04-17
    &Limit=100
    &OrderBy.Column=Id&OrderBy.Dir=Descending
# → returns 100 rows, min(id) = 9876543

GET /v1/integrations/accounts/events/dynamic
    ?FromDay=2026-04-01&ToDay=2026-04-17
    &Limit=100
    &OrderBy.Column=Id&OrderBy.Dir=Descending
    &LastId=9876543
# → returns the next 100 older rows
```

Why not just `Offset`? Two reasons:

- **Performance.** `Offset=200000` forces the database to scan and discard 200,000 rows before returning yours. `LastId` turns that into an indexed seek.
- **Correctness under concurrent writes.** While you're paging, new events arrive. With offset, each page can include rows you already saw (shift). With `LastId`, the cursor is anchored to a stable id — you never see a row twice.

A runnable version is in `examples/python/05_dynamic_events.py` / `examples/curl/05_dynamic_events.sh`.

### When cursor isn't enough

For pulls spanning weeks or more, prefer the export variant: `POST /v1/integrations/accounts/events/dynamic/export`. You get back a single file instead of paging.

## `TrackerEvent`

Same idea as DynamicEvent, stripped of click-level identifiers and focused on the tracker itself. The table is smaller, so standard `Limit`/`Offset` paging works fine.

Export variant: `POST /v1/integrations/accounts/events/trackers/export`.

## `DayEvent` / `MonthEvent` — aggregates

These are the pre-rolled totals behind most dashboards. Row shape is tiny:

- `DayEvent`: `{ affiliateId, accountId, eventType, value, currencyCode, date, updatedAt }`
- `MonthEvent`: same, but `month` instead of `date` (`YYYY-MM`).

Use them when you want trend lines, not individual events. They're much cheaper than aggregating DynamicEvent on the client.

Paging: regular `Limit` + `Offset`. The row counts are small enough that cursors aren't needed.

`MonthEvent` export variant: `POST /v1/integrations/accounts/events/months/export`.

## eventType codes

`eventType` is a numeric code. The exact mapping is maintained server-side — the safest way to learn it is to pull a small window and inspect, or check the OpenAPI spec. A few common ones:

- `1` — click
- `2` — view
- `3` — conversion / registration
- `4` — deposit / purchase
- `5` — commission earned

If your integration cares about a specific event type, confirm the numeric code with support the first time — then pin it in a constant in your code.

## List vs pivot vs statistics

Each event model also exposes pivot and statistics endpoints (e.g. `/dynamic/pivot`, `/dynamic/statistics`). Quick guide:

- **List** (`/dynamic`, `/trackers`, ...) — raw rows. Use when you need to process individual events.
- **Pivot** (`.../pivot`) — already grouped by one or more dimensions. Use when you want counts per country per day without doing the group-by yourself.
- **Statistics** / **statistics/per-day** — summary counters. Use for KPI tiles.

For v1, the runnable examples cover list + export. Pivot/stats follow the same auth, casing, and param patterns — just different paths.
