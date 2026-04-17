#!/usr/bin/env bash
# Export the last 7 days of page views. Requires AFFILIATE_ID in env (or picks first account's affiliateId).
source "$(dirname "$0")/_env.sh"

command -v jq >/dev/null || { echo "This script requires jq (brew install jq / apt install jq)" >&2; exit 1; }

if [ -z "${AFFILIATE_ID:-}" ]; then
    AFFILIATE_ID=$(curl --silent --show-error --fail \
        --header "$AUTH_HEADER" \
        "$ROUTY_API_BASE_URL/v1/composites/accounts?limit=1" \
        | jq -r '.data[0].affiliateId // empty')
    [ -n "$AFFILIATE_ID" ] || { echo "No accounts visible — cannot pick an affiliateId. Set AFFILIATE_ID=... in env." >&2; exit 1; }
    echo "Using affiliateId=$AFFILIATE_ID (from first visible account)."
fi

FROM=$(date -u -v-7d +"%Y-%m-%dT00:00:00Z" 2>/dev/null || date -u -d '7 days ago' +"%Y-%m-%dT00:00:00Z")
TO=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

BODY=$(jq -n \
    --argjson affiliateId "$AFFILIATE_ID" \
    --arg from "$FROM" \
    --arg to "$TO" \
    '{affiliateId: $affiliateId, from: $from, to: $to, format: "csv"}')

echo "Submitting page-view export for affiliateId=$AFFILIATE_ID, $FROM .. $TO"
JOB=$(curl --silent --show-error --fail \
    --header "Content-Type: application/json" \
    --header "$AUTH_HEADER" \
    --data "$BODY" \
    "$ROUTY_API_BASE_URL/v1/page-views/export")
JOB_ID=$(echo "$JOB" | jq -r '.data.id // .id')
[ -n "$JOB_ID" ] && [ "$JOB_ID" != "null" ] || { echo "Failed to read job id:" >&2; echo "$JOB" >&2; exit 1; }
echo "  job id: $JOB_ID"

WAITED=0
while true; do
    STATE=$(curl --silent --show-error --fail \
        --header "$AUTH_HEADER" \
        "$ROUTY_API_BASE_URL/v1/exports/$JOB_ID" \
        | jq -r '.data.status // .status')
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
