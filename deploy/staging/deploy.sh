#!/usr/bin/env bash
# Deploys one branch to staging. Run as root.
# Usage: deploy.sh <repository-url> <branch>
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
repo_url=${1:?Usage: deploy.sh <repository-url> <branch>}
branch=${2:?Usage: deploy.sh <repository-url> <branch>}
base=/srv/climora
release=$base/releases/$(date -u +%Y%m%d%H%M%S)

as_app() { runuser -u climora -- "$@"; }

# The climora user cannot read some working directories, such as /root
cd "$base"

exec 9>/run/lock/climora-deploy.lock
flock -n 9 || { echo "Another deployment is running" >&2; exit 1; }

# A release that never goes live is removed
cleanup() { [[ $(readlink -f "$base/current") == "$release" ]] || rm -rf "$release"; }

[[ -d $base/repo ]] || as_app git clone --bare "$repo_url" "$base/repo"
as_app git -C "$base/repo" fetch --prune "$repo_url" "+refs/heads/*:refs/heads/*"

as_app mkdir "$release"
trap cleanup EXIT
as_app git -C "$base/repo" archive "$branch:backend" | as_app tar -x -C "$release"
as_app rm -rf "$release/storage"
as_app ln -s "$base/shared/storage" "$release/storage"
as_app ln -s "$base/shared/.env" "$release/.env"

cd "$release"
as_app php8.4 /usr/local/bin/composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader
as_app php8.4 /usr/local/bin/composer check-platform-reqs --no-dev
as_app php8.4 artisan migrate --force
as_app php8.4 artisan optimize

as_app ln -sfn "$release" "$base/current"
systemctl reload php8.4-fpm
supervisorctl reread
supervisorctl update
# `update` does not retry a worker that gave up before the first release existed
supervisorctl start 'climora-worker:*' >/dev/null || true
as_app php8.4 artisan queue:restart

# Keep the five newest releases for rollback, and always the live one
live=$(readlink -f "$base/current")
find "$base/releases" -mindepth 1 -maxdepth 1 -type d | sort -r | tail -n +6 |
    while read -r old; do [[ $old == "$live" ]] || rm -rf "$old"; done

echo "Deployed $branch to $release"
echo "Verify with smoke.sh. On a first deploy /health can stay degraded for about 5 minutes."
