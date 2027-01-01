# Environment configuration

## Environments

| Environment | Backend | Android build | Firebase project |
|---|---|---|---|
| Development | Each developer's machine: PHP 8.4.1 or later, MySQL 8.4. A container setup may be provided. No mail is delivered by default (`MAIL_MAILER=array`); use a local mail catcher for development. Do not log signed verification or password-reset links. The database queue runs with a local worker so behaviour matches production | `debug` variant pointing at the local or staging backend | A separate development project |
| Staging | A smaller server, or a separate virtual host and database on the same server (ASSUMPTION to save cost). Own environment file and keys | `staging` variant | A separate staging project |
| Production | The server described in [Deployment](deployment.md). Deploys only after staging passes and approval | `release` variant, signed with the release key | The production project |

## Backend configuration groups

| Group | Examples | Where it lives |
|---|---|---|
| Application | `APP_ENV`, `APP_KEY`, `APP_DEBUG` (false in production), `APP_URL` | Server environment file |
| Database, cache, queue | `DB_*`, cache and queue connections set to `database` | Server environment file |
| Mail | Provider credentials | Server environment file |
| Firebase server | Path to the service account file outside the web root | Server environment file and the file itself, permissions limited to the application user |
| Open-Meteo | Base URLs, daily call cap | `config/services.php` from the environment file |
| Recommendation model | Active model version and location; language layer switch, off by default. Names are set at implementation | `config/climora.php` from the environment file |
| Climora tunables | Cell size, refresh intervals, freshness windows, default thresholds and bounds, retention, minimum supported app version | `config/climora.php` |
| Deploy access | SSH deploy key | CI secret store |

Rules: the environment file is created by hand on each server and never committed. A copy is kept in the team's password manager. `env()` is called only inside configuration files so configuration can be cached. After any suspected exposure the affected keys are rotated. Staging and production use different keys.

## Android build configuration

| Item | Rule |
|---|---|
| Variants | `debug`, `staging`, `release`, each with its own API base URL, application identifier suffix where needed, and Firebase configuration |
| API base URL | HTTPS only. Cleartext traffic is disabled for every variant except where a documented local development exception is needed (never `release`) |
| Firebase configuration | One configuration file per variant, kept out of public repositories and supplied to the build by CI. It identifies the project and is not a send credential |
| Versioning | A version name for people and an increasing version code for the platform. The minimum supported version lives on the server |
| Signing | Release builds are signed with the release key held outside the repository. The signing key and its passwords are CI secrets. See [Release process](../06-delivery/release-process.md) |
| Secrets in the APK | None. There are no provider keys in the app, and nothing in the app can send a push message |
| Logging | Release builds do not log tokens, push registration identifiers or coordinates |

## Secrets inventory

| Secret | Held by | Notes |
|---|---|---|
| Backend environment files | Server, team password manager | Per environment |
| Firebase service account | Server | Limited to sending messages |
| Release signing key and passwords | Offline custody plus CI secret store | Losing the key prevents updates to installed apps (OD-21) |
| Deploy SSH key | CI secret store | Key-based access only |
| Backup encryption key | Separate custody from the backups | Needed to restore |
