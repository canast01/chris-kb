---
description: "Dell InsightIQ standards: deployment choice, sizing, network requirements and a handover checklist, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Standards

<div class="kb-summary">
Standards for building Dell InsightIQ 6.4: deployment choice, sizing and network requirements from Dell's installation guide, and a checklist before handover.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Standards

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Choose Simple\nor Scale"
n_b: "Size datastore"
n_c: "Open ports"
n_d: "Check clusters"
n_e: "Handover"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. The detailed sizing table and checklist are on
[Architecture: Design Standards](../architecture/design-standards.md).

| Area | Standard |
|---|---|
| Deployment | Simple for up to 10 clusters or 252 nodes; Scale for up to 20 clusters or 504 nodes |
| Datastore | Sized for your node count and history; Dell's estimates assume six months |
| Network | One static IP; reach to every cluster; required ports open |
| Clusters | Supported OneFS version; no FIPS or STIG hardening; insightiq user password set |
| Accounts | Administrator password meets Dell's rules; named accounts for people |
| Upgrades | Follow Dell's supported upgrade path; 40 GB free before upgrading to 6.4 |

## Handover Checklist

- [ ] Every cluster shows as connected and collecting
- [ ] Sign-in works through the directory provider, if used
- [ ] Email alerts reach the team
- [ ] Datastore free space is recorded, with a growth estimate
