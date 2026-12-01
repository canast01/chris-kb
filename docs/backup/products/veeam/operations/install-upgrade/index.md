---
tags:
  - operations
  - veeam
description: "Install & Upgrade reference covering Release Cadence, Decommission Procedure."
---
# Veeam — Install & Upgrade

<div class="kb-summary">
Install & Upgrade reference covering Release Cadence, Decommission Procedure.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
release_cadence: "Release Cadence" {shape: rectangle}
decommission_procedure: "Decommission Procedure" {shape: rectangle}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> release_cadence
release_cadence -> decommission_procedure
decommission_procedure -> verify
verify -> validate
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Release Cadence

Veeam ships major versions with several feature releases and cumulative patches (P-releases) in between — for example 12 (2023-02-14), 12.1 (2023-12-05), 12.2 (2024-08-28), 12.3 (2024-12-03), 13 (2025-09-03) and 13.1 (2026-07-29). Check [Veeam KB2680](https://www.veeam.com/kb2680) for the current build.

### Upgrade Component Order

Store the config backup off the Backup Server — it is useless if the server hosting it is lost.

## Decommission Procedure

When retiring a Veeam Backup Server:
1. Export and archive all backup job configuration
2. Migrate retention-period backups to a new repository or archive
3. Un-register all proxies and repositories
4. Deregister vCenter credentials
5. Update CMDB to reflect decommission

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Veeam — Deploy](../../deploy/)
