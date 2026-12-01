---
tags:
  - netbackup
  - operations
description: "Install & Upgrade reference covering Release Cadence, Upgrade Order, Migration: Physical Master to Appliance, License Lifecycle."
---
# NetBackup — Install & Upgrade

<div class="kb-summary">
Install & Upgrade reference covering Release Cadence, Upgrade Order, Migration: Physical Master to Appliance, License Lifecycle.

*Applies to: NetBackup 11.x*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
release_cadence: "Release Cadence" {shape: rectangle}
upgrade_order: "Upgrade Order" {shape: rectangle}
migration_physical_master_to_applian: "Migration: Physical Master to Appliance" {shape: rectangle}
license_lifecycle: "License Lifecycle" {shape: rectangle}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> release_cadence
release_cadence -> upgrade_order
upgrade_order -> migration_physical_master_to_applian
migration_physical_master_to_applian -> license_lifecycle
license_lifecycle -> verify
verify -> validate
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Release Cadence

Cohesity (formerly Veritas) publishes GA and end-of-support-life (EOSL) dates for each NetBackup release in the SORT EOSL matrix. In the matrix, feature releases (for example 11.1, 11.2) have EOSL three years after GA, while maintenance releases such as 11.1.0.2 and 11.0.0.1 have later EOSL dates.

| Version | GA | EOSL |
|---|---|---|
| 11.2.0.1 | 2026-09-08 | To be determined |
| 11.2 | 2026-05-28 | 2029-05-28 |
| 11.1.0.2 | 2026-02-23 | 2031-11-24 |
| 11.0.0.1 | 2025-08-12 | 2031-03-18 |
| 10.5.0.1 | 2025-01-22 | 2030-09-30 |

Source: [SORT EOSL matrix](https://sort.veritas.com/cohesity/eosl/show_matrix) (product "NetBackup - Enterprise Server"). Full list: [Release Notes](../../release-notes.md).

## Upgrade Order

### Upgrade Dependency Chain

## Migration: Physical Master to Appliance

Migrating from physical NetBackup installation to a NetBackup appliance requires catalog migration — do NOT upgrade and migrate in the same maintenance window:

1. Deploy appliance with matching NetBackup version
2. Migrate the catalog: take a catalog backup (`bpbackupdb -p <catalog-policy> -s <schedule>`) and recover it on the new primary with `bprecover`, following the vendor's catalog recovery procedure
3. Redirect media servers to new master
4. Decommission old master only after 24-48 hours validation

## License Lifecycle

Track license types:
- **APTARE/IT Analytics licenses**: annual subscription
- **Capacity-based licensing**: TB under management; audit monthly
- **Cohesity support contract**: align renewal with SORT lifecycle dates

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Netbackup — Deploy](../../deploy/)
