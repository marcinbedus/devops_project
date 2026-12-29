#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

URL=http://localhost:8080
TIMEOUT=120

step() {
    echo "==> $*"
}

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

wait_until() {
    local description=$1
    shift
    local deadline=$((SECONDS + TIMEOUT))
    until "$@"; do
        [ "$SECONDS" -lt "$deadline" ] || fail "timeout while waiting for: $description"
        sleep 2
    done
}

is_healthy() {
    local id
    id=$(docker compose ps -q "$1")
    [ -n "$id" ] && [ "$(docker inspect -f '{{.State.Health.Status}}' "$id")" = healthy ]
}

health_returns() {
    [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "$URL/health")" = "$1" ]
}

query() {
    docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "$1"' sh "$1"
}

alert_logged() {
    docker compose exec -T db_monitor grep -q ALERT output/alerts.log
}

[ -f .env ] || cp .env.example .env

step "Start the stack"
docker compose up -d --build

step "Wait until services are healthy"
for service in db app db_monitor; do
    wait_until "$service to be healthy" is_healthy "$service"
done
wait_until "Nginx to respond" health_returns 200

step "Check that migration_runner exited with code 0"
runner=$(docker compose ps -a -q migration_runner)
[ "$(docker inspect -f '{{.State.Status}} {{.State.ExitCode}}' "$runner")" = "exited 0" ] \
    || fail "migration_runner did not finish successfully"

step "Check that the database accepts connections"
docker compose exec -T db pg_isready

step "Check that the products table exists"
[ "$(query "SELECT to_regclass('public.products') IS NOT NULL")" = t ] \
    || fail "products table is missing"

step "Check /health through Nginx"
curl -fsS "$URL/health" | grep -q '"db":"ok"' || fail "/health does not report a working database"

step "Add a product through Nginx and find it in the database"
name="integration-$(date +%s)"
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$URL/api/products" \
    -H 'Content-Type: application/json' -d "{\"name\":\"$name\",\"price\":9.99}")
[ "$code" = 201 ] || fail "POST returned $code"
[ "$(query "SELECT count(*) FROM products WHERE name = '$name'")" = 1 ] \
    || fail "the product is not in the database"

step "Check that db_monitor wrote metrics.json with status ok"
docker compose exec -T db_monitor grep -q '"status": "ok"' output/metrics.json \
    || fail "metrics.json does not report status ok"

step "Stop the database"
docker compose stop db
wait_until "/health to return 503" health_returns 503
wait_until "ALERT in alerts.log" alert_logged

step "Start the database again"
docker compose start db
wait_until "/health to return 200" health_returns 200

step "Integration test passed"
