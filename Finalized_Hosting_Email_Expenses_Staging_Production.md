# Finalizing of the Hosting Domain and the Email Provider

## Table of Contents

  -----------------------------------------------------------------------
  Topic                                                              Page
  ------------------------------ ----------------------------------------
  Evaluation of hosting options                                      2--3

  Staging and production                                             4--5
  approaches for hosting         

  Decision on whether a domain                                          6
  is required and identification 
  of the preferred option        

  Email provider required for                                           7
  verifications and password     
  resets                         

  Expected costs, free-tier                                             8
  limitations and relevant       
  quotas                         
  -----------------------------------------------------------------------

## 1. The Best Hosting Options for a Laravel Project

  --------------------------------------------------------------------------------------------
  Feature             Laravel Cloud    Railway        DigitalOcean +   Render
                                                      Forge            
  ------------------- ---------------- -------------- ---------------- -----------------------
  Laravel support     Native           Yes            Yes              Docker

  MySQL               Managed          Yes            Yes              External/self-managed

  GitHub deployment   Yes              Yes            Yes              Yes

  Staging             Yes              Yes            Yes              Yes
  environments                                                         

  Background workers  Yes              Yes            Yes              Yes

  Server control      Limited          Moderate       Full             Moderate

  Beginner-friendly   Excellent        Good           Moderate         Good

  Pricing model       Subscription +   Usage-based    VPS + Forge      Usage-based
                      usage                                            
  --------------------------------------------------------------------------------------------

For your Laravel projects, I would narrow the choices down to three:

1.  **First choice: Railway**\
    Best if you want flexibility, GitHub integration and separate
    staging and production environments. It is also the platform
    previously selected in your Climora hosting discussion.

    Official website: Railway

2.  **Second choice: Laravel Cloud**\
    Best if you want Laravel-specific hosting without spending time
    configuring servers. It handles many of the infrastructure
    requirements for you.

    Official website: Laravel Cloud

### Recommended deployment structure

For a Laravel application, I would use this structure:

``` text
                    GitHub Repository
                 Source code and version control
                            |
              +-------------+-------------+
              |                           |
           Staging                    Production
            Testing                       Live
              |                           |
            MySQL                       MySQL
              |                           |
      Test features and            Real users and
         migrations               application data
```

Each environment has its own database, environment variables and
credentials.

The structure used here represents some approaches in the second topic.

## 2. Staging and Production Hosting Approach

The staging and production hosting approach is a way of separating your
Laravel application's testing environment from the environment used by
real users. For a Laravel project, there are several ways to organize
your staging and production hosting environments.

We came to consider these two best approaches. The choice depends on
your budget, the hosting provider, how much control you want, and
whether you are deploying a development project or a live application.

Since you're considering Climora and want to keep hosting costs low
while maintaining control, I would consider a setup that uses separate
environments but avoids paying for two expensive servers unnecessarily.

### Two possible hosting approaches

#### Approach A: Same hosting provider, separate environments

You use one hosting provider but create two independent environments.
This is recommended for most Laravel projects. For example, with
Railway:

**Advantages and disadvantages of using the same hosting provider with
separate environments**

  -----------------------------------------------------------------------
  Advantages                          Disadvantages
  ----------------------------------- -----------------------------------
  Easy to manage.                     You pay for resources used by both
                                      environments.

  Same deployment process for both    You depend on one hosting provider.
  environments.                       

  Independent databases and           
  configurations.                     

  Easier to move tested features into 
  production.                         
  -----------------------------------------------------------------------

**Note:** Railway supports deploying Laravel from GitHub and configuring
application, database, worker and scheduled-task services.

#### Approach B: Different hosting providers for staging and production

You host your testing environment on one platform and your live
application on another.

**Advantages and disadvantages of using different hosting providers for
staging and production**

  -----------------------------------------------------------------------
  Advantages                          Disadvantages
  ----------------------------------- -----------------------------------
  You can use cheaper hosting for     Different deployment
  testing.                            configurations.

  Production has independent          More complicated maintenance.
  infrastructure.                     

  You can choose the best provider    Moving changes between providers
  for each environment.               requires care.
  -----------------------------------------------------------------------

### Recommended approach

1.  **Development and staging**\
    Keep your local Laravel environment for development, then deploy
    staging to a free or low-cost cloud environment when you need to
    test remotely. Use a separate staging database.

2.  **Production**\
    When Climora is ready for public users, deploy it to a VPS where you
    have control over PHP, MySQL, Nginx and the server configuration.
    Start with one production VPS and keep staging isolated.

3.  **Future expansion**\
    As Climora grows, move staging to its own VPS or managed
    environment, separate from production.

**Advice:** Don't confuse having two environments with having two VPS
servers. You can have separate staging and production environments on
one VPS, provided you isolate their applications, databases, credentials
and configurations.

**For additional reading:** - Laravel deployment documentation - Railway
Laravel deployment guide - Laravel Cloud deployment guide

This gives you a practical hosting strategy for Climora without
committing to unnecessary hosting expenses at the beginning.

**Approach of Choice:** Approach A, this will be done using Render as it
has a free plan but with restrictions.

## 3. Decision on the Domain to Be Used and Whether It Is Required

For the use of a domain in the Climora project on an Android-based
application with Laravel as its backend, virtually any domain extension
can be used. Android does not require a special domain extension. The
important thing is that your Laravel backend must be accessible through
an internet URL, usually using HTTPS.

### Domain registration providers in Nigeria

You can purchase a domain from any of these providers and connect it to
your Laravel application.

  Provider           Website
  ------------------ ------------
  Truehost           Truehost
  QServers           QServers
  HostAfrica         HostAfrica
  Pantech Dynamics   Pantech
  ExoHost            ExoHost

I've compared the published domain registration and renewal prices of
all five providers for January 2027, using `.com` and `.com.ng` as the
two main extensions.

One important distinction: these companies sell domain names, while
Railway and Render provide application hosting. You can buy your domain
from one company and connect it to another.

### Domain purchase prices and annual renewal prices in Nigeria

All prices below are in Nigerian naira (₦) and are for one year.

  ------------------------------------------------------------------------
  Domain               `.com` `.com` renewal      `.com.ng`      `.com.ng`
  registrar          purchase                      purchase        renewal
  ------------ -------------- -------------- -------------- --------------
  Truehost            ₦12,800        ₦20,000         ₦6,500         ₦7,000

  QServers            ₦14,000        ₦20,000         ₦5,500         ₦7,000

  HostAfrica       ₦17,737.50     ₦30,153.75         ₦6,999         ₦9,000

  Pantech             ₦16,500        ₦26,400         ₦6,050         ₦7,950
  Dynamics                                                  

  ExoHost          ₦17,737.50     ₦30,153.75      ₦6,448.93         ₦8,000
  ------------------------------------------------------------------------

**Note:** These are the individual registrar prices listed above. The
prices are published standard rates, not guaranteed checkout totals.

**My observation:** QServers has the lowest first-year `.com.ng` price,
while Truehost and QServers have the lowest listed `.com.ng` renewal
prices among these five providers.

**Chosen Domain:** QServers due to its low renewal and purchase price
for `.com.ng`.

## 4. Email Provider Required for Verifications and Password Resets

Yes! You can use a newly created Gmail account with your Laravel project
to send registration verification emails, password reset links and other
account-related notifications.

However, there is an important difference between using Gmail directly
and using a transactional email service such as Brevo or Resend.

### Best email providers for Laravel

These are the providers I would shortlist:

#### 1. Brevo: My recommendation for Climora

-   Free: 300 emails per day.
-   Transactional email support.
-   Registration verification.
-   Password reset notifications.
-   SMTP and API integration.
-   No time limit on the free plan.
-   Paid Starter begins at \$9/month.

#### 2. Resend

-   Best for developers.
-   Free: 3,000 emails per month.
-   Daily limit: 100 emails.
-   Simple API integration.
-   Good Laravel integration.
-   Domain verification for production sending.
-   Pro: \$20/month for 50,000 emails.

#### 3. Postmark

-   Best for transactional email reliability.
-   Free: 100 emails per month.
-   Designed for password resets and account notifications.
-   Email delivery tracking.
-   Detailed delivery analytics.
-   Paid Basic: \$15/month for 10,000 emails.

#### 4. Amazon SES

-   Pay-as-you-go pricing.
-   Suitable for applications with growing email volume.
-   Supports SMTP and API.
-   Requires more configuration and domain verification.

**Downside:** More technical setup, including production access approval
in some circumstances.

### Recommended Email Provider to Be Used

**Brevo:** Brevo is an email delivery service that allows applications
like Laravel to automatically send transactional emails, such as
registration verification links, password reset instructions and account
notifications, to users, with 300 emails per day (approximately 9,000
per month).

## 5. Document Expected Costs, Free-Tier Limitations and Relevant Quotas

### Understanding the three requirements

#### A. Expected costs

The recorded amount we expect to spend on each hosting or third-party
service are as follows:

  -----------------------------------------------------------------------
  Service                 Purpose                 Expected cost
  ----------------------- ----------------------- -----------------------
  Railway                 Laravel backend hosting Free plan

  Render                  Database hosting        Free plan

  Brevo                   Verification and        Free plan
                          password reset emails   

  QServers                Climora domain address  ₦5,500 on purchase,
                                                  ₦7,000 on renewal
  -----------------------------------------------------------------------

#### B. Free-tier limitations

A free tier is the collection of resources and features a provider
allows you to use without paying. For example, Brevo offers a free email
plan with a sending allowance of 300 emails per day.

That means you can use it for registration verification and password
resets without initially paying for an email subscription, provided you
stay within its limits.

#### C. Relevant quotas

A quota is a specific usage limit imposed by a provider.

Examples include:

-   Emails allowed per day.
-   Database storage available.
-   Monthly bandwidth.
-   Server memory (RAM).
-   CPU usage.
-   Number of projects allowed.
-   Monthly application runtime.

A quota matters because exceeding it might require an upgrade, cause
throttling or interrupt a service.

For Climora, this requirement means preparing a small cost and resource
comparison document that shows what it will take to host, operate and
maintain your application.

You don't just write down the hosting prices. You document the expected
expenses of the entire system.
