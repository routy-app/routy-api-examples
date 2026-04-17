#!/usr/bin/env bash
# Pull MonthEvent aggregates for the last 6 months. Plan-gated: 'events' quota.
source "$(dirname "$0")/_env.sh"

FROM=$(date -u -v-180d +"%Y-%m-%d" 2>/dev/null || date -u -d '180 days ago' +"%Y-%m-%d")
TO=$(date -u +"%Y-%m-%d")

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    --get \
    --data-urlencode "FromDay=$FROM" \
    --data-urlencode "ToDay=$TO" \
    --data-urlencode "Offset=0" \
    --data-urlencode "Limit=200" \
    "$ROUTY_API_BASE_URL/v1/integrations/accounts/events/months" \
    | { command -v jq >/dev/null && jq '.data[] | {month, accountId, eventType, value, currencyCode}' || cat; }
