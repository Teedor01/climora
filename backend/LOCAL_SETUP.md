# Climora Backend — Local Development Setup

## 1. Purpose and Scope

This document describes how to prepare and run the Climora backend in a local development environment.

It covers the required development tools, repository setup, dependency installation, environment configuration, MySQL database connection, application startup and basic verification.

The instructions cover Windows 10/11, macOS and Ubuntu Linux. The Windows environment has been used to configure and test the current backend foundation. The macOS and Ubuntu instructions are provided for team use but have not yet been independently verified on those operating systems.

This guide covers the backend development environment. It does not describe production deployment or the complete configuration of the Climora mobile application.

## 2. Technology Requirements

The backend is built with the following technologies:

| Component                  | Requirement    |
| -------------------------- | -------------- |
| Backend framework          | Laravel 13     |
| PHP                        | 8.4.1 or later |
| Dependency manager         | Composer       |
| Database                   | MySQL 8.4      |
| Frontend build tool        | Vite 8         |
| CSS framework              | Tailwind CSS 4 |
| JavaScript runtime         | Node.js 24     |
| JavaScript package manager | npm            |
| Version control            | Git            |

The PHP installation must include the extensions required by Laravel and the project's Composer dependencies. These include, at minimum, PDO, PDO MySQL, PDO SQLite (used by the tests), OpenSSL, Mbstring, Tokenizer, XML, Ctype, JSON, Fileinfo and cURL.

## 3. Development Environment Preparation

Install the required tools for the operating system being used.

### 3.1 Windows 10/11

Install:

- PHP 8.4.1 or later (the locked dependencies do not install on 8.3).
- Composer.
- MySQL Server 8.4.
- Node.js 24, which includes npm.
- Git.

After installation, ensure that the executable directories for PHP, Composer, MySQL and Node.js are available through the system PATH.

Open PowerShell and verify the installations:

```powershell
php -v
composer --version
mysql --version
node -v
npm -v
git --version
```

Each command should return the installed version without an error.

If PowerShell blocks `npm.ps1` because of its execution policy, use `npm.cmd` when running npm commands.

### 3.2 macOS

Install the required PHP, Composer, MySQL 8.4, Node.js 24 and Git versions.

Use the official installation resources:

- PHP: https://www.php.net/manual/en/install.php
- Composer: https://getcomposer.org/download/
- MySQL: https://dev.mysql.com/downloads/mysql/
- Node.js: https://nodejs.org/en/download
- Git: https://git-scm.com/download/mac

Ensure that the installed versions meet the requirements in Section 2.

Verify the installations in Terminal:

```bash
php -v
composer --version
mysql --version
node -v
npm -v
git --version
```

### 3.3 Ubuntu Linux

Install the required PHP version and extensions, Composer, MySQL Server 8.4, Node.js 24 and Git.

Use the official installation resources where necessary:

- PHP: https://www.php.net/manual/en/install.php
- Composer: https://getcomposer.org/download/
- MySQL: https://dev.mysql.com/downloads/repo/apt/
- Node.js: https://nodejs.org/en/download
- Git: https://git-scm.com/download/linux

For Ubuntu, use the official MySQL APT repository when necessary to obtain the required MySQL 8.4 version rather than assuming the default Ubuntu repository provides it.

Verify the installations:

```bash
php -v
composer --version
mysql --version
node -v
npm -v
git --version
```

## 4. Repository Setup

Obtain the Climora repository from GitHub.

```bash
git clone https://github.com/Teedor01/climora.git
cd climora
```

Switch to the branch assigned for the development task. For example:

```bash
git branch -a
git switch <assigned-branch>
```

The branch name should be confirmed with the project manager before switching. Do not assume that a particular development branch already exists.

### 4.1 Navigate to the Backend Directory

The Climora repository contains shared project documentation at its root, while the Laravel application is located inside the `backend/` directory.

After cloning the repository and switching to the assigned branch, navigate into the backend directory:

**Windows PowerShell, macOS and Ubuntu:**

```bash
cd backend
```

All subsequent Composer, Artisan and npm commands in this guide must be executed from the `backend/` directory unless otherwise specified.

The `LOCAL_SETUP.md` file is also located inside this directory.

## 5. Dependency Installation

Ensure that the terminal is currently inside the `backend/` directory.

Install the backend dependencies using Composer:

```bash
composer install
```

This installs the PHP packages specified by the project's Composer configuration.

Install the JavaScript dependencies:

**Windows PowerShell:**

```powershell
npm.cmd ci
```

**macOS and Ubuntu:**

```bash
npm ci
```

The dependencies should be installed successfully before attempting to start the application.

## 6. Application Environment Configuration

Laravel uses the `.env` file to load environment-specific configuration.

Ensure that you are inside the `backend/` directory before creating the environment file.

Create the file from the example configuration:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**macOS and Ubuntu:**

```bash
cp .env.example .env
```

Generate the application key:

```bash
php artisan key:generate
```

Configure the database-related values in `.env`:

```dotenv
APP_NAME=Climora
APP_ENV=local
APP_DEBUG=true
APP_URL=http://127.0.0.1:8000

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=climora
DB_USERNAME=climora_app
DB_PASSWORD="your_database_password"
```

Replace `your_database_password` with the password configured for the local MySQL application user.

The database credentials must remain private. The `.env` file must not be committed to the repository.

## 7. MySQL Database Configuration

Climora uses MySQL 8.4 as its relational database for local backend development.

Ensure that the MySQL service is running before attempting to connect to the database.

### 7.1 Starting MySQL

On Windows, start the installed MySQL service through Windows Services or PowerShell, using the service name configured during installation.

On macOS, start the MySQL service using the service management method associated with the installation.

On Ubuntu, start the MySQL service with:

```bash
sudo systemctl start mysql
```

### 7.2 Creating the Database

Connect to MySQL using an administrative account:

```bash
mysql -u root -p
```

Create the application database:

```sql
CREATE DATABASE climora
CHARACTER SET utf8mb4
COLLATE utf8mb4_0900_ai_ci;
```

Create the application user and grant access to the Climora database:

```sql
CREATE USER 'climora_app'@'127.0.0.1'
IDENTIFIED BY 'your_database_password';

GRANT ALL PRIVILEGES ON climora.*
TO 'climora_app'@'127.0.0.1';
```

Use the same application username and password in the `.env` configuration.

If the application user already exists, verify its existing credentials and privileges instead of assuming that creating it again will update its password.

The application user is intended for local application access to the Climora database. Administrative database operations should use an appropriately privileged MySQL account.

## 8. Database Initialization

After configuring the database connection, run the Laravel migrations from the `backend/` directory:

```bash
php artisan migrate
```

Laravel uses migration files to create and maintain the database tables required by the application.

To inspect the migration status:

```bash
php artisan migrate:status
```

A successful migration indicates that Laravel can connect to the configured database and execute the available migration files.

Do not use the `--force` option for ordinary local development migrations.

## 9. Email and Queue Processing

Registration, email-verification resend and password-reset requests enqueue email notifications. The local example uses `MAIL_MAILER=array`, so messages are not delivered and sensitive verification/reset links are not written to application logs. To test delivery, configure a local mail catcher (such as Mailpit) or an SMTP provider in `.env`.

For local development, keep the database queue worker running in a separate terminal from the backend directory:

```bash
php artisan queue:work --tries=3
```

Do not switch to the `log` mailer for account emails: it can write signed verification and password-reset URLs into logs. Configure SMTP using its host, port, username, password, encryption scheme and a verified sender address. The production provider is still an open project decision (OD-03); do not treat the local log mailer as proof of external delivery.

## 10. Running the Application

The backend application and frontend asset development server run as separate processes.

Both processes must be started from the `backend/` directory.

### 10.1 Start the Laravel Development Server

From the `backend/` directory, run:

```bash
php artisan serve
```

Laravel should make the application available at:

```text
http://127.0.0.1:8000
```

Keep this terminal open while using the application.

### 10.2 Start the Vite Development Server

Open a second terminal and navigate into the backend directory if necessary:

```bash
cd climora/backend
```

If the terminal is already inside the repository root, use:

```bash
cd backend
```

On Windows PowerShell:

```powershell
npm.cmd run dev
```

On macOS and Ubuntu:

```bash
npm run dev
```

The Vite server provides the frontend development assets required by the Laravel application.

Both development servers should remain running during local development.

## 11. Application Verification

After starting the Laravel server, verify that the backend responds to HTTP requests.

Climora provides a basic health-check endpoint at:

```text
http://127.0.0.1:8000/health
```

A successful response should return HTTP status code `200` and JSON similar to:

```json
{
    "status": "ok"
}
```

The endpoint confirms that the application responds and can query the database. It returns `503` with `"status": "degraded"` if it cannot. Scheduler and queue checks are off locally (`HEALTH_CHECK_HEARTBEATS=false`).

To verify the database connection, use the migration status command from the `backend/` directory:

```bash
php artisan migrate:status
```

To run the available automated tests:

```bash
php artisan test
```

Tests always use an in-memory SQLite database, so they need the `pdo_sqlite` extension and do not touch your MySQL data.

To run the same tests on MySQL, create a separate database for them and run `composer test:mysql`. The tests wipe it, so never use your development database. They only run against `climora_test` on `127.0.0.1`, `localhost` or `::1`.

```sql
CREATE DATABASE climora_test CHARACTER SET utf8mb4;
GRANT ALL PRIVILEGES ON climora_test.* TO 'climora_app'@'127.0.0.1';
```

A successful test run confirms that the tests currently included in the project have passed.

## 12. Troubleshooting

### PHP command not recognised

Check that PHP is installed and its executable directory has been added to the system PATH. Restart the terminal after making PATH changes.

### Composer dependency installation fails

Confirm that the installed PHP version satisfies the project requirements and that the required PHP extensions are enabled.

### MySQL connection refused

Confirm that the MySQL service is running and listening on port `3306`. Verify the database host, port, database name, username and password in `.env`.

### Database access denied

Check that the application user exists and has the required privileges on the `climora` database. Confirm that its password matches the value in `.env`.

### Application key missing

Run the following command from the `backend/` directory:

```bash
php artisan key:generate
```

### Vite assets unavailable

Confirm that the JavaScript dependencies have been installed and that the Vite development server is running in a separate terminal.

### Port already in use

Another process may already be using the required port. Stop the conflicting development process or configure the application to use an available port.

### Laravel command or dependency file not found

Confirm that the terminal is inside the `backend/` directory before running Composer, Artisan or npm commands.

## 13. Development Notes

- The `.env` file contains local environment configuration and must not be committed.
- The `vendor` and `node_modules` directories are generated by dependency installation and should not be committed.
- The `public/build` directory contains generated frontend build assets.
- Database changes should be introduced through Laravel migrations.
- Local database credentials must not be shared in source code or public project documentation.
- The `/health` endpoint does not yet check weather data freshness.
- Changes to the backend architecture, database design and API contracts should follow the project documentation and the project manager's approved scope.

---

---

**Document:** Climora Backend Local Development Setup

**Framework:** Laravel 13

**Database:** MySQL 8.4

**Application Directory:** `backend/`

**Purpose:** Local development and verification