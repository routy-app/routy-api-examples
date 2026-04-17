#!/usr/bin/env bash
# Pull TrackerEvent rows for the last 7 days. Plan-gated: 'events' + 'affiliate-trackers' quotas.
source "$(dirname "$0")/_env.sh"

FROM=$(date -u -v-7d +"%Y-%m-%d" 2>/dev/null || date -u -d '7 days ago' +"%Y-%m-%d")
TO=$(date -u +"%Y-%m-%d")

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    --get \
    --data-urlencode "FromDay=$FROM" \
    --data-urlencode "ToDay=$TO" \
    --data-urlencode "Offset=0" \
    --data-urlencode "Limit=50" \
    "$ROUTY_API_BASE_URL/v1/integrations/accounts/events/trackers" \
    | { command -v jq >/dev/null && jq '.data[] | {date, accountId, eventType, tracker, accountTrackerId, brand, value, currencyCode}' || cat; }
