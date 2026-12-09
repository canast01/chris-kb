---
description: "Superna Eyeglass diagnostics: igls admin health, igls appliance report, the DR Dashboard and Support Backup, from Superna's 2.15.1 documentation."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# Superna Eyeglass — Diagnostics

<div class="kb-summary">
Diagnostic tools for Superna Eyeglass Disaster Recovery Edition: igls admin health and version, the appliance report, DR Dashboard details and Support Backup log archives.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Earlier versions of this page used igls commands that don't exist; they've been removed.

```mermaid
flowchart LR
    A["igls admin health"] --> B["igls admin version"] --> C["igls appliance report"] --> D["Support Backup"]
```

## Steps

1. `igls admin health`, expecting `{"success": true}`.
2. `igls admin version` for the versions to quote to Superna.
3. `igls appliance report`, then open `https://<eyeglass-address>/report/`.
4. On the DR Dashboard, open the Warning or Error item for its detail.
5. Make a **Support Backup** (web interface, About/Contact icon, Backup tab) for Superna Support.

Don't run `igls appliance rediscover` unless Superna Support asks.

## Verify resolution

- The cause is found in the report or dashboard and fixed

---

## See also

- [Superna Eyeglass — Common Issues](../common-issues/)
- [Superna Eyeglass — Escalation](../escalation/)
- [Superna Eyeglass — Health Checks](../../operations/health-checks/)
