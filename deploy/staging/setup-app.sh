#!/usr/bin/env bash
# One-time application setup: user, database, secrets and services. Run as root.
# Usage: setup-app.sh <server-name> [email-for-tls]
# With an email, a Let's Encrypt certificate is requested for <server-name>.
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
server_name=${1:?Usage: setup-app.sh <server-name> [email-for-tls]}
email=${2:-}
[[ $server_name =~ ^[A-Za-z0-9.-]+$ ]] || { echo "Invalid server name" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
base=/srv/climora
env_file=$base/shared/.env

id climora &>/dev/null || useradd --system --create-home --shell /bin/bash climora
install -d -o climora -g climora -m 755 "$base" "$base/releases" "$base/shared" \
    "$base"/shared/storage{,/app,/app/private,/app/public,/logs,/framework} \
    "$base"/shared/storage/framework/{cache,cache/data,sessions,views}

# Secrets are generated here, on the server. An existing file is kept.
if [[ ! -f $env_file ]]; then
    scheme=http; [[ -n $email ]] && scheme=https
    app_key="base64:$(openssl rand -base64 32)"
    db_password="$(openssl rand -hex 24)-Aa1"
    content=$(<"$here/env.staging.template")
    content=${content//__APP_KEY__/$app_key}
    content=${content//__APP_URL__/$scheme://$server_name}
    content=${content//__DB_PASSWORD__/$db_password}
    ( umask 077; printf '%s\n' "$content" > "$env_file" )
    chown climora:climora "$env_file"
fi
# A rerun with an email moves an earlier HTTP setup to HTTPS
if [[ -n $email ]]; then
    sed -i "s|^APP_URL=.*|APP_URL=https://$server_name|" "$env_file"
    [[ ! -f $base/current/artisan ]] ||
        (cd "$base/current" && runuser -u climora -- php8.4 artisan optimize)
fi
db_password=$(sed -n 's/^DB_PASSWORD=//p' "$env_file")

# Passed on stdin so the password never appears in the process list
mysql <<SQL
CREATE DATABASE IF NOT EXISTS climora_staging CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'climora_staging'@'127.0.0.1' IDENTIFIED BY '$db_password';
ALTER USER 'climora_staging'@'127.0.0.1' IDENTIFIED BY '$db_password';
GRANT ALL PRIVILEGES ON climora_staging.* TO 'climora_staging'@'127.0.0.1';
SQL

# certbot edits the site file, so a rerun without an email must not overwrite it
site=/etc/nginx/sites-available/climora-staging
if [[ -z $email ]] && grep -qs 'managed by Certbot' "$site"; then
    echo "Keeping the existing TLS site configuration"
else
    sed "s/__SERVER_NAME__/$server_name/" "$here/nginx.conf" > "$site"
fi
ln -sfn "$site" /etc/nginx/sites-enabled/climora-staging
rm -f /etc/nginx/sites-enabled/default
install -m 644 "$here/php-fpm.conf" /etc/php/8.4/fpm/pool.d/climora-staging.conf
install -m 644 "$here/supervisor.conf" /etc/supervisor/conf.d/climora-staging.conf
echo '* * * * * climora cd /srv/climora/current && /usr/bin/php8.4 artisan schedule:run >/dev/null 2>&1' \
    > /etc/cron.d/climora-staging

nginx -t
systemctl restart php8.4-fpm
systemctl reload nginx
[[ -z $email ]] || certbot --nginx --non-interactive --agree-tos --redirect -m "$email" -d "$server_name"

[[ -f /home/climora/.ssh/id_ed25519 ]] || {
    install -d -o climora -g climora -m 700 /home/climora/.ssh
    runuser -u climora -- ssh-keygen -q -t ed25519 -N '' -f /home/climora/.ssh/id_ed25519
}
echo "Setup done. For a private repository, add this as a read-only deploy key:"
cat /home/climora/.ssh/id_ed25519.pub
echo "Next: deploy.sh <repository-url> <branch>"
