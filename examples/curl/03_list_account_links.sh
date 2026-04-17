#!/usr/bin/env bash
# List brand links with the attached tracker value.
source "$(dirname "$0")/_env.sh"

curl --silent --show-error --fail \
    --header "Accept: application/json" \
    --header "$AUTH_HEADER" \
    --get \
    --data-urlencode "offset=0" \
    --data-urlencode "limit=25" \
    --data-urlencode "sortBy=-createdAt" \
    "$ROUTY_API_BASE_URL/v1/composites/accounts/links" \
    | { command -v jq >/dev/null && jq '.data[] | {id, name, statusId, brandName, url, tracker: .accountTracker | {id, friendlyName, name, value}}' || cat; }
