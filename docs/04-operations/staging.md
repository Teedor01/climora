# Staging environment

## Status

The scripts in `deploy/staging/` were rehearsed on 30 December 2026 in an Ubuntu 24.04 sandbox with PHP 8.4, MySQL 8.0, a self-signed certificate, no systemd and no IPv6. **No staging server has been provisioned yet.** Hosting (OD-01), the domain (OD-02) and the PHP runtime (OD-08) are still open.

| Checked in the rehearsal | Not yet checked |
|---|---|
| Setup and reruns, a database password with special characters, deploy, failed deploy with switch back, manual rollback, database restore, smoke test over HTTPS, database outage, worker recovery | `provision.sh`, MySQL 8.4, a real Let's Encrypt certificate and renewal, firewall, systemd restarts, IPv6, private repository access over SSH, access from the internet |

## Server to request

- One VPS with Ubuntu 24.04 LTS, 2 vCPU, 2 GB RAM, 40 GB disk (the pilot assumption in [Deployment](deployment.md)).
- SSH access by key, with sudo.
- A DNS name pointing at the server, with ports 80 and 443 open. HTTPS is mandatory, so setup cannot finish without it.

The PHP version is set in one place, `deploy/staging/settings.sh`. It is 8.4, from `ppa:ondrej/php`, which is option 1 of the [OD-08 proposal](../02-architecture/proposal-od-08-php-runtime.md). **OD-08 is not approved yet.** Get that approval before provisioning.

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

   The email is required. Until the certificate is issued the server answers no application traffic, and afterwards HTTP only redirects to HTTPS.

5. If the repository is private, add the printed public key in GitHub under **Settings, Deploy keys**, without write access. Use the SSH repository URL.
6. Deploy and verify:

   ```bash
   sudo bash climora-staging/deploy.sh git@github.com:Teedor01/climora.git <branch>
   bash climora-staging/smoke.sh https://<server-name>
   ```

The first SSH connection to GitHub needs its host key. Run `sudo -u climora ssh -T git@github.com` once, compare the fingerprint with the one GitHub publishes, then accept it. GitHub closes the session after authenticating, which is expected.

## Later deploys

Copy `deploy/staging` again if it changed, then run `deploy.sh` with the branch to test. Deploys are manual. The five newest releases are kept.

## Database migrations

Migrations run before the new release goes live, while the previous release is still serving.

- **Every migration must work with the previous release.** Add columns as nullable or with a default. Do not rename or drop anything the previous release uses. Remove it one release later.
- `deploy.sh` first writes a backup to `/srv/climora/backups/<release>.sql.gz` (root only, five kept). If the backup fails, nothing is migrated.
- If the new release does not answer over HTTPS after the switch, `deploy.sh` returns to the previous release. It does not undo migrations.
- MySQL cannot roll back a schema change, so a failed migration can be left half applied. Fix it forward, or restore the backup.

## Secrets

- `setup-app.sh` generates `APP_KEY` and the database password on the server and writes `/srv/climora/shared/.env`, readable only by the `climora` user. A rerun keeps the file.
- Store a copy in the team password manager.
- `env.staging.template` holds placeholders only.
- If you change `DB_PASSWORD`, put it in single quotes when it has spaces or special characters. It cannot contain a single quote. Run `setup-app.sh` again to apply it.
- To change a setting, edit the file, then run `sudo -u climora php8.4 /srv/climora/current/artisan optimize` and restart PHP-FPM and the workers.

## Health check

`GET /health` returns `{"status":"ok"}` with 200, or `{"status":"degraded"}` with 503. It checks the database, the scheduler heartbeat (3 minutes) and the queue heartbeat (15 minutes). The failed check is named in `shared/storage/logs/`. Weather freshness, listed in [Operational requirements](operational-requirements.md), will be added with the weather module.

| Symptom | Check |
|---|---|
| `database` | `systemctl status mysql` |
| `scheduler` | `/etc/cron.d/climora-staging` and `systemctl status cron` |
| `queue` | `sudo supervisorctl status` and `shared/storage/logs/worker.log` |

## Rollback

Copy `deploy/staging` to the server, then:

```bash
sudo bash climora-staging/rollback.sh              # list releases
sudo bash climora-staging/rollback.sh <release>    # switch to one
```

This changes the code only. Restore the database only if the data or schema is damaged. It discards everything written since the backup:

```bash
cd /srv/climora/current && sudo -u climora php8.4 artisan down
sudo supervisorctl stop 'climora-worker:*'
sudo mysql -e "DROP DATABASE climora_staging; CREATE DATABASE climora_staging CHARACTER SET utf8mb4"
sudo sh -c 'gunzip -c /srv/climora/backups/<release>.sql.gz | mysql climora_staging'
sudo supervisorctl start 'climora-worker:*'
sudo -u climora php8.4 artisan up
```

The backup named after a release was taken just before that release migrated.

## Not included

Off-server backups (the pre-migration backups stay on the same server), automated deployment from CI, uptime monitoring and a mail provider. Mail is written to the log.

Staging does not make the Android app usable end to end. Sign-in and live API integration are not implemented, and the Home, Briefing, Alerts, Environment and Authentication screens are placeholders.
