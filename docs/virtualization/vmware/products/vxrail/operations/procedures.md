---
description: "VxRail 8.0.x procedures: passwords, iDRAC, DNS and NTP, node removal, reboots, shutdown and external storage, from Dell's documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — Procedures

<div class="kb-summary">
Common VxRail 8.0.x procedures from Dell's guide: change passwords through VxRail Manager, configure iDRAC, change DNS and NTP addresses, remove a node, reboot nodes sequentially, shut down a cluster, and add NFS or iSCSI datastores.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used commands that aren't in Dell's documents; they've been removed. Check
cluster health before any change, and use SolVe Online for hardware procedures.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check health"
n_b: "Change in\nVxRail Manager"
n_c: "Verify health"
n_a -> n_b
n_b -> n_c
```

**Change passwords**

Most default passwords expire after 90 days; change them after deployment (see KB 158231). In the vSphere Client:
**Configure > VxRail > Hosts > EDIT** for ESXi management users (8.0.320 and later), and **VxRail > iDRAC Configuration**
for the iDRAC root user. From 8.0.210 you can rotate VxRail account passwords.

**Configure iDRAC**

On a host, **Configure > VxRail > iDRAC Configuration**.

**Change DNS or NTP**

Dell's guide has separate procedures for upstream DNS (before and from 8.0.210), the DNS server IP and the NTP server IP.

**Remove a node**

Check cluster health and that the remaining nodes have the capacity, CPU and memory. Dell says to generate the removal
procedure in SolVe Online for VxRail (the API has `POST /rest/vxm/v1/cluster/remove-host`). A removed node must be
re-imaged before you add or repurpose it.

**Reboot nodes**

Use VxRail Manager's sequential reboot.

**Shut down the cluster**

Use VxRail Manager's cluster shutdown (or `POST /rest/vxm/v1/cluster/shutdown`). It shuts down VMs and services after
health checks. If a customer-managed vCenter runs on the cluster, you can't use it: shut down manually and follow the
start-up procedure.

**Add datastores**

NFS, or VMFS over iSCSI with two VMkernel adapters and multipathing.

## Verify

- VxRail health is green afterwards

---

## See also

- [VxRail — Health Checks](../health-checks/)
- [VxRail — Common Issues](../../troubleshooting/common-issues/)
- [VxRail — CLI Reference](../cli-reference/)
