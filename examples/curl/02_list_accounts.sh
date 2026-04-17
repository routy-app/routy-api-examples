#!/usr/bin/env bash
# List up to 50 affiliate accounts with program / software / network in one call.
source "$(dirname "$0")/_env.sh"

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    --get \
    --data-urlencode "offset=0" \
    --data-urlencode "limit=50" \
    --data-urlencode "sortBy=accountName" \
    "$ROUTY_API_BASE_URL/v1/composites/accounts" \
    | { command -v jq >/dev/null && jq '.data[] | {accountId, accountName, affiliateProgramName, softwareName, status, network: .network.name}' || cat; }
