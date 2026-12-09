---
description: "Dell InsightIQ integration: PowerScale clusters, LDAP and Active Directory, SMTP, DNS and Dell Connectivity Services, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Integration

<div class="kb-summary">
Connecting Dell InsightIQ 6.4 to other systems, from Dell's installation guide: PowerScale clusters, LDAP and Active Directory sign-in, SMTP email, DNS for cluster hostnames, and Dell Connectivity Services.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## PowerScale

<!-- b1-iiq -->

```mermaid
flowchart LR
    I["InsightIQ"] --> P["PowerScale"]
    I --> L["Directory sign-in"]
    I --> E["Email"]
    I --> D["Dell Connectivity"]
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

Add clusters in **Settings > Manage Monitored Cluster**, or with the InsightIQ REST API. InsightIQ uses the insightiq user
and the OneFS port (8080 by default). Add each cluster to only one InsightIQ at a time.

## Directory Sign-in

InsightIQ can use LDAP and Active Directory for user sign-in. Ports: LDAP 389, LDAPS 636, Global Catalog 3268 and
3269, Kerberos 88, and WinRM 5985/5986 and AD Web Services 9389 for some Active Directory tasks.

## Email

SMTP on port 25, or 587 for a secure connection.

## DNS

To add clusters by hostname, set the search domain in `/etc/resolv.conf` and run `restart.sh`.

## Dell Connectivity Services

Sends telemetry to Dell over HTTPS 9443. `/etc/machine-id` must exist on the host.

## Verify

- Each integration is tested: sign-in, an email alert and cluster collection
