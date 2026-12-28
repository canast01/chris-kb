---
tags:
  - operations
description: "How to check that every ESXi host sees its storage through all expected paths."
---
# Storage Path Validation Runbook

<div class="kb-summary">
Check after SAN, array, cabling or host work that every host still has all its paths.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

h: "ESXi host"
a1: "Adapter 1"
a2: "Adapter 2"
f1: "Switch A"
f2: "Switch B"
c1: "Array port 1"
c2: "Array port 2"
l: "Datastore"

h -> a1 -> f1 -> c1 -> l
h -> a2 -> f2 -> c2 -> l
```

**One working path is enough for a green datastore.** So the datastore looks fine while half the paths are gone. Count the paths.

## Before you begin

- **Know the right number.** Take it from your design, or from a healthy host
- **Access:** vCenter, and SSH to the hosts
- **Use it on SAN and iSCSI storage.** vSAN and NFS work differently

## Step 1: Save the state before the work

Run this on each host, before **and** after:

```bash
esxcli storage core path list > /tmp/paths-$(hostname)-$(date +%Y%m%d-%H%M).txt
esxcli storage core path list | grep -c 'State: active'
esxcli storage core path list | grep -c 'State: dead'
```

Compare the numbers. Dead must be `0`. Command reference: [ESXCLI storage reference](https://developer.broadcom.com/xapis/esxcli-command-reference/latest/namespace/esxcli_storage.html).

## Step 2: Check one datastore

1. Select the datastore, then **Configure → Connectivity and Multipathing**.
2. Select a host, and look at **Paths**.

| State | Meaning |
|---|---|
| **Active (I/O)** | In use |
| **Standby** | Ready, used if the active path fails. Normal on some arrays |
| **Disabled** | Somebody switched it off |
| **Dead** | Broken. Find out why |

## Step 3: Check the path policy

```bash
esxcli storage nmp device list
```

Compare `Path Selection Policy` and `Storage Array Type` with your **array vendor's** guide. The right policy depends on the array. It must be the same on every host.

## Step 4: Missing or dead paths

| You see | Look at |
|---|---|
| All paths of one adapter are gone | Cable, optic, switch port, adapter |
| One path on every host is gone | Array port, zoning |
| One host sees nothing | Zoning, host group or LUN mapping on the array |
| Paths are fixed, but the host doesn't show them | Rescan: `esxcli storage core adapter rescan --all` |

## If all paths are down

| State | Meaning | Then |
|---|---|---|
| **APD** (all paths down) | The storage is gone, maybe for a short time | The host waits 140 seconds by default, then stops its own requests. VMs keep trying |
| **PDL** (permanent loss) | The array says that the device is gone for good | The host closes all I/O. HA can restart the VMs elsewhere |

!!! danger "Before you remove a LUN"
    Move the VMs, **unmount** the datastore and **detach** the device on **every** host. Only then remove it on the array. Otherwise you cause this problem yourself.

See [Scenario: datastore not accessible](../../topics/scenarios/storage-apd-datastore-inaccessible.md).

## Verify

- [ ] Every host has the expected number of paths, and no dead ones
- [ ] The policy is the same on all hosts
- [ ] No new storage events or alarms
- [ ] VMs read and write with normal latency

Source: "Understanding Multipathing and Failover" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

## See also

- [Datastore inventory](../../reference/inventory/datastore-inventory.md)
- [Decision tree: storage latency](../../reference/quick-reference/decision-tree-storage-latency.md)
- [Runbooks](index.md)
