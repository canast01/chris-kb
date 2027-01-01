---
description: "Superna Eyeglass known limits: unsupported OneFS versions, ECS, SyncIQ policy failover limits and MTU without ICMP, from Superna's 2.15.1 documentation."
tags:
  - troubleshooting
  - superna-eyeglass
  - dell
  - known-issues

---
# Superna Eyeglass — Known Issues

<div class="kb-summary">
Known limits of Superna Eyeglass Disaster Recovery Edition 2.15.1 stated in Superna's documentation, and where to find the full list of known issues.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. The issues earlier versions of this page listed couldn't be traced to Superna's documents and have been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Limit"
n_d: "Superna docs"
n_i: "Other issues"
n_r: "Release notes"
n_l -> n_d
n_i -> n_r
```

## Limits From Superna's Docs

| Limit | Details |
|---|---|
| OneFS 9.6.x, 9.4.x and older | Not supported by 2.15.1 |
| Dell ECS | Not supported for DR |
| SyncIQ policy failover | Doesn't manage SPNs; Superna suggests it for NFS with fewer than 30 hosts |
| ICMP blocked | MTU can fall to 536 bytes |
| Appliance restore | Backup and appliance releases must match, unless you use `--anyrelease` for a limited restore |

## Full List

Read the release notes for your version on [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/).

---

## See also

- [Superna Eyeglass — Common Issues](../common-issues/)
- [Dell PowerScale — Known Issues](../../../dell/powerscale/troubleshooting/known-issues.md)
- [Dell PowerScale — Known Issues](../../../dell/powerscale/troubleshooting/known-issues.md)
