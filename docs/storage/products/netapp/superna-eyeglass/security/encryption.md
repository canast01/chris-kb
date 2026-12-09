---
description: "Superna Eyeglass encryption: HTTPS on 443, TLS 1.2 to OneFS on 8080 and SSL keys in backups, from Superna's 2.15.1 documentation."
tags:
  - dell
  - security

---
# Superna Eyeglass — Encryption

<div class="kb-summary">
Encryption in Superna Eyeglass Disaster Recovery Edition: HTTPS for the web interface, TLS 1.2 to the OneFS API, and how SSL private keys are handled in backups.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```mermaid
flowchart LR
    B["Browser"] -->|"HTTPS 443"| E["Eyeglass"] -->|"TLS 1.2, 8080"| P["PowerScale API"]
```

## In Transit

- The web interface uses HTTPS on 443; port 80 only redirects.
- Eyeglass calls the OneFS API over TLS 1.2 on port 8080.

## Keys in Backups

Support Backup archives leave out SSL private keys; Restore Backup restores them. Protect backup files you copy off the
appliance.

Data encryption at rest on PowerScale is a OneFS feature, not an Eyeglass one.

---

## See also

- [Superna Eyeglass — Hardening](../hardening/)
- [Superna Eyeglass — Authentication](../authentication/)
- [Superna Eyeglass — Access Control](../access-control/)
