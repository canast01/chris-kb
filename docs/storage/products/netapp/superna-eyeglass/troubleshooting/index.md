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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_h: "igls admin health"
n_r: "igls appliance report"
n_d: "DR Dashboard detail"
n_e: "Superna Support"
n_s -> n_h
n_h -> n_r
n_r -> n_d
n_d -> n_e
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- Health returns success and the DR Dashboard is OK again
