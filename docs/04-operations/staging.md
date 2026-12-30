# Staging environment

## Status

The scripts in `deploy/staging/` were rehearsed on 30 December 2026 in an Ubuntu 24.04 sandbox with PHP 8.4, MySQL 8.0, no systemd and no IPv6. **No staging server has been provisioned yet.** Hosting (OD-01), the domain (OD-02) and the PHP runtime (OD-08) are still open.

| Checked in the rehearsal | Not yet checked |
|---|---|
| `setup-app.sh` and its reruns, `deploy.sh` (first, second and failed), `smoke.sh`, PHP-FPM, Nginx, Supervisor, cron, `/health`, database outage, worker recovery | `provision.sh`, MySQL 8.4, real certbot certificate, firewall, systemd service restarts, IPv6, private repository access over SSH, rollback, access from the internet |

## Server to request

- One VPS with Ubuntu 24.04 LTS, 2 vCPU, 2 GB RAM, 40 GB disk (the pilot assumption in [Deployment](deployment.md)).
- SSH access by key, with sudo.
- A DNS name pointing at the server. Android requires HTTPS, so app testing cannot start without one.

PHP 8.4 comes from `ppa:ondrej/php`, which is option 1 of the [OD-08 proposal](../02-architecture/proposal-od-08-php-runtime.md). Get that approved before provisioning.

## First-time setup

1. Sign in to the server.
2. Install MySQL 8.4 from the [MySQL APT repository](https://dev.mysql.com/downloads/repo/apt/). Leave the root password empty so that `root` signs in through the local socket, which `setup-app.sh` relies on.
3. Copy the deployment files to the server. From the repository root on your computer:

   ```bash
   scp -r deploy/staging <user>@<server>:climora-staging
   ```

4. On the server:

   ```bash
   sudo bash climora-staging/provision.sh
   sudo bash climora-staging/setup-app.sh <server-name> <email-for-tls>
   ```

   Leave out the email to set up plain HTTP for a first connectivity test only. Do not send real account credentials over HTTP.

5. If the repository is private, add the printed public key in GitHub under **Settings, Deploy keys**, without write access. Use the SSH repository URL.
6. Deploy and verify:

   ```bash
   sudo bash climora-staging/deploy.sh git@github.com:Teedor01/climora.git <branch>
   bash climora-staging/smoke.sh https://<server-name>
   ```

The first SSH connection to GitHub needs its host key. Run `sudo -u climora ssh -T git@github.com` once, compare the fingerprint with the one GitHub publishes, then accept it. GitHub closes the session after authenticating, which is expected.

## Later deploys

Copy `deploy/staging` again if it changed, then run `deploy.sh` with the branch to test. Deploys are manual. A failed deploy removes its own release, and the five newest releases are kept.

To add TLS to a server first set up over HTTP, run `setup-app.sh` again with the email. This also changes `APP_URL` to HTTPS.

## Secrets

- `setup-app.sh` generates `APP_KEY` and the database password on the server and writes `/srv/climora/shared/.env`, readable only by the `climora` user. A rerun keeps the file.
- Store a copy in the team password manager.
- `env.staging.template` holds placeholders only.
- To change a setting, edit the file, then run `sudo -u climora php8.4 /srv/climora/current/artisan optimize` and restart PHP-FPM and the workers.

## Health check

`GET /health` returns `{"status":"ok"}` with 200, or `{"status":"degraded"}` with 503. It checks the database, the scheduler heartbeat (3 minutes) and the queue heartbeat (15 minutes). The failed check is named in `shared/storage/logs/`. Weather freshness, listed in [Operational requirements](operational-requirements.md), will be added with the weather module.

| Symptom | Check |
|---|---|
| `database` | `systemctl status mysql` |
| `scheduler` | `/etc/cron.d/climora-staging` and `systemctl status cron` |
| `queue` | `sudo supervisorctl status` and `shared/storage/logs/worker.log` |

## Rollback

```bash
ls /srv/climora/releases
sudo -u climora ln -sfn /srv/climora/releases/<previous> /srv/climora/current
sudo systemctl reload php8.4-fpm
sudo -u climora php8.4 /srv/climora/current/artisan queue:restart
```

This does not reverse database migrations.

## Not included

Backups, automated deployment from CI, uptime monitoring and a mail provider. Mail is written to the log.
