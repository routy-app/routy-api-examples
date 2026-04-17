#!/usr/bin/env bash
# Token sanity check. If this prints JSON with a quotas array, your token works.
source "$(dirname "$0")/_env.sh"

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    "$ROUTY_API_BASE_URL/v1/my/limits" \
    | { command -v jq >/dev/null && jq . || cat; }
