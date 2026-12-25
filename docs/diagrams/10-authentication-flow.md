# Diagram 10: Authentication flow (token based)

Described in [Authentication](../03-technical-specs/authentication.md).

```mermaid
sequenceDiagram
    autonumber
    participant U as Android app
    participant A as Climora API
    participant M as Email provider
    U->>A: POST /auth/register
    A->>M: queue verification email (signed link)
    A-->>U: 201 access token and user (email not yet verified)
    Note over U: token stored encrypted with an Android Keystore key
    Note over U,M: User opens the emailed link, which confirms the address
    U->>A: GET /me
    A-->>U: 200 email_verified true
    Note over U,A: later sign-ins on a new installation use POST /auth/login
    U->>A: GET /dashboard (Authorization: Bearer token)
    A-->>U: 200 data
    alt token revoked or expired
        U->>A: any request
        A-->>U: 401 unauthenticated
        Note over U: token cleared, sign-in screen shown
    end
    U->>A: POST /auth/logout
    A-->>U: 204, token and push registration removed
```

**Reading the diagram.** The app holds one access token per installation. Signing out revokes that token and removes the installation's push registration.
