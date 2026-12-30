#!/usr/bin/env bash
# Deploys one branch to staging. Run as root.
# Usage: deploy.sh <repository-url> <branch>
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
repo_url=${1:?Usage: deploy.sh <repository-url> <branch>}
branch=${2:?Usage: deploy.sh <repository-url> <branch>}
. "$(cd "$(dirname "$0")" && pwd)/settings.sh"
base=/srv/climora
release=$base/releases/$(date -u +%Y%m%d%H%M%S)

as_app() { runuser -u climora -- "$@"; }

# The climora user cannot read some working directories, such as /root
cd "$base"

exec 9>/run/lock/climora-deploy.lock
flock -n 9 || { echo "Another deployment is running" >&2; exit 1; }

# No deployment without HTTPS
host=$(sed -n 's|^APP_URL=https://\([A-Za-z0-9.-]*\)/*$|\1|p' "$base/shared/.env")
[[ -n $host && -f /etc/letsencrypt/live/$host/fullchain.pem ]] ||
    { echo "HTTPS is not set up. Run setup-app.sh first" >&2; exit 1; }

# On failure after the switch, go back to the previous release. The database is
# not restored: migrations must stay compatible with the previous release.
previous=$(readlink -e "$base/current" || true)
switched=
cleanup() {
    local status=$?
    if [[ $status -ne 0 && -n $switched && -n $previous ]]; then
        echo "Deployment failed, returning to $previous" >&2
        as_app ln -sfn "$previous" "$base/current"
        systemctl reload "php$PHP_VERSION-fpm" || true
        as_app "php$PHP_VERSION" "$previous/artisan" queue:restart || true
    fi
    # A release that is not live is removed
    [[ $(readlink -f "$base/current") == "$release" ]] || rm -rf "$release"
}

[[ -d $base/repo ]] || as_app git clone --bare "$repo_url" "$base/repo"
as_app git -C "$base/repo" fetch --prune "$repo_url" "+refs/heads/*:refs/heads/*"

as_app mkdir "$release"
trap cleanup EXIT
as_app git -C "$base/repo" archive "$branch:backend" | as_app tar -x -C "$release"
as_app rm -rf "$release/storage"
as_app ln -s "$base/shared/storage" "$release/storage"
as_app ln -s "$base/shared/.env" "$release/.env"

cd "$release"
as_app "php$PHP_VERSION" /usr/local/bin/composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader
as_app "php$PHP_VERSION" /usr/local/bin/composer check-platform-reqs --no-dev
# Backup before migrating. MySQL cannot undo a half-applied schema change.
install -d -m 700 "$base/backups"
(umask 077; mysqldump --single-transaction --no-tablespaces --routines --triggers climora_staging |
    gzip > "$base/backups/$(basename "$release").sql.gz")
find "$base/backups" -name '*.sql.gz' | sort -r | tail -n +6 | xargs -r rm -f

as_app "php$PHP_VERSION" artisan migrate --force
as_app "php$PHP_VERSION" artisan optimize

as_app ln -sfn "$release" "$base/current"
switched=1
systemctl reload "php$PHP_VERSION-fpm"

# The new release must answer over HTTPS, using the database, or it is rolled back
healthy=
for _ in 1 2 3 4 5; do
    sleep 2
    curl -fsS -o /dev/null --max-time 10 --resolve "$host:443:127.0.0.1" \
        "https://$host/api/v1/app-config" && { healthy=1; break; }
done
[[ -n $healthy ]] || { echo "The new release does not answer" >&2; exit 1; }
supervisorctl reread
supervisorctl update
# `update` does not retry a worker that gave up before the first release existed
supervisorctl start 'climora-worker:*' >/dev/null || true
as_app "php$PHP_VERSION" artisan queue:restart

# Keep the five newest releases for rollback, and always the live one
live=$(readlink -f "$base/current")
find "$base/releases" -mindepth 1 -maxdepth 1 -type d | sort -r | tail -n +6 |
    while read -r old; do [[ $old == "$live" ]] || rm -rf "$old"; done

echo "Deployed $branch to $release"
echo "Verify with smoke.sh. On a first deploy /health can stay degraded for about 5 minutes."
