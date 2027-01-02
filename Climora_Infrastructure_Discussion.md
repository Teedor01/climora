# Climora — Hosting, Deployment and Email Infrastructure

## 1. Hosting platform comparison

Encore.dev focuses on backend APIs; Supabase provides database and authentication services; the others can host application workloads. These are not interchangeable. The following captures the earlier discussion; prices and free-tier terms are indicative and should be verified before committing.

| Platform | Free option | Paid starting point (USD) | Open to individuals | Best use |
|---|---|---|---|---|
| Encore | Development tier | Pro quoted at $49/member/month plus usage | Yes | Backend APIs |
| Supabase | Yes | $25/month | Yes | PostgreSQL, auth, storage |
| Railway | Trial/limited free allowance | Hobby $5/month minimum | Yes | Full-stack apps and databases |
| Render | Yes | $7/month entry paid web service | Yes | Websites, APIs, static sites |
| Fly.io | Usage-based; check current credits | Usage-based | Yes, billing verification may apply | Containers and regional deployment |
| Back4App | Limited free container | $5/container/month quoted | Yes | Dockerized apps |

### Free-tier considerations

| Platform | Earlier discussed allowance or limitation |
|---|---|
| Encore | Development environments and limited database resources |
| Supabase | Two active projects, 500 MB database per project, 1 GB file storage; inactivity pausing |
| Railway | Usage credit; services can stop when allowance is exhausted. Check current terms. |
| Render | Free web services sleep after inactivity; free PostgreSQL has limited lifetime |
| Fly.io | Usage-based billing; check card and credit requirements |
| Back4App | Limited RAM and CPU on free containers |

### Ease of use and compatibility

| Platform | Beginner ease | Laravel/PHP | Database |
|---|---|---|---|
| Encore | Medium | Not direct fit | PostgreSQL |
| Supabase | Easy for database | Companion database, not PHP hosting | PostgreSQL |
| Railway | Easy–medium | Yes, with deployment setup | MySQL, PostgreSQL |
| Render | Easy–medium | Via Docker | PostgreSQL or external MySQL |
| Fly.io | More advanced | Via Docker | Managed or self-managed options |
| Back4App | Medium | Via Docker | Backend services or external database |

**Selection:** Railway for the Laravel/MySQL application, subject to budget. Render is useful for a free static frontend; Supabase for PostgreSQL and auth; Back4App for small containers; Fly.io for greater deployment control; Encore for projects built around its backend framework.

Links: [Encore](https://encore.dev/pricing), [Supabase](https://supabase.com/pricing), [Railway](https://railway.com/pricing), [Render](https://render.com/pricing), [Fly.io](https://fly.io/pricing/), [Back4App](https://www.back4app.com/pricing/container-as-a-service).

## 2. Staging and production hosting approach

| Environment | Platform | Purpose |
|---|---|---|
| Local | Laragon | Individual development |
| Staging | Railway | Team integration and acceptance testing |
| Production | Railway | Live application |
| Database | Separate Railway MySQL services | Test and live data |
| Source control | GitHub | Collaboration and reviews |

| Criterion | Staging | Production |
|---|---|---|
| Branch | develop | main |
| Access | Team and testers | Intended users |
| Data | Dummy or anonymized | Real user data |
| Deployment | Approved development merges | Approved releases after staging tests |
| Resources | Minimal | Sized for live usage |
| Database | Separate test database | Live database |

### Deployment flow

```text
Local developers
       |
       v
GitHub feature branches / pull requests
       |
       v
develop -> Railway staging -> Test database
       |
       | QA and release approval
       v
main -> Railway production -> Live database
                  |
                  v
               End users
```

### Why Railway

GitHub integration, MySQL support, separate environments and usage-based scaling simplify the setup. Monitor costs: two applications and two databases can increase usage. Check pricing and configure spending alerts before launch.

### Branch strategy

| Branch | Purpose |
|---|---|
| main | Stable production code |
| develop | Integrated features and staging |
| feature/* | Individual tasks |
| hotfix/* | Urgent production fixes |

1. Create a feature branch and complete the assigned Scrum task.
2. Open a pull request into develop; obtain review and approval.
3. Deploy to staging and test against acceptance criteria.
4. Merge an approved release into main and deploy to production.

Protect main against direct pushes. Keep environment variables and secrets out of GitHub.

### Environment configuration

| Setting | Staging | Production |
|---|---|---|
| APP_ENV | staging | production |
| APP_DEBUG | false | false |
| APP_URL | Staging URL | Production URL |
| DB_DATABASE | Test database | Live database |
| Email | Test mail service | Live mail service |
| Secrets | Separate staging secrets | Separate production secrets |

## 3. Domain requirements

A purchased custom domain is not required to deploy Laravel on Railway. Railway-generated HTTPS URLs can be shared for testing, defense and initial production. A custom domain is optional for branding and can be added later.

| Environment | URL approach | Additional domain cost |
|---|---|---|
| Local | localhost or climora.test | None |
| Staging | Railway-generated URL | None |
| Production | Railway-generated URL initially | None |
| Future launch | Optional custom domain | Registration and renewal |

In Railway, open the application service, go to Settings > Networking / Public Networking, and generate a domain. Set APP_URL to the generated HTTPS URL. Example only: climora-production.up.railway.app.

**Documentation wording:** During development, staging and initial production, Climora will use platform-provided domains to reduce costs and simplify deployment. A custom domain may be added later for branding and accessibility.

## 4. Transactional email providers

### Requirements

- Registration verification and password reset links (essential).
- Reliable delivery and Laravel SMTP or API integration (essential).
- Delivery logs, affordable free tier and team access (useful).
- Verified sending domain for live email delivery.

### Provider comparison

Earlier discussed allowances and prices are indicative; confirm current plans before launch.

| Provider | Free allowance | Paid starting price (USD) | Integration | Limitation |
|---|---|---|---|---|
| Brevo | 300/day | $9/month | SMTP/API | Daily cap |
| Resend | 3,000/month, 100/day | $20/month | SMTP/API | Daily cap |
| Mailgun | 3,000/month, 100/day (verify current terms) | $15/month | SMTP/API | Sending domain needed |
| Postmark | 100/month | $15/month | SMTP/API | Small free allowance |
| SendGrid | Trial, check current terms | Paid after trial | SMTP/API | No ongoing free plan in earlier comparison |

### Domain and email distinction

A Railway-generated website URL does not give control of DNS records for email authentication. For real transactional messages to users, arrange a sending domain or subdomain your team controls and verify it with the provider. The website itself can remain on Railway's URL.

### Recommended email approach

Select Brevo for its affordable initial allowance and Laravel SMTP/API support. Use Mailpit locally to inspect messages without sending them, and configure test recipients and separate credentials for staging. Production uses a verified sender domain and live credentials.

| Environment | Email |
|---|---|
| Local | Mailpit |
| Staging | Brevo test configuration |
| Production | Brevo live configuration |

Laravel generates and validates verification and password reset links; the provider delivers messages. Use HTTPS, rate-limit resend and reset requests, and keep credentials out of GitHub. Test delivery and monitor logs.

**Documentation wording:** Brevo will be used for registration verification and password reset notifications. Its free tier supports initial workload, and its SMTP/API integration supports Laravel. Staging and production will use separate configurations, with a verified sender domain for live delivery.
