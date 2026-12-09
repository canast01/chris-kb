---
tags:
  - architecture
  - dell
description: "Dell VPLEX integrations: back-end arrays, hosts and vSphere, RecoverPoint, call-home and SNMP, with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide; check Dell's support matrix for supported versions."
---
# Dell VPLEX — Integrations

<div class="kb-summary">
How Dell VPLEX connects to the systems around it: back-end arrays it virtualises, hosts and VMware vSphere through storage views, RecoverPoint, and notifications (call-home and SNMP), with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide. Supported versions come from Dell's support matrix.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Integrations](../../../../../assets/storage-dell-vplex-architecture-integrations.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Which arrays, switches, host operating systems and vSphere versions are supported
depends on your GeoSynchrony version: check Dell's VPLEX support matrix (E-Lab) before you plan anything.

## Back-End Storage Arrays

VPLEX virtualises LUNs from back-end arrays. They're zoned to the VPLEX back-end ports, then claimed as **storage
volumes**.

```text
VPlexcli:/> ll /clusters/cluster-1/storage-elements/storage-arrays
VPlexcli:/> array re-discover -a <storage-array> -c cluster-1
VPlexcli:/> array claim -s <storage-array>
VPlexcli:/> storage-volume summary
VPlexcli:/> connectivity validate-be -d
```

Dell's guide lists arrays that support **auto-naming** when claiming (including Symmetrix/VMAX, CLARiiON/VNX and
XtremIO); other arrays need a mapping file. Each storage volume should be reachable from every director through 2 or
more back-end ports and 2 or more array ports.

## Hosts and VMware vSphere

Hosts see VPLEX **virtual volumes** through **storage views**; see [Access Control](../security/access-control.md).
For ESXi, follow Dell's host connectivity guide for multipathing settings, and rescan storage after changes. In a
Metro, the same distributed volume can be used at both sites, so vSphere clusters can stretch across them; plan the
detach rules and Cluster Witness with that in mind.

## RecoverPoint

VPLEX works with RecoverPoint for replication. The CLI has a `/recoverpoint` context and RecoverPoint fields (RP type,
RP role) on volumes. Dell's guide notes that after changing a VPLEX consistency group's detach rule, you should wait 2
minutes before creating or changing a RecoverPoint consistency group. See the [RecoverPoint](../../recoverpoint/index.md)
section for RecoverPoint itself.

## Unisphere for VPLEX

The web interface runs on the management server and covers the same objects as the CLI. Use HTTPS, and see
[Hardening](../security/hardening.md) for certificates.

## Notifications

| Task | Command |
|---|---|
| Test call-home | `notifications call-home test` |
| Show call-home settings | `ll /notifications/call-home` |
| Create an SNMP trap destination | `notifications snmp-trap create` (see the guide for its options) |
| SNMP agent | `snmp-agent configure`, `snmp-agent status` |

Call-home and System Reporting (SYR) are usually set up during EZ-Setup (`configuration system-setup`).

---

## See also

- [Vplex — How It Works](../how-it-works/)
- [Vplex — Design Standards](../design-standards/)
