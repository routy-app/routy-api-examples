# Discovery — the Composites endpoints

Start here. The Composites endpoints are the fastest way for a new integration to answer "what do I have?" Their responses bundle related entities — program, software, network, commission plan, tracker — so you don't need four calls to render one row.

## Two endpoints you'll use the most

### 1. `GET /v1/composites/accounts`

List your affiliate accounts with their program, software, network, and commission plan in one shot.

```bash
curl -H 'Authorization: ApiKey $TOKEN' \
  'https://platform.routy.app/api/v1/composites/accounts?limit=25'
```

Response rows are `AffiliateAccountComposite`:

```json
{
  "accountId": 1234,
  "accountName": "my-casino-account",
  "affiliateId": 87,
  "affiliateName": "Acme Affiliates",
  "affiliateProgramId": 55,
  "affiliateProgramName": "ShinyPearl Partners",
  "affiliateProgramUrl": "https://shinypearl.partners",
  "softwareId": 3,
  "softwareName": "Cellxpert",
  "status": "Active",
  "currencyCode": "EUR",
  "network": { "id": 9, "name": "DirectIntegration" },
  "lastIntegrationCode": 200,
  "lastIntegrationDate": "2026-04-16T08:12:00Z",
  "nextIntegrationDate": "2026-04-17T08:12:00Z",
  "defaultCommissionPlan": { "id": 42, "name": "RevShare 30%" },
  "brands": [10, 11],
  "createdAt": "2025-11-03T14:22:00Z"
}
```

Filters you'll actually use:
- `accountId=12&accountId=17` — pick specific accounts.
- `affiliateProgramId=55` — all accounts on one program.
- `status=Active` — filter by status.
- `term=casino` — fuzzy search on account name.
- `offset`, `limit`, `sortBy` — standard paging.

For long filter sets (e.g. 500 account ids), prefer `POST /v1/composites/accounts/search` with the filters in the body.

### 2. `GET /v1/composites/accounts/links`

Your brand links, with the **tracker** attached. This is the endpoint that answers "what's my tracking URL for link 1234, and what tracker value should I use?"

```bash
curl -H 'Authorization: ApiKey $TOKEN' \
  'https://platform.routy.app/api/v1/composites/accounts/links?limit=25'
```

Response rows are `AffiliateAccountLinkComposite`:

```json
{
  "id": 9001,
  "name": "IT - desktop landing",
  "statusId": "Active",
  "brandId": 10,
  "brandName": "ShinyPearl IT",
  "account": { "id": 1234, "name": "my-casino-account" },
  "url": "https://go.routy.app/abcd1234",
  "type": "Cloaked",
  "commissionPlan": { "id": 42, "name": "RevShare 30%" },
  "networkOffer": { "id": 777, "name": "ShinyPearl IT CPA" },
  "accountTracker": {
    "id": 5123,
    "accountId": 1234,
    "friendlyName": "google-ads-IT",
    "name": "utm_source",
    "value": "gads_it_2026q2",
    "trafficSourceId": 3,
    "brandId": 10,
    "countryCode": "IT",
    "commissionPlanId": 42
  },
  "createdAt": "2026-02-14T10:00:00Z"
}
```

The important part is `accountTracker`. That `value` is what you append to your tracking URL so the click is attributed correctly. If `accountTracker` is null on a link, no tracker is attached — that link still works but events against it won't be segmented by your tracker.

## When to use `POST .../search` instead of `GET`

- You have more than ~30 account/program ids to filter by. URL length limits bite fast.
- You want to persist a complex filter set in your own UI.

The response shape is identical.

## What's NOT on these endpoints

- Day-by-day metrics → see [06-reports.md](06-reports.md).
- Raw click/conversion rows → see [07-events.md](07-events.md).
- Creating accounts, programs, or links → v2 of this guide.
