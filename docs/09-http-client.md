# Running the `.http` examples from your IDE

The `.http` files in [examples/http/](../examples/http/) are interactive request files. You open them in your IDE, click a "run" button next to each request, and the response shows up in a panel beside the file.

Two tools are supported out of the box:

- **VS Code** — needs the [REST Client](https://marketplace.visualstudio.com/items?itemName=humao.rest-client) extension.
- **JetBrains IDEs** — built-in HTTP Client, no extension. Works in IntelliJ IDEA, WebStorm, PyCharm, Rider, GoLand, RubyMine (Ultimate or Community 2019+).

Pick one, follow its setup section, then jump to [Running your first request](#running-your-first-request).

---

## VS Code setup

### 1. Install the REST Client extension

- Extension name: **REST Client**
- Publisher: **Huachao Mao** (`humao.rest-client`)
- [Marketplace link](https://marketplace.visualstudio.com/items?itemName=humao.rest-client)

Open VS Code → **Extensions** (Cmd+Shift+X / Ctrl+Shift+X) → search `REST Client` → pick the one by **Huachao Mao** (5M+ installs) → **Install**.

Other "HTTP client" or "REST" extensions exist — this is the one that reads plain `.http` files like ours. Don't install Thunder Client or Postman for this.

### 2. Add your environment to User Settings

REST Client reads variables from VS Code's settings. The cleanest place is your **User Settings** — that keeps your token private to your machine and out of the repo.

- Open settings JSON: Cmd+Shift+P / Ctrl+Shift+P → `Preferences: Open User Settings (JSON)`.
- Add this block (or merge it into an existing `rest-client.environmentVariables`):

```json
{
  "rest-client.environmentVariables": {
    "$shared": {
      "baseUrl": "https://platform.routy.app/api"
    },
    "prod": {
      "token": "PASTE_YOUR_TOKEN_HERE"
    },
    "staging": {
      "token": "PASTE_YOUR_STAGING_TOKEN_HERE"
    }
  }
}
```

Save. Your token lives in User Settings, not in the repo.

### 3. Pick the `prod` environment

- Open any `.http` file in `examples/http/`.
- Bottom-right of the VS Code window: click **No Environment** (or the name of a previously selected one).
- Pick **prod**.

You're set.

### Variables in VS Code REST Client

Variables work fine — the syntax is just different from JetBrains.

**Three kinds of variables:**

1. **Environment variables** — from User Settings (`baseUrl`, `token`). You already set these up above. Reference as `{{baseUrl}}` / `{{token}}`.
2. **File-level variables** — declared at the top of a `.http` file with `@name = value`. Reference as `{{name}}`. Useful for a value you paste in once and reuse across several requests in the same file.
3. **Response references** — name a request with `# @name login`, then reference any field of its response in a later request: `{{login.response.body.data.id}}`, `{{login.response.headers.Location}}`, etc.

Our chained files (`05_dynamic_events.http`, `08_export_clicks.http`, `09_export_page_views.http`) are written using JetBrains' **post-response script** syntax (`> {% client.global.set(...) %}`), which lets JetBrains auto-capture values and auto-advance the cursor. That specific syntax is JetBrains-only.

VS Code REST Client users have two equivalent options:

**Option A — paste into a file variable.** Add this at the top of the file once, paste the value from the previous response, run the next request:

```
@jobId = 7c0d4b3e-...

###
GET {{baseUrl}}/v1/exports/{{jobId}}
Authorization: ApiKey {{token}}
```

**Option B — response reference (no paste).** Name the first request and reference its response directly:

```
# @name submitExport
POST {{baseUrl}}/v1/clicks/export
Authorization: ApiKey {{token}}
Content-Type: application/json

{ "from": "...", "to": "...", "format": "csv" }

###
GET {{baseUrl}}/v1/exports/{{submitExport.response.body.data.id}}
Authorization: ApiKey {{token}}
```

Option B is as auto as JetBrains' post-response scripts for this kind of chaining — it just uses a different syntax.

For the cursor-paginated file (`05`), computing `min(id)` across rows needs the JS block and is JetBrains-only. VS Code users: look at the response, copy the smallest `id`, paste into `@lastId = ...` at the top of the file, run the next request.

---

## JetBrains setup (IntelliJ, WebStorm, PyCharm, Rider, ...)

### 1. Nothing to install

The HTTP Client is built in. If you're on a 2019+ build of any JetBrains IDE, you have it. (On Community editions it's been included since 2022.)

### 2. Create your private env file

```bash
cd examples/http
cp http-client.private.env.json.example http-client.private.env.json
```

Open `http-client.private.env.json` and paste your token into the `prod` (and optionally `staging`) block. This file is already in `.gitignore` — it stays on your machine.

### 3. Open any `.http` file

The IDE auto-detects the env files in the same folder. Pick the environment from the dropdown at the top-right of the editor pane.

---

## Running your first request

With either tool:

1. Open `examples/http/01_auth_check.http`.
2. You'll see a section that starts with `### Token sanity check + plan quotas` and a `GET` line underneath.
3. Click the run gutter icon (a little ▶ or link labelled **Send Request**) next to that section.
4. The response appears in a side panel. If it's a 200 with a `quotas` array, you're good.

Every `.http` file in this repo follows the same shape: `### <human-readable title>`, then a request, then (sometimes) a capture block or a comment explaining the next step.

---

## File guide

| File | Single request? | Notes |
|------|-----------------|-------|
| `01_auth_check.http` | Yes | Start here. |
| `02_list_accounts.http` | Yes | Three variants — basic list, filtered, fuzzy search. |
| `03_list_account_links.http` | Yes | Grab a link id from the list response, paste into the second request to fetch a single link. |
| `04_account_daily_metrics.http` | Yes | |
| `05_dynamic_events.http` | Chained | Cursor pagination. JetBrains auto-advances `{{lastId}}`; VS Code users copy the min id manually. |
| `06_tracker_events.http` | Yes | |
| `07_month_events.http` | Yes | |
| `08_export_clicks.http` | Chained | POST → poll → download. JetBrains captures `{{jobId}}` automatically; VS Code users paste the id into the later requests. |
| `09_export_page_views.http` | Chained | Same pattern as `08`. |

---

## Why bother, when you already have curl and Python?

- **.http** is the fastest way to try a new endpoint before writing code. One click, formatted JSON response, no shell quoting.
- **Python** is where your integration eventually lives — has the retry-on-429 and plan-quota-gating helpers.
- **Curl** is the spec — copy into support tickets, paste into CI, runs anywhere.

All three hit the same endpoints with the same params. If one works and another doesn't, it's almost certainly a quoting or env-var problem on your side.
