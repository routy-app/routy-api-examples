#!/usr/bin/env bash
# Export the last 7 days of clicks as CSV, polling until the job completes.
# Requires `jq`. For production, set callbackUrl in the POST body and skip polling.
source "$(dirname "$0")/_env.sh"

command -v jq >/dev/null || { echo "This script requires jq (brew install jq / apt install jq)" >&2; exit 1; }

FROM=$(date -u -v-7d +"%Y-%m-%dT00:00:00Z" 2>/dev/null || date -u -d '7 days ago' +"%Y-%m-%dT00:00:00Z")
TO=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

BODY=$(jq -n --arg from "$FROM" --arg to "$TO" '{from: $from, to: $to, format: "csv"}')

echo "Submitting click export for $FROM .. $TO"
JOB=$(curl --silent --show-error --fail \
    --header "Content-Type: application/json" \
    --header "$AUTH_HEADER" \
    --data "$BODY" \
    "$ROUTY_API_BASE_URL/v1/clicks/export")

JOB_ID=$(echo "$JOB" | jq -r '.data.id // .id')
if [ -z "$JOB_ID" ] || [ "$JOB_ID" = "null" ]; then
    echo "Failed to read job id from response:" >&2
    echo "$JOB" >&2
    exit 1
fi
echo "  job id: $JOB_ID"

WAITED=0
while true; do
    STATUS_RESP=$(curl --silent --show-error --fail \
        --header "$AUTH_HEADER" \
        "$ROUTY_API_BASE_URL/v1/exports/$JOB_ID")
    STATE=$(echo "$STATUS_RESP" | jq -r '.data.status // .status')
    echo "  status after ${WAITED}s: $STATE"
    case "$STATE" in
        Completed|Failed|Cancelled) break ;;
    esac
    sleep 3
    WAITED=$((WAITED + 3))
    if [ "$WAITED" -gt 600 ]; then
        echo "Timed out waiting 10 minutes." >&2
        exit 1
    fi
done

[ "$STATE" = "Completed" ] || { echo "Export ended as $STATE." >&2; exit 1; }

curl --silent --show-error --fail \
    --header "$AUTH_HEADER" \
    "$ROUTY_API_BASE_URL/v1/exports/$JOB_ID/download" \
    | jq '.data // .'
