# Source this from every example: `source ./_env.sh`
# Loads ROUTY_API_TOKEN and ROUTY_API_BASE_URL from the repo's .env if present.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [ -f "$REPO_ROOT/.env" ]; then
    set -a
    # shellcheck disable=SC1090
    source "$REPO_ROOT/.env"
    set +a
fi

: "${ROUTY_API_BASE_URL:=https://platform.routy.app/api}"

if [ -z "${ROUTY_API_TOKEN:-}" ] || [ "$ROUTY_API_TOKEN" = "paste-your-token-here" ]; then
    echo "ROUTY_API_TOKEN is not set. Copy .env.example to .env and paste your token." >&2
    exit 1
fi

AUTH_HEADER="Authorization: ApiKey $ROUTY_API_TOKEN"
