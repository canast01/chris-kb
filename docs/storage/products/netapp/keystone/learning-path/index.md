---
tags:
  - learning-path
  - netapp
description: "The order to read the Keystone pages, from how the service works to troubleshooting."
---
# NetApp Keystone — Learning Path

<div class="kb-summary">
The order to read the Keystone pages, from how the service works to troubleshooting.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

architecture: "Architecture" {shape: rectangle}
setup: "Setup" {shape: rectangle}
operations: "Operations" {shape: rectangle}
security: "Security" {shape: rectangle}
troubleshooting: "Troubleshooting" {shape: rectangle}

architecture -> setup
setup -> operations
operations -> security
security -> troubleshooting
```

## Stage 1 — Architecture

**Goal:** understand the service, and who does what in your agreement.

- [How It Works](../architecture/how-it-works/): how it's run, how usage is collected and billing
- [Service Levels](../service-levels/): performance and availability targets
- [Design Standards](../architecture/design-standards/): planning capacity and naming volumes
- [Integrations](../architecture/integrations/): dashboards, the API and ITSM tools
- [Lifecycle](../lifecycle/): renewals, capacity changes and moving data

## Stage 2 — Deployment

**Goal:** set up and secure the Collector.

- [Ports](../architecture/ports/): firewall rules to check
- [Install & Upgrade](../operations/install-upgrade/): requirements, setup and updates

## Stage 3 — Operations

**Goal:** check usage and health, and plan changes safely.

- [Health Checks](../operations/health-checks/): start with these
- [Usage Reporting](../usage-reporting/): usage, burst and invoices
- [Procedures](../operations/procedures/): reports, requests and maintenance
- [CLI Reference](../operations/cli-reference/): Collector commands
- [Scripts](../operations/scripts/): what the read-only scripts check
- [Backup & Restore](../operations/backup-restore/): protecting data and rebuilding the Collector

## Stage 4 — Security

**Goal:** limit access and private data.

- [Security](../security/): who does what, the Collector, privacy and access

## Stage 5 — Troubleshooting

**Goal:** find the cause safely, and know when to call NetApp.

- [Troubleshooting](../troubleshooting/): start here
- [Common Issues](../operations/common-issues/): Collector, usage and billing problems
- [Known Issues](../troubleshooting/known-issues/): limits and problems listed by NetApp
- [Vendor Support](../vendor-support/): how to open a case

---

## See also

- [Keystone — Deploy](../../deploy/)
