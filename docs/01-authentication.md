# Authentication

Every Routy API request is authenticated with an API token sent in the `Authorization` header.

```
Authorization: ApiKey YOUR_TOKEN_HERE
```

That's the whole contract. No OAuth, no session cookies, no JWT refresh flow for external integrators.

## Generating a token

1. Log in to [platform.routy.app](https://platform.routy.app).
2. Click your **profile avatar** in the top-right corner.
3. Select **API Tokens** from the menu.
4. Click **Generate**.
5. Enter a name (2–50 chars) — e.g. `"reporting-cron"`, `"warehouse-sync"`.
6. Click **Generate**. The token is shown **once**. Copy it or download it.

If you lose the token, generate a new one and revoke the old one from the same screen.

## Where to store it

- Local dev: `.env` (already in `.gitignore` in this repo).
- Production: your secret manager of choice. Never commit tokens to git, never paste them in Slack, never log them.

One token per integration is a good habit — revoking a leaked token then only disrupts that one caller.

## Trying it out

```bash
curl --location 'https://platform.routy.app/api/v1/my/limits' \
  --header 'Accept: application/json' \
  --header 'Authorization: ApiKey YOUR_TOKEN_HERE'
```

A 200 with a JSON body means the token works. See `examples/python/01_auth_check.py` for the Python equivalent.

## Errors you'll see

| Status | Meaning |
|--------|---------|
| `401 Unauthorized` | Missing or invalid token. Check the header spelling (`ApiKey`, one space, then the token). |
| `403 Forbidden` | Token is valid but your plan doesn't include this feature. See [04-plans-and-features.md](04-plans-and-features.md). |
| `429 Too Many Requests` | Slow down. See [03-rate-limits.md](03-rate-limits.md). |
