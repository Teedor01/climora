#!/usr/bin/env bash
# Installs server packages on a fresh Ubuntu 24.04 LTS VPS. Run once, as root.
# MySQL 8.4 must already be installed from the MySQL APT repository.
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "Run with sudo" >&2; exit 1; }
. "$(cd "$(dirname "$0")" && pwd)/settings.sh"
. /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 24.04 ]] || { echo "Needs Ubuntu 24.04" >&2; exit 1; }
[[ $(mysqld --version 2>/dev/null) == *"Ver 8.4."* ]] || {
    echo "Install MySQL 8.4 first: https://dev.mysql.com/downloads/repo/apt/" >&2; exit 1; }

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y software-properties-common curl ca-certificates
add-apt-repository -y ppa:ondrej/php
apt-get update
apt-get install -y php"$PHP_VERSION"-{fpm,cli,mysql,mbstring,xml,curl,intl,zip} \
    nginx git openssh-client unzip openssl cron supervisor certbot ufw unattended-upgrades

# Composer, verified against the published installer checksum
tmp=$(mktemp -d)
curl -fsSL https://getcomposer.org/installer -o "$tmp/setup.php"
expected=$(curl -fsSL https://composer.github.io/installer.sig)
[[ $(sha384sum "$tmp/setup.php" | cut -d' ' -f1) == "$expected" ]] || { echo "Bad Composer installer" >&2; exit 1; }
"php$PHP_VERSION" -r 'exit(version_compare(PHP_VERSION, "8.4.1", ">=") ? 0 : 1);' ||
    { echo "composer.lock needs PHP 8.4.1 or later" >&2; exit 1; }
"php$PHP_VERSION" "$tmp/setup.php" --install-dir=/usr/local/bin --filename=composer
rm -rf "$tmp"

ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo "Provisioning done. Next: setup-app.sh"
