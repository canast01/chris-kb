---
description: "Superna Eyeglass integrations: PowerScale, Active Directory through PowerScale, DNS, NTP, SMTP and phone-home, from Superna's 2.15.1 documentation."
tags:
  - architecture
  - dell
---
# Superna Eyeglass — Integrations

<div class="kb-summary">
What Superna Eyeglass Disaster Recovery Edition connects to: Dell PowerScale clusters (OneFS API and SSH), Active Directory sign-in proxied through PowerScale over SMB, DNS for dual delegation, NTP, email alarms and Superna phone-home.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Connections

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```mermaid
flowchart LR
    E["Eyeglass"] --> P["PowerScale<br/>(API, SSH)"]
    E -->|"SMB 445"| A["AD sign-in<br/>via PowerScale"]
    E --> D["DNS"]
    E --> M["Email"]
    E --> H["Superna<br/>phone-home"]
```

| System | How Eyeglass uses it |
|---|---|
| PowerScale | OneFS API on 8080 and SSH, as the `eyeglass` service account |
| Active Directory | Users sign in as `user@domain`; Eyeglass checks the password through PowerScale over SMB 445 |
| DNS | Resolution, and checking SmartConnect dual delegation before access zone failover |
| NTP | Same time source as the clusters |
| SMTP | Alarm email |
| Phone-home | Registration and heartbeat to Superna, and log upload |
| Microsoft DFS | DFS mode failover switches clients between DFS targets |

---

## See also

- [Superna Eyeglass — How It Works](../how-it-works/)
- [Superna Eyeglass — Design Standards](../design-standards/)
