---
tags:
  - vsphere-replication
  - networking
  - firewall
  - ports
  - dr
  - vsphere
description: "The ports for legacy and Enhanced vSphere Replication, and how to check them."
---
# vSphere Replication — Ports and Network Requirements

<div class="kb-summary">
The ports for legacy and Enhanced vSphere Replication, and how to check them.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

find_your_version_and_mode: "Find your version and mode" {shape: rectangle}
check_source_and_target: "Check source and target" {shape: rectangle}
allow_only_needed_traffic: "Allow only needed traffic" {shape: rectangle}
test_each_path: "Test each path" {shape: rectangle}
check_replication: "Check replication" {shape: rectangle}

find_your_version_and_mode -> check_source_and_target
check_source_and_target -> allow_only_needed_traffic
allow_only_needed_traffic -> test_each_path
test_each_path -> check_replication
```

## Before you begin

This page covers **8.x and 9.0.x** using [Broadcom's port list](https://knowledge.broadcom.com/external/article/312798/port-numbers-that-must-be-open-for-vsphe.html). Check the port list for your
**exact version**, and include both sites. Don't use 44046 rules from old pages. It isn't
in the port list we checked, so confirm that you don't use a rule before you remove it.

## Replication Traffic

| Port | Direction | Purpose |
|---|---|---|
| TCP 31031 | Source ESXi → target vSphere Replication server | Initial and ongoing **legacy** replication |
| TCP 32032 | Source ESXi → target vSphere Replication server | **Encrypted legacy** replication |
| TCP and UDP 902 | Target-site replication server → target-site ESXi hosts | Replication traffic within the target site |

Replication goes to the server assigned to that replication, which may be an **extra
server**, not the main appliance.

### Enhanced Replication

Enhanced sends data **directly between hosts**, not through the appliance:

| Port | From | To |
|---|---|---|
| TCP 31031 and 32032 | ESXi hosts running the replicated VMs | ESXi hosts in the cluster with the **target datastore** |

To reprotect VMs with Site Recovery, open both ports in **both directions**. The VRMS also
needs direct access to the management networks of the source and target hosts. Check the
port list and guide for the **exact ports** this needs. See
[Enhanced replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/enhanced-vsphere-replication.html).

## Management Traffic

| Port | Path or use |
|---|---|
| TCP 5480 | Admin browser → appliance management page |
| TCP 80 and 443 | Appliance → local and remote vCenter |
| TCP 80 | Target-site replication server → ESXi hosts at that site, before the first copy |
| TCP 8043 | **8.x only:** vCenter → appliance, and between the sites' VRMS servers |
| TCP 8123 | Appliance or VRMS → extra replication servers |
| TCP 10443 | Web client at the primary site → remote vCenter, to list target datastores |

This isn't every port. Site Recovery, cloud connections, outside services and upgrades can
need more. Check [Broadcom's port list](https://knowledge.broadcom.com/external/article/312798/port-numbers-that-must-be-open-for-vsphe.html) for the full list and each direction.

## Firewall Changes

Match the **exact source, destination, direction and replication mode**. Don't copy firewall
commands onto the appliance. They can block vCenter, the other site or replication, and
upgrades may overwrite them.

## Verify

Test each path from the **system that uses it**, with the method in Broadcom's port list. An
open TCP port doesn't prove that replication or the return path works. Check the network,
certificates, replication status and latest replica time afterwards.

---

## See also

- [vSphere Replication — Architecture](../how-it-works/)
- [SRM — Ports](../../srm/architecture/ports.md)
- [ESXi — Ports](../../esxi/architecture/ports.md)
