---
tags:
  - security
  - srm
  - vmware
description: "What encrypted VMs need before they can be recovered, and the SRM certificate rules."
---
# SRM — Encryption

<div class="kb-summary">
What encrypted VMs need before they can be recovered, and the SRM certificate rules.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "List encrypted VMs" {shape: rectangle}
s2: "Check keys at both sites" {shape: rectangle}
s3: "Check access if the protected site is down" {shape: rectangle}
s4: "Check certificate expiry" {shape: rectangle}
s5: "Run an approved safe test" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

These details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf).

## Encrypted VMs

!!! danger "Without its key, an encrypted VM won't start"
    If the key isn't available at the recovery site, recovery fails when SRM tries to
    power on the VM. **Check this before you need to recover it.**

SRM can protect encrypted VMs with array-based replication or vSphere Replication.

| Key provider | What both sites need |
|---|---|
| External key server (KMS) | A KMS cluster registered with the **same name** at both sites |
| vSphere Native Key Provider | A provider at both sites, with **matching provider IDs** |

Native Key Provider needs vSphere 7.0 Update 3 or later, and the 9.0 guide says it also
needs the Enterprise+ edition. Replica disks must be on datastores that at least one host
in a vCenter cluster can access.

Check these at **both sites**:

1. Every key the protected VMs need is available. Matching names alone don't prove this.
2. The recovery site can get its keys **when the protected site is down**.
3. Key backups are stored securely, and their restore steps have been tested.
4. An approved [safe recovery test](../operations/procedures.md#safe-recovery-test) can
   start the encrypted VMs.

## Certificates

All the appliance's services share one certificate, on the proxy in front of them. The
default self-signed certificate **expires five years after the appliance first starts**.
Record the date and plan its replacement early.

A custom certificate must meet these rules:

- A PKCS#12 file with a matching private key of at least **2048 bits**
- A password of **31 characters or fewer**
- Signed with **SHA256 or stronger**
- Valid now, with both **serverAuth** and **clientAuth** in its extended key usage
- **Not** the root of a trust chain
- Matches the SRM server's address. Use its full name (FQDN) in the Subject Alternative
  Name. IPv6 addresses aren't supported
- A Subject Name that isn't empty and has fewer than 4096 characters

SHA-1 is off by default. Don't turn it on to avoid replacing a certificate.

Before you change it, read the guide's steps for your version, and make sure no recovery,
test, cleanup or reprotect is running. Check the site pair from **both sites** afterwards.

---

## See also

- [SRM — Hardening](../hardening/)
- [SRM — Health Checks](../../operations/health-checks/)
