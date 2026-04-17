# routy-api-examples

Official examples and cheat sheet for the [Routy](https://routy.app) API — runnable Python scripts, curl commands, and `.http` files for authentication, reports, events, and bulk exports. Copy, paste, run.

Not a replacement for the OpenAPI spec, just the fastest path to "I've seen this work."

**About Routy** — Routy is an affiliate-tracking and analytics platform for publishers, networks, and media buyers. We integrate with the major affiliate software (Cellxpert, Income Access, HitPath, Everflow, and more) so you can pull clicks, conversions, and commission data from every partner through one API. Learn more at [routy.app](https://routy.app).

## Quickstart

```bash
git clone https://github.com/<ORG>/routy-api-examples.git
cd routy-api-examples
cp .env.example .env           # paste your API token
pip install -r requirements.txt
python examples/python/01_auth_check.py
```

If step 4 prints your plan quotas, your token is good and you're ready to try everything else.

## Get an API token

Log in at [platform.routy.app](https://platform.routy.app), click your avatar → **API Tokens** → **Generate**. Copy the token once — it's not shown again. See `docs/01-authentication.md` for detail.

## What's in here

| Flow | Doc | Python | Curl | .http |
|------|-----|--------|------|-------|
| Token sanity check + plan features | [01-authentication](docs/01-authentication.md), [04-plans-and-features](docs/04-plans-and-features.md) | [01_auth_check.py](examples/python/01_auth_check.py) | [01_auth_check.sh](examples/curl/01_auth_check.sh) | [01_auth_check.http](examples/http/01_auth_check.http) |
| Discover your accounts and programs | [05-discovery-composites](docs/05-discovery-composites.md) | [02_list_accounts.py](examples/python/02_list_accounts.py) | [02_list_accounts.sh](examples/curl/02_list_accounts.sh) | [02_list_accounts.http](examples/http/02_list_accounts.http) |
| Your account links + the tracker attached | [05-discovery-composites](docs/05-discovery-composites.md) | [03_list_account_links.py](examples/python/03_list_account_links.py) | [03_list_account_links.sh](examples/curl/03_list_account_links.sh) | [03_list_account_links.http](examples/http/03_list_account_links.http) |
| Daily metrics per account | [06-reports](docs/06-reports.md) | [04_account_daily_metrics.py](examples/python/04_account_daily_metrics.py) | [04_account_daily_metrics.sh](examples/curl/04_account_daily_metrics.sh) | [04_account_daily_metrics.http](examples/http/04_account_daily_metrics.http) |
| Dynamic events (raw event rows) | [07-events](docs/07-events.md) | [05_dynamic_events.py](examples/python/05_dynamic_events.py) | [05_dynamic_events.sh](examples/curl/05_dynamic_events.sh) | [05_dynamic_events.http](examples/http/05_dynamic_events.http) |
| Tracker events | [07-events](docs/07-events.md) | [06_tracker_events.py](examples/python/06_tracker_events.py) | [06_tracker_events.sh](examples/curl/06_tracker_events.sh) | [06_tracker_events.http](examples/http/06_tracker_events.http) |
| Month-aggregated events | [07-events](docs/07-events.md) | [07_month_events.py](examples/python/07_month_events.py) | [07_month_events.sh](examples/curl/07_month_events.sh) | [07_month_events.http](examples/http/07_month_events.http) |
| Export click history (async) | [08-exports](docs/08-exports.md) | [08_export_clicks.py](examples/python/08_export_clicks.py) | [08_export_clicks.sh](examples/curl/08_export_clicks.sh) | [08_export_clicks.http](examples/http/08_export_clicks.http) |
| Export page-view history (async) | [08-exports](docs/08-exports.md) | [09_export_page_views.py](examples/python/09_export_page_views.py) | [09_export_page_views.sh](examples/curl/09_export_page_views.sh) | [09_export_page_views.http](examples/http/09_export_page_views.http) |

**Which one should I use?**

- **`.http`** — best for poking around inside your IDE (JetBrains built-in, or VS Code + REST Client extension). See [docs/09-http-client.md](docs/09-http-client.md) for step-by-step setup including which VS Code extension to install.
- **Python** — best for copying into your real integration. Includes rate-limit-aware retry and plan-quota gating.
- **Curl** — best for CI, quick shell automation, or pasting into support tickets.

## Read this before anything else

- **[Conventions](docs/02-conventions.md)** — pagination, sorting, date filters, array parameters. Shared across every endpoint.
- **[Rate limits](docs/03-rate-limits.md)** — 429 handling and the `Retry-After` header. The Python helper handles this for you.
- **[Plans & features](docs/04-plans-and-features.md)** — some endpoints are only available on certain plans. Check `/v1/my/limits` before assuming a feature works.
- **[Running `.http` files from your IDE](docs/09-http-client.md)** — VS Code / JetBrains setup, including which extension to install.

## Base URL

```
https://platform.routy.app/api
```

Override with `ROUTY_API_BASE_URL` in `.env` for staging.

## Learn more about Routy

- **Marketing site** — [routy.app](https://routy.app)
- **Platform login / sign-up** — [platform.routy.app](https://platform.routy.app)
- **Product docs** — [docs.routy.app](https://platform.routy.app/docs)
- **Get in touch** — [routy.app/contact](https://routy.app/contact)

Don't have an account yet? Start a free trial at [routy.app](https://routy.app) — you'll be able to generate an API token from the dashboard and run these examples within a few minutes.

## Contributing

Spotted a gap, broken example, or endpoint we should cover? Open an issue or send a PR — we review them weekly. See something that surprised you in our API? Tell us; the goal of this repo is to pre-empt exactly those surprises.

## License

MIT. Use the code however you want, including in production integrations.
