---
tags:
  - learning-path
  - powercli
  - vmware
description: "A suggested order for learning VCF PowerCLI, from connections to troubleshooting."
---
# VMware PowerCLI — Learning Path

<div class="kb-summary">
A suggested order for learning VCF PowerCLI, from connections to troubleshooting.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: right

S1: "Architecture" {shape: rectangle}
S2: "Deploy" {shape: rectangle}
S3: "Operations" {shape: rectangle}
S4: "Security" {shape: rectangle}
S5: "Troubleshoot" {shape: rectangle}

S1 -> S2
S2 -> S3
S3 -> S4
S4 -> S5
```

## Stage 1 — Architecture
**Goal**: Understand how PowerCLI modules map to vSphere API objects and how the session model works across multiple vCenter connections.
**Read in this order**:
- [How It Works](../architecture/how-it-works/) — module structure , connections, objects and long-running tasks
- [Architecture](../architecture/) — an overview of modules and integrations
- [Integrations](../architecture/integrations/) — how to find the right commands for other products

**Why first**: PowerCLI's multi-server session model and object pipeline behaviour differ from typical PowerShell patterns; understanding them prevents silent scope errors when scripting across multiple vCenters.

---

## Stage 2 — Deployment
**Goal**: Install PowerCLI correctly on jump hosts and CI/CD runners, with certificate handling and credential storage configured.
**Read**:
- [Deploy](../deploy/) — installing `VCF.PowerCLI`, and making a safe first connection
- [Install & Upgrade](../operations/install-upgrade/) — moving from `VMware.PowerCLI`, updates and testing

**Why second**: Certificate trust and module version decisions affect every script that runs in the environment; keep `InvalidCertificateAction` set to `Fail`.

---

## Stage 3 — Operations
**Goal**: Write and maintain production-quality PowerCLI scripts for VM management, reporting, and bulk operations.
**Read in this order**:
- [Health Checks](../operations/health-checks/) — a read-only check that reports UNKNOWN if it can't get the data
- [CLI Reference](../operations/cli-reference/) — common commands, with the ones that make changes marked
- [Procedures](../operations/procedures/) — checking each target before you change it
- [Backup & Restore](../operations/backup-restore/) — read-only exports, and why they aren't backups
- [Scripts](../operations/scripts/) — the tested, read-only health check and a VM list

**Why third**: Scripting for bulk operations requires knowing the object model and pipeline behaviour from Stage 1; a command can change more objects than you expect if you don't check its targets first.

---

## Stage 4 — Security
**Goal**: Store credentials securely, restrict script execution scope, and audit PowerCLI session usage.
**Read**:
- [Access Control](../security/access-control/) — reviewing access and creating a real read-only role
- [Authentication](../security/authentication/) — signing in, certificates and protecting passwords
- [Encryption](../security/encryption/) — planning vSAN, VM and key changes safely
- [Hardening](../security/hardening/) — protecting computers, scripts and accounts

**Why fourth**: Credential management is a common PowerCLI security failure; use a vault, and keep passwords out of scripts and logs.

---

## Stage 5 — Troubleshooting
**Goal**: Diagnose connection failures, cmdlet errors, and performance issues in PowerCLI scripts running in production.
**Read**:
- [Common Issues](../troubleshooting/common-issues/) — connection, module, access and timeout problems
- [Diagnostics](../troubleshooting/diagnostics/) — collecting errors and testing read-only commands
- [Escalation](../troubleshooting/escalation/) — what to collect and protect before you contact Broadcom

**Why last**: Troubleshooting makes most sense once you know the normal operating state.

---

## See also

- [PowerCLI — Deploy](../deploy/)
- [PowerCLI — Procedures](../operations/procedures/)
- [PowerCLI — Common Issues](../troubleshooting/common-issues/)
