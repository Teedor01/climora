# Diagram 03: Android app architecture

Shows the layers inside the Android app.
Described in [Application architecture](../02-architecture/application-architecture.md).

```mermaid
flowchart TB
    subgraph presentation["Presentation"]
        screens["Screens: Home, Briefing, Alerts, My Environment, Settings, Sign-in"]
        nav["Navigation"]
        vms["View models and UI state"]
    end
    subgraph datalayer["Data layer"]
        repos["Repositories"]
        api["API client with auth interceptor"]
        cache["Last-response cache in app-private storage"]
        tokens["Token store backed by Android Keystore"]
        prefs["Local settings store"]
    end
    subgraph platform["Android platform services"]
        fcmsvc["Firebase messaging service"]
        notif["Notification manager and channels"]
        perms["Runtime permissions: notifications, approximate location"]
        loc["One-shot location request"]
    end
    nav --> screens
    screens --> vms
    vms --> repos
    repos --> api
    repos --> cache
    repos --> prefs
    api --> tokens
    vms --> perms
    perms --> loc
    loc --> repos
    fcmsvc --> notif
    fcmsvc --> repos
    notif -->|"tap opens Alerts"| nav
```

**Reading the diagram.** Screens depend only on view models. View models call repositories, which hide the network, the cache and the token store. Push messages enter through the messaging service, which creates the notification and updates the repositories so the Alerts screen is current when opened.
