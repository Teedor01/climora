#!/usr/bin/env bash
# Checks a running staging server from any machine with bash and curl.
# Usage: smoke.sh <base-url>     e.g. smoke.sh https://staging.example.org
set -uo pipefail

url=${1:?Usage: smoke.sh <base-url>}
url=${url%/}
[[ $url == https://* ]] || { echo "The address must start with https://" >&2; exit 1; }

# The queue heartbeat runs every 5 minutes, so wait up to 6
for _ in $(seq 1 36); do
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$url/health")
    [[ $code == 200 ]] && break
    echo "/health returned $code, retrying"
    sleep 10
done

fail=0
check() {
    got=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 -H 'Accept: application/json' "$url$1")
    if [[ $got == "$2" ]]; then echo "PASS $1 $got"; else echo "FAIL $1 got $got, expected $2"; fail=1; fi
}
check /health 200
check /api/v1/app-config 200
check /api/v1/user 401
check /.env 403
got=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "http://${url#https://}/health")
if [[ $got == 301 ]]; then echo "PASS http redirects"; else echo "FAIL http got $got, expected 301"; fail=1; fi
exit $fail
