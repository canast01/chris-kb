---
tags:
  - srm
  - site-recovery-manager
  - networking
  - firewall
  - ports
  - dr
description: "SRM network connections covered in the 9.0 guide, where to find the full port list, and how to change and check firewall rules safely."
---
# SRM — Ports and Network Requirements

<div class="kb-summary">
The Site Recovery Manager (SRM) network connections covered in Broadcom's 9.0 guide, where to find the full port list, and how to check firewall changes safely.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the port list for your version.*
</div>

```d2
direction: down

s1: "Find your exact version" {shape: rectangle}
s2: "Get the official port list" {shape: rectangle}
s3: "Check source, target and direction" {shape: rectangle}
s4: "Check old rules before removing them" {shape: rectangle}
s5: "Check both sites" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) doesn't list every port. For SRM, it sends
you to [VMware Ports and Protocols](https://ports.broadcom.com/). Choose your **exact
product and version** there before you change a firewall.

!!! warning "Don't reuse port rules from older versions of this page"
    The 9.0 guide text we checked doesn't list SRM ports 9085, 9086 or 8095, but older
    SRM versions may use other ports. **Check what uses a rule before you remove it.**
    Removing one that's in use could break recovery.

## SRM Connections

The 9.0 guide covers these connections:

| Connection | What the guide says |
|---|---|
| SRM appliance services | All run behind a reverse proxy on **port 443** |
| Appliance Management Interface | **Port 5480** |
| SRM → systems at its own site | vCenter, ESXi hosts and storage arrays. Get the ports from each product's list |
| SRM → other site | The SRM server **and** vCenter there. Get the ports from Broadcom's list |
| SRM → VMware cloud services | **HTTPS 443** to `console.cloud.vmware.com` and `api.ds.vmware.com`, to connect to VMware Live Recovery |

The connection between the two sites **must be private**, such as a VPN. Only allow the
systems that need each connection, and limit port 5480 to admin workstations.

## vSphere Replication Connections

The ports, hosts and direction depend on the replication mode. Use these guides:

- [Replication traffic](../../vsphere-replication/architecture/ports.md#replication-traffic)
- [Management traffic](../../vsphere-replication/architecture/ports.md#management-traffic)

## Array-Based Replication

SRM needs to reach the storage arrays at its own site. Get those ports from the
**array vendor's SRA guide**. They may differ from the ports the arrays use to replicate
between sites.

## Change Firewall Rules Safely

1. Make sure no recovery, test, cleanup or reprotect is running.
2. Record the current rules, and get the change approved for **both sites**.
3. Match the **exact source, destination, port and direction**. Add rules before you
   remove old ones, and check what uses each old rule first.
4. Write down how you'll undo the change.

## Verify

Test each connection from the **system that uses it**, not just from your workstation. An
open port doesn't prove that sign-in, certificates, the return path or recovery will work.

After a change, check:

1. The site pair is connected when you view it from **both sites**.
2. Both vCenter connections are working.
3. The storage adapters and arrays, or vSphere Replication, show no new errors.
4. Replication is up to date for the protected VMs.

Don't skip certificate checks to make a test pass. If you see a certificate error, find
out why.

---

## See also

- [SRM — Architecture](../how-it-works/)
- [SRM — Deploy](../../deploy/)
- [SRM — Operations](../../operations/)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [ESXi — Ports](../../esxi/architecture/ports.md)
