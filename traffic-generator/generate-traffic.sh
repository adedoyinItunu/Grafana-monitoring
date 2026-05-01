#!/bin/sh
###############################################################################
# generate-traffic.sh — sends fake traffic to pay-api so dashboards have data.
#
# Runs in the alpine/curl container forever. About 1 req/sec, with random
# variation. Covers / and /payment so multiple metric labels see traffic.
###############################################################################

API_HOST="${API_HOST:-pay-api}"
API_PORT="${API_PORT:-5000}"
URL_BASE="http://${API_HOST}:${API_PORT}"

# Wait a few seconds for pay-api to actually be listening
echo "[traffic-gen] Waiting 10s for pay-api to start..."
sleep 10

echo "[traffic-gen] Starting traffic loop against ${URL_BASE}"

while true; do
    # Pick an endpoint at random
    case $(( RANDOM % 4 )) in
        0)  ENDPOINT="/" ;;
        *)  ENDPOINT="/payment" ;;     # 75% chance — most traffic to /payment
    esac

    # Send the request — silent, follow redirects, 5s timeout
    curl -sf -m 5 "${URL_BASE}${ENDPOINT}" > /dev/null 2>&1 || true

    # Random sleep 0.5-1.5s so the rate isn't perfectly constant
    DELAY=$(awk 'BEGIN{srand(); printf "%.2f", 0.5 + rand()}')
    sleep "$DELAY"
done
