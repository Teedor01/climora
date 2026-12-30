#!/usr/bin/env bash
# Switches staging back to an earlier release. Run as root. It does not touch the database.
# Usage: rollback.sh [release-name]     without a name, lists the releases
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
. "$(cd "$(dirname "$0")" && pwd)/settings.sh"
base=/srv/climora

if [[ -z ${1:-} ]]; then
    ls "$base/releases"
    echo "Live: $(basename "$(readlink -f "$base/current")")"
    exit 0
fi
release=$base/releases/$1
[[ $1 =~ ^[0-9]{14}$ && -f $release/artisan ]] || { echo "No such release: $1" >&2; exit 1; }

cd "$base"
exec 9>/run/lock/climora-deploy.lock
flock -n 9 || { echo "A deployment is running" >&2; exit 1; }

runuser -u climora -- ln -sfn "$release" "$base/current"
systemctl reload "php$PHP_VERSION-fpm"
runuser -u climora -- "php$PHP_VERSION" "$release/artisan" queue:restart
echo "Rolled back to $1. Run smoke.sh. See the staging guide before restoring the database."
