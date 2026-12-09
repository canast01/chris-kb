---
description: "Superna Eyeglass troubleshooting: appliance health, the appliance report, readiness errors and support logs, from Superna's 2.15.1 documentation."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# Superna Eyeglass — Troubleshooting

<div class="kb-summary">
Troubleshooting Superna Eyeglass Disaster Recovery Edition: checking the appliance, reading the appliance report, fixing DR readiness warnings, and sending support logs to Superna.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Make a Support Backup before changing anything.

```mermaid
flowchart LR
    S["Symptom"] --> H["igls admin health"] --> R["igls appliance report"] --> D["DR Dashboard detail"] --> E["Superna Support"]
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- Health returns success and the DR Dashboard is OK again
