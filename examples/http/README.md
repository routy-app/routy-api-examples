# `.http` examples

Interactive requests you can run from your IDE. One click per request, formatted JSON response in a side panel.

**For step-by-step setup — including which VS Code extension to install — see [../../docs/09-http-client.md](../../docs/09-http-client.md).**

## The 30-second version

**VS Code:**
1. Install the **REST Client** extension by *Huachao Mao* (`humao.rest-client`).
2. Add your token to VS Code User Settings under `rest-client.environmentVariables` (snippet in the full guide).
3. Open a `.http` file, click **prod** in the bottom-right status bar, hit **Send Request** above any `###` block.

**JetBrains (IntelliJ, WebStorm, PyCharm, Rider, ...):**
1. Nothing to install — the HTTP Client is built in.
2. `cp http-client.private.env.json.example http-client.private.env.json` and paste your token.
3. Open a `.http` file, pick **prod** from the top-right dropdown, click the ▶ next to a request.

## Files

| File | What it does |
|------|--------------|
| `01_auth_check.http` | Verify your token works; prints plan quotas. |
| `02_list_accounts.http` | Discover your accounts + programs. |
| `03_list_account_links.http` | Brand links with the attached tracker. |
| `04_account_daily_metrics.http` | Daily KPIs per account. |
| `05_dynamic_events.http` | Raw `DynamicEvent` rows — first page + cursor page. |
| `06_tracker_events.http` | `TrackerEvent` rows. |
| `07_month_events.http` | `MonthEvent` aggregates. |
| `08_export_clicks.http` | Async click export: POST → poll → download. |
| `09_export_page_views.http` | Async page-view export. |

## Chained requests

`05`, `08`, and `09` pass values from one response into the next request. The files use JetBrains' post-response script syntax (`> {% ... %}`) to auto-capture `{{lastId}}` and `{{jobId}}`.

VS Code REST Client has its own variable system — see [the full guide](../../docs/09-http-client.md#variables-in-vs-code-rest-client) for the REST Client reference syntax (`{{requestName.response.body.data.id}}`), which is just as automatic. Every request works on its own either way.

`http-client.private.env.json` is in `.gitignore` — your token stays local.
