---
tags:
  - security
  - vmware
  - vsphere-replication
description: "How to protect replication traffic, encrypted VMs, certificates and replica storage."
---
# vSphere Replication — Encryption

<div class="kb-summary">
How to protect replication traffic, encrypted VMs, certificates and replica storage.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_the_replication_mode: "Check the replication mode" {shape: rectangle}
check_both_sites_certificates: "Check both sites certificates" {shape: rectangle}
check_key_access: "Check key access" {shape: rectangle}
test_one_vm: "Test one VM" {shape: rectangle}
check_recovery: "Check recovery" {shape: rectangle}

check_the_replication_mode -> check_both_sites_certificates
check_both_sites_certificates -> check_key_access
check_key_access -> test_one_vm
test_one_vm -> check_recovery
```

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## Replication Traffic

| Setup | Encryption |
|---|---|
| **Enhanced** | Network encryption is required |
| Legacy with encryption turned on | Uses TLS 1.2 and certificate authentication. Uses port 32032 |
| Legacy without encryption | **Not encrypted.** Uses port 31031 |
| Encrypted VM | Network encryption turns on automatically and **can't be turned off** |

For Enhanced replication, source hosts need access to the target hosts in the cluster with
the target datastore. Use [the correct ports](../architecture/ports.md#enhanced-replication).
Network encryption **doesn't encrypt the files stored at the target**. See
[network encryption](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/network-encryption-of-replication-traffic.html).

## Encrypted VMs

Check the source and recovery sites' encryption policies and key providers **before**
replicating the VM. With a native key provider, both sites need the **same provider ID**.
The replica datastore must be accessible to a host in a vCenter cluster. Check license and
version requirements too.

Test whether the **recovery site can get the key while the source site is down**. Back up
and protect each key provider using its guide. If the key is lost, the VM data may be lost
too. See [encrypted VMs](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/replicating-encrypted-virtual-machines.html).

## Target Storage

Use the storage or VM encryption required by your company. Check encryption on **all target
disks and retained snapshots**, and limit who can read or copy their files. Don't assume
that network encryption or datastore names prove this.

## Certificates

Use the appliance's supported management page and certificate steps. Check the name, CA,
expiry date, fingerprint, time and each connected component. Keep the private key protected.
**Don't send it in a REST command, use `curl -k` or edit nginx settings on the appliance.**

## Verify

- The expected replications use encryption, including Enhanced and encrypted VMs
- All required recovery keys can be reached if the source site is offline
- Every site connection and replication still works after a certificate change
- A safe recovery test opens the right test VM and data. Cleanup works too

---

## See also

- [vSphere Replication — Hardening](../hardening/)
- [vSphere Replication — Health Checks](../../operations/health-checks/)
