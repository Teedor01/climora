# Deployment

The backend needs a host that can run PHP, MySQL, a cron entry and a persistent queue worker. A single Linux server meets all of that at low cost. Platforms that cannot keep a worker and a scheduler running are not suitable. The Android app is built and signed separately and distributed as an APK. Diagram: [Deployment architecture](../diagrams/11-deployment-architecture.md).

## Server requirements

| Finding | Source and consequence |
|---|---|
| Laravel 13 itself needs PHP 8.3 or higher and the Ctype, cURL, DOM, Fileinfo, Filter, Hash, Mbstring, OpenSSL, PCRE, PDO, Session, Tokenizer and XML extensions | Laravel 13 deployment documentation. The locked dependencies raise the PHP minimum, see [PHP runtime](#php-runtime) |
| The web server sends every request to `public/index.php`, and only `public/` is exposed. `storage` and `bootstrap/cache` must be writable | Same source. The Nginx configuration follows it |
| Deployments run `php artisan optimize` to cache configuration, routes, views and events. `config:cache` is safe only if `env()` is called only inside configuration files | Same source |
| Long-running services such as queue workers must be restarted after a deploy | Same source. Each deployment runs `queue:restart` |
| Laravel 13 ships a built-in health route at `/up` that reports the application booted | Same source. It is kept for liveness. Climora's richer `/health` is separate |
| Vercel can run Laravel in a container-backed function, but its own guide says queue workers and the in-process scheduler assume a container that stays active, and the filesystem is not durable | Vercel guide dated 3 September 2026. The design relies on a persistent worker and a minute-by-minute scheduler, so Vercel is not selected |

## PHP runtime

**The server needs PHP 8.4.1 or later.** `composer.lock` contains Symfony 8 packages that require it, and `composer.json` declares `^8.4.1`. PHP 8.3 cannot install the lockfile.

Extensions for CLI and PHP-FPM: ctype, curl, dom, fileinfo, filter, hash, iconv, json, libxml, mbstring, openssl, pcre, pdo, pdo_mysql, session, tokenizer, xml, xmlwriter. OPcache is also required by the server stack below.

How the server gets this runtime is **not yet approved**: Ubuntu 24.04 LTS packages PHP 8.3, and 26.04 LTS packages PHP 8.5. See the [OD-08 proposal](../02-architecture/proposal-od-08-php-runtime.md). No target server has been tested.

Before the first deployment, on the server:

```bash
php -v
composer check-platform-reqs --no-dev
```

PHP-FPM can have a different configuration from the CLI, so check its modules too.

## Hosting decision (ADR-11)

| Option | Runs PHP, MySQL, cron and persistent workers | Verdict |
|---|---|---|
| One self-managed Linux VPS (Ubuntu LTS) with Nginx, PHP-FPM, MySQL, Supervisor and cron | Yes, with full control | Selected |
| The same VPS provisioned through a Laravel server management service | Yes. Adds a paid service. Price UNVERIFIED | Optional aid |
| A managed Laravel platform with native queue and scheduler support | Yes, per vendor documentation. Price UNVERIFIED | Viable if budget allows |
| Vercel | Not as a persistent worker model | Rejected |
| Typical shared hosting | Cron yes. Persistent workers uncertain | Rejected unless the provider confirms workers in writing |
| An institutional server | Depends on institutional policy | Unknown, to be asked |

Initial sizing is an ASSUMPTION of 2 vCPU, 2 GB RAM and 40 GB disk for the pilot, to be checked by the load test. Provider, region and budget are open (OD-01). Selection criteria are monthly cost, a region with good latency to Nigeria, snapshot or backup support, and whether hosting abroad is acceptable under the privacy review.

## Server stack

| Layer | Choice |
|---|---|
| Operating system | Ubuntu LTS with automatic security updates |
| Web server | Nginx with HTTPS only and a redirect from HTTP |
| Runtime | PHP-FPM 8.4.1 or later (see [PHP runtime](#php-runtime)) with the required extensions and OPcache |
| Database | MySQL 8.4 on the same host, listening on localhost only |
| Process manager | Supervisor for the queue workers |
| Scheduler | One cron entry for the application user running `schedule:run` every minute |
| TLS | A free certificate with automatic renewal (Let's Encrypt with certbot, UNVERIFIED here) |
| Firewall | Only ports 80, 443 and SSH. SSH by key only |

## Recommendation model

How the model is served (OD-29) and where it is trained (OD-33) are open. The server sizing above does not yet include inference and is re-checked once they are decided.

## Domain, TLS and email

A domain name is required for the API's HTTPS certificate and for the email sender address, including SPF, DKIM and DMARC (OD-02). DNS points the domain at the server. Certificate renewal is automatic and verified in staging before HSTS is switched on. Account email needs a transactional email provider or an institutional mail server (OD-03).

## Backend CI/CD

| Stage | Steps |
|---|---|
| Every pull request | Install PHP and a MySQL service. `composer install`. Run the full test suite. `composer audit`. Code style check. Secret scan |
| Merge to the main branch | Package the release and deploy to staging |
| Production release | After approval, copy the release to a new directory on the server and then: `composer install --no-dev --optimize-autoloader`, `php artisan migrate --force`, `php artisan optimize`, switch the `current` link to the new release, `php artisan queue:restart`, then run the smoke checks |
| Rollback | Switch the link back to the previous release, which is kept. Migrations are written to be compatible with the previous release for one version, so a rollback does not need a database restore |

## Android build and signing pipeline

| Stage | Steps |
|---|---|
| Every pull request | Build the `debug` and `staging` variants, run unit tests and static checks. Instrumented tests run where an emulator or device farm is available (OD-18 and tooling to be chosen) |
| Release candidate | Build the `release` variant, sign it in CI with the release key from the secret store, produce a SHA-256 checksum, store the artifact |
| Verification | Install on a clean device, install as an upgrade over the previous release, confirm the signature and version, run the release checklist |
| Distribution | Through the channel chosen in ADR-13 (open) |

The backend keeps serving older API behaviour until the minimum supported app version moves. A backend release never requires every phone to update at once, because installed apps are not updated automatically.

## Logging, monitoring and backups

See [Operational requirements](operational-requirements.md) and [Data architecture](../02-architecture/data-architecture.md#6-backup-and-recovery).
