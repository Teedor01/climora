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

[[ -d $base/repo ]] || as_app git clone --bare "$repo_url" "$base/repo"
as_app git -C "$base/repo" fetch --prune "$repo_url" "+refs/heads/*:refs/heads/*"

as_app mkdir "$release"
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
as_app php8.4 artisan queue:restart

echo "Deployed $branch to $release"
echo "Verify with smoke.sh. On a first deploy /health can stay degraded for about 5 minutes."
