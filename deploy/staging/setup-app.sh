#!/usr/bin/env bash
# One-time application setup: user, database, secrets, TLS and services. Run as root.
# Usage: setup-app.sh <server-name> <email-for-tls>
# HTTPS is required: the script stops if no certificate can be obtained.
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
server_name=${1:?Usage: setup-app.sh <server-name> <email-for-tls>}
email=${2:?Usage: setup-app.sh <server-name> <email-for-tls>}
[[ $server_name =~ ^[A-Za-z0-9.-]+$ ]] || { echo "Invalid server name" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
. "$here/settings.sh"
base=/srv/climora
env_file=$base/shared/.env

id climora &>/dev/null || useradd --system --create-home --shell /bin/bash climora
install -d -o climora -g climora -m 755 "$base" "$base/releases" "$base/shared" \
    "$base"/shared/storage{,/app,/app/private,/app/public,/logs,/framework} \
    "$base"/shared/storage/framework/{cache,cache/data,sessions,views}

# Secrets are generated here, on the server. An existing file is kept.
if [[ ! -f $env_file ]]; then
    app_key="base64:$(openssl rand -base64 32)"
    db_password="$(openssl rand -hex 24)-Aa1"
    content=$(<"$here/env.staging.template")
    content=${content//__APP_KEY__/$app_key}
    content=${content//__APP_URL__/https://$server_name}
    content=${content//__DB_PASSWORD__/$db_password}
    ( umask 077; printf '%s\n' "$content" > "$env_file" )
    chown climora:climora "$env_file"
fi
# An existing file from an earlier setup is moved to HTTPS
sed -i "s|^APP_URL=.*|APP_URL=https://$server_name|" "$env_file"
grep -q '^SESSION_SECURE_COOKIE=' "$env_file" || echo 'SESSION_SECURE_COOKIE=true' >> "$env_file"

# Read DB_PASSWORD the way Laravel will: plain, or literal inside single quotes.
# Other forms are refused, because Laravel would read them differently from this script.
q="'" bs='\'
[[ $(grep -c '^DB_PASSWORD=' "$env_file") == 1 ]] || { echo "Need exactly one DB_PASSWORD line" >&2; exit 1; }
db_password=$(sed -n 's/^DB_PASSWORD=//p' "$env_file")
if [[ $db_password =~ ^\'([^\']*)\'$ ]]; then
    db_password=${BASH_REMATCH[1]}
elif [[ -z $db_password || $db_password =~ [[:space:]\"\'#\$\\] ]]; then
    echo "Put DB_PASSWORD inside single quotes; it cannot be empty or contain a single quote" >&2
    exit 1
fi
# Escape for a MySQL string literal
sql_password=${db_password//"$bs"/"$bs$bs"}
sql_password=${sql_password//"$q"/"$q$q"}

# Passed on stdin so the password never appears in the process list
mysql <<SQL
SET SESSION sql_mode = '';
CREATE DATABASE IF NOT EXISTS climora_staging CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'climora_staging'@'127.0.0.1' IDENTIFIED BY '$sql_password';
ALTER USER 'climora_staging'@'127.0.0.1' IDENTIFIED BY '$sql_password';
GRANT ALL PRIVILEGES ON climora_staging.* TO 'climora_staging'@'127.0.0.1';
SQL

site=/etc/nginx/sites-available/climora-staging
use_site() {
    sed "s/__SERVER_NAME__/$server_name/g" "$here/$1" > "$site"
    ln -sfn "$site" /etc/nginx/sites-enabled/climora-staging
    rm -f /etc/nginx/sites-enabled/default
    nginx -t
    systemctl reload nginx
}
install -d -m 755 /var/www/certbot
[[ -f /etc/letsencrypt/live/$server_name/fullchain.pem ]] || use_site nginx-acme.conf
certbot certonly --webroot -w /var/www/certbot -d "$server_name" -m "$email" \
    --agree-tos --non-interactive --keep-until-expiring --deploy-hook "systemctl reload nginx"
[[ -f /etc/letsencrypt/live/$server_name/fullchain.pem ]] || { echo "No certificate, stopping" >&2; exit 1; }
use_site nginx.conf

# Rebuild cached configuration if a release is already live
[[ ! -f $base/current/artisan ]] ||
    (cd "$base/current" && runuser -u climora -- "php$PHP_VERSION" artisan optimize)

install -m 644 "$here/php-fpm.conf" "/etc/php/$PHP_VERSION/fpm/pool.d/climora-staging.conf"
sed "s/__PHP_VERSION__/$PHP_VERSION/" "$here/supervisor.conf" > /etc/supervisor/conf.d/climora-staging.conf
echo "* * * * * climora cd $base/current && /usr/bin/php$PHP_VERSION artisan schedule:run >/dev/null 2>&1" \
    > /etc/cron.d/climora-staging
systemctl restart "php$PHP_VERSION-fpm"

[[ -f /home/climora/.ssh/id_ed25519 ]] || {
    install -d -o climora -g climora -m 700 /home/climora/.ssh
    runuser -u climora -- ssh-keygen -q -t ed25519 -N '' -f /home/climora/.ssh/id_ed25519
}
echo "Setup done. For a private repository, add this as a read-only deploy key:"
cat /home/climora/.ssh/id_ed25519.pub
echo "Next: deploy.sh <repository-url> <branch>"
