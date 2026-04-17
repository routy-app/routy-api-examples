#!/usr/bin/env bash
# Pull DynamicEvent rows for the last 7 days using the LastId cursor.
#
# The dynamic-events table is huge. Offset/Limit degrades as you page deeper,
# so the API exposes a `LastId` cursor: sort by Id desc, remember the smallest
# Id in each page, pass it as LastId on the next request.
#
# Plan-gated: 'dynamic_events' quota.
source "$(dirname "$0")/_env.sh"

command -v jq >/dev/null || { echo "This script requires jq (brew install jq / apt install jq)" >&2; exit 1; }

FROM=$(date -u -v-7d +"%Y-%m-%d" 2>/dev/null || date -u -d '7 days ago' +"%Y-%m-%d")
TO=$(date -u +"%Y-%m-%d")

PAGE_SIZE=100
MAX_PAGES=5            # safety cap for this demo
TOTAL=0
PAGE=0
LAST_ID=""

echo "Pulling DynamicEvent rows from $FROM to $TO, $PAGE_SIZE per page"
echo

while [ "$PAGE" -lt "$MAX_PAGES" ]; do
    PAGE=$((PAGE + 1))

    CURL_ARGS=(
        --silent --show-error --fail
        --header "Accept: application/json"
        --header "$AUTH_HEADER"
        --get
        --data-urlencode "FromDay=$FROM"
        --data-urlencode "ToDay=$TO"
        --data-urlencode "Limit=$PAGE_SIZE"
        --data-urlencode "OrderBy.Column=Id"
        --data-urlencode "OrderBy.Dir=Descending"
    )
    if [ -n "$LAST_ID" ]; then
        CURL_ARGS+=(--data-urlencode "LastId=$LAST_ID")
    fi

    RESP=$(curl "${CURL_ARGS[@]}" "$ROUTY_API_BASE_URL/v1/integrations/accounts/events/dynamic")
    COUNT=$(echo "$RESP" | jq '(.data // []) | length')

    if [ "$COUNT" -eq 0 ]; then
        echo "  page $PAGE: empty, done."
        break
    fi

    echo "$RESP" | jq -c '(.data // [])[:5][] | {id, date, eventType, accountId, value, currencyCode, clickId, tracker}'
    if [ "$COUNT" -gt 5 ]; then
        echo "  ... plus $((COUNT - 5)) more rows on this page"
    fi

    TOTAL=$((TOTAL + COUNT))
    LAST_ID=$(echo "$RESP" | jq -r '(.data // []) | map(.id // empty) | min // empty')

    if [ -z "$LAST_ID" ]; then
        echo "  rows have no 'id' field — cannot advance cursor."
        break
    fi
    if [ "$COUNT" -lt "$PAGE_SIZE" ]; then
        echo "  page $PAGE: got $COUNT < $PAGE_SIZE — last page."
        break
    fi
    echo "  page $PAGE: $COUNT rows, next cursor LastId=$LAST_ID"
done

echo
echo "Pulled $TOTAL rows across $PAGE page(s)."
echo "Bump MAX_PAGES or remove it for a full pull. For very large ranges prefer"
echo "POST /v1/integrations/accounts/events/dynamic/export (see docs/08-exports.md)."
