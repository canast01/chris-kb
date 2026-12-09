---
description: "Dell InsightIQ integrations: PowerScale OneFS API, LDAP and Active Directory, SMTP, DNS and Dell Connectivity Services, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - architecture
  - dell
---
# Dell InsightIQ — Integrations

<div class="kb-summary">
What Dell InsightIQ 6.4 connects to, from Dell's installation guide: PowerScale clusters, LDAP and Active Directory for sign-in, SMTP for email, DNS, and Dell Connectivity Services.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Connections

<!-- b1-iiq -->

```mermaid
flowchart LR
    I["InsightIQ"] --> P["PowerScale 8080"]
    I --> L["LDAP / AD"]
    I --> E["SMTP"]
    I --> D["Dell 9443"]
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

| System | Used for | Port (from the guide) |
|---|---|---|
| PowerScale OneFS | Collecting monitoring data | TCP 8080 |
| LDAP / LDAPS | User sign-in | TCP 389 / 636 |
| Active Directory Global Catalog | Authentication and directory searches | TCP 3268 / 3269 |
| SMTP | Email delivery | TCP 25 / 587 |
| Dell Connectivity Services | Telemetry to Dell, if enabled | HTTPS 9443 |

See [Integration](../integration/index.md) for setup notes.

---

## See also

- [Insightiq — How It Works](../how-it-works/)
- [Insightiq — Design Standards](../design-standards/)
