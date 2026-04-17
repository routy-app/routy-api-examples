#!/usr/bin/env bash
# Pull daily metrics per account for the last 30 days, converted to USD.
source "$(dirname "$0")/_env.sh"

FROM=$(date -u -v-30d +"%Y-%m-%dT00:00:00Z" 2>/dev/null || date -u -d '30 days ago' +"%Y-%m-%dT00:00:00Z")
TO=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    --get \
    --data-urlencode "from=$FROM" \
    --data-urlencode "to=$TO" \
    --data-urlencode "convertToCurrency=USD" \
    --data-urlencode "limit=100" \
    --data-urlencode "offset=0" \
    "$ROUTY_API_BASE_URL/v1/reports/account-daily-metrics" \
    | { command -v jq >/dev/null && jq '.data[] | {date, accountId, clicks, conversions, revenue}' || cat; }
