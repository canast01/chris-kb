---
tags:
  - commvault
  - operations
description: "Install & Upgrade reference covering Release Cadence, Upgrade Order, CommVault to Commvault Cloud SaaS Migration, EOL Tracking."
---
# Commvault — Install & Upgrade

<div class="kb-summary">
Install & Upgrade reference covering Release Cadence, Upgrade Order, CommVault to Commvault Cloud SaaS Migration, EOL Tracking.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
release_cadence: "Release Cadence" {shape: rectangle}
upgrade_order: "Upgrade Order" {shape: rectangle}
commvault_to_metallic_saas_migration: "CommVault to Commvault Cloud SaaS Migration" {shape: rectangle}
eol_tracking: "EOL Tracking" {shape: rectangle}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> release_cadence
release_cadence -> upgrade_order
upgrade_order -> commvault_to_metallic_saas_migration
commvault_to_metallic_saas_migration -> eol_tracking
eol_tracking -> verify
verify -> validate
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Release Cadence

Commvault ships Long-term support (LTS) and Innovation releases. Current LTS is 11.44 (June 15, 2026, end of life December 15, 2028); current Innovation release is 11.46 (July 15, 2026).

| Release Type | Cadence | Lifespan | Updates |
|---|---|---|---|
| Long-term support (LTS) | Annually | 2.5 years | Monthly bug-fix maintenance releases for the first 2 years, then as needed |
| Innovation | Monthly | 2 months | Monthly innovation releases; bug fixes as needed; access via Release Request Form |

Commvault recommends installing the latest maintenance release within 2 weeks of its release, and moving customers on 11.42 or older to LTS 11.44. When a release reaches end of life, upgrade to the latest LTS release to stay supported.
Source: [Commvault software releases, release types, and release tracks](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html).

## Upgrade Order

### CommVault Upgrade Dependency Chain

Verify in Command Center: Jobs → Active Jobs — confirm no jobs stuck in queued state.

## CommVault to Commvault Cloud SaaS Migration

Metallic, Commvault's SaaS offering, became part of Commvault Cloud in November 2023 ([Commvault blog](https://www.commvault.com/blogs/commvault-cloud-saas-protection)). For moving on-premises protection to the Commvault Cloud SaaS service:
1. Plan the move with your Commvault account team; the exact migration steps depend on the workloads
2. Start new backups in Commvault Cloud before retiring the on-premises copies
3. Decommission on-premises CommServe after retention requirements satisfied

## EOL Tracking

| Item | Action |
|---|---|
| FR version | Alert when within 60 days of EOL; upgrade planning starts 90 days before |
| Windows Server OS (CommServe host) | Align CommServe OS lifecycle with CommVault support matrix |
| SQL Server (CommServe DB) | Track SQL Server EOL; upgrade requires CommVault testing |
| Hyperscale X firmware | Annual review against CommVault recommended firmware versions |

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Commvault — Deploy](../../deploy/)
