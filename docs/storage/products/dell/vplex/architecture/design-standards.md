---
tags:
  - architecture
  - dell
description: "Dell VPLEX design standards: naming, storage views, zoning, Metro requirements (5 ms RTT, Cluster Witness, detach rules) and a go-live checklist with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Standards

<div class="kb-summary">
Design standards for Dell VPLEX: naming conventions, storage view and zoning policy, Metro requirements (5 ms WAN limit, Cluster Witness in a third failure domain, detach rules), and a go-live checklist using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide. Limits for your version come from Dell's release notes.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Standards](../../../../../assets/storage-dell-vplex-architecture-design-standards.svg)

## Before you begin

These are **house standards**, plus facts from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2,
Rev. A00, April 2026) and **6.2 SP2 P1 release notes**. Configuration limits (volumes, devices, consistency
groups) depend on the version and hardware (VS2 or VS6): check them in the release notes, or with
`health-check --limits`.

## Sizing

| Area | Standard |
|---|---|
| Limits | Stay well below the limits in the release notes and `health-check --limits` |
| Back-end load | The arrays still do the work: size their performance for everything VPLEX sends them |
| Metro WAN | Round-trip time within the 5 ms limit in the guide's configuration limits; bandwidth for peak writes at either site, with headroom |
| Front-end ports | Spread hosts across directors; each storage view uses ports on more than one director |

## Naming Conventions

House convention (VPLEX doesn't require it):

| Object | Format | Example |
|---|---|---|
| Virtual volume | `vv-<app>-<env>-<nn>` | `vv-oracle-prod-01` |
| Local device | `ld-<app>-<env>-<nn>` | `ld-oracle-prod-01` |
| Distributed device | `dd-<app>-<env>-<nn>` | `dd-oracle-prod-01` |
| Consistency group | `cg-<app>-<env>` | `cg-oracle-prod` |
| Storage view | `sv-<hostname>` | `sv-esxi-prod-04` |
| Initiator port | `<hostname>-hba<n>` | `esxi-prod-04-hba0` |

Use lowercase letters, digits and hyphens; environment codes `prod`, `nonprod`, `dev`, `dr`.

## Metro Standards

| Requirement | Detail |
|---|---|
| WAN latency | Within the 5 ms round-trip limit, tested under load |
| WAN paths | At least two independent paths; check with `connectivity validate-wan-com` |
| Cluster Witness | In a third failure domain with separate power and network (release notes); connected by VPN to both management servers |
| Detach rules | Every consistency group has a deliberate rule (`consistency-group set-detach-rule winner`), agreed with the application owners |
| Consistency groups | Volumes that must stay consistent together are in one group |
| Link-outage runbook | The choose-winner and resume-at-loser steps in [Procedures](../operations/procedures.md#metro-inter-cluster-link-outage) are rehearsed |

## Build Baseline

- **Storage views:** one per host or host cluster; ports on more than one director; only the volumes the host needs.
  `export storage-view checkconfig` must be clean
- **Zoning:** separate back-end (VPLEX to arrays) and front-end (hosts to VPLEX) zones; hosts never zoned to the
  arrays' VPLEX ports
- **Back-end paths:** each storage volume reachable from every director through 2 or more back-end ports and 2 or more
  array ports (`connectivity validate-be`)
- **Metadata:** meta-volume backups set up with `configuration metadata-backup`
- **Monitoring:** call-home tested (`notifications call-home test`); SNMP set up if you use it
- **Management network:** management server or MMCS on a restricted network

## Go-Live Checklist

```text
VPlexcli:/> health-check --full
VPlexcli:/> cluster status
VPlexcli:/> validate-system-configuration
VPlexcli:/> connectivity validate-be -d
VPlexcli:/> connectivity validate-wan-com
VPlexcli:/> export storage-view checkconfig
VPlexcli:/> consistency-group summary
VPlexcli:/> ll /cluster-witness
```

- [ ] Every command above is clean (skip the WAN and Witness checks on a Local)
- [ ] Hosts see their volumes on all expected paths
- [ ] Naming convention applied, and the CMDB records host, view and volume mappings
- [ ] Call-home tested, and Dell has the current service password
- [ ] The operations team knows the daily [Health Checks](../operations/health-checks.md) routine

---

## See also

- [Vplex — How It Works](../how-it-works/)
- [Vplex — Integrations](../integrations/)
- [Vplex — Deploy](../../deploy/)
