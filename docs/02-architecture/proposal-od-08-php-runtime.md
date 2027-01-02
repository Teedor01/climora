# Proposal: OD-08 PHP runtime

| Field | Content |
|---|---|
| Status | **Proposed. Project Lead approved on 2 January 2027. Awaiting System Architect approval** |
| Affects | OD-08, [Deployment](../04-operations/deployment.md) |
| Date | 30 December 2026 |

## Conflict

OD-08 says: PHP 8.4 if packaged by the operating system, otherwise 8.3. The fallback is not usable. `composer.json` requires `^8.4.1`, and 16 Symfony 8 packages in `composer.lock` require `>=8.4.1`. On PHP 8.3.6, `composer check-platform-reqs --lock` fails.

The technology stack already states "PHP 8.4.1 or later on the 8.4 series (OD-08)", which disagrees with the OD-08 row.

## Proposed decision

1. Minimum runtime: PHP 8.4.1. Remove the 8.3 fallback.
2. Development, CI and production use the 8.4 series.
3. Production: Ubuntu 24.04 LTS with PHP 8.4 from the `ppa:ondrej/php` repository, and MySQL 8.4 from the MySQL APT repository.

## Alternatives

| Option | For | Against |
|---|---|---|
| 24.04 with PHP 8.4 (proposed) | Same PHP series as CI and the approved stack | Two package sources outside the Ubuntu archive. The PPA is community maintained |
| 26.04 with its own PHP 8.5 and MySQL 8.4 | No extra repositories | Changes the approved 8.4 series. CI needs 8.5. Only the SQLite tests have been tried on 8.5.14 |
| PHP 8.4 in a container | Independent of the host packages | Adds container operations to a single-server design |
| Return to PHP 8.3 (`config.platform.php` and a re-resolved lockfile with Symfony 7.4) | Uses 24.04's own PHP | Changes the dependency set and needs a full retest. PHP 8.3 security support ends 31 December 2027. Not tried |

The 26.04 option is a reasonable choice if the team prefers distribution packages over keeping the 8.4 series.

## If approved

Update the OD-08 row and the version history in [Document control](../DOCUMENT-CONTROL.md). Consider adding `"platform": {"php": "8.4.1"}` under `config` in `backend/composer.json` and running `composer update --lock`, so that a developer on PHP 8.5 cannot lock packages that 8.4 cannot install.

## Review requested (2 January 2027)

Staging already installs PHP 8.4 as described in option 1. Approval would confirm it for development, CI and production.

| Role | Name | Decision | Date |
|---|---|---|---|
| System Architect | | | |
| Project Lead | Teedor01 | Approved | 2 January 2027 |
