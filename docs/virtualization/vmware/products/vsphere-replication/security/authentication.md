---
tags:
  - security
  - vmware
  - vsphere-replication
description: "How to protect vSphere Replication accounts, site connections and certificates."
---
# vSphere Replication — Authentication

<div class="kb-summary">
How to protect vSphere Replication accounts, site connections and certificates.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — Authentication](../../../../../assets/virtualization-vmware-vsphere-replication-security-authentic.svg)

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## User Sign-In

Use each user's vCenter account with the right replication role. Don't use or share
`administrator@vsphere.local` for daily work. Keep the appliance's admin account separate,
protect it in a vault and change its password using your version's steps.

## Site Connections

Before you approve a site connection, compare **certificate fingerprints through a second,
trusted channel**. Don't accept a changed certificate just to make an error disappear. A
new certificate, name or account can affect the connection, so test after each change.

Don't break and recreate the site pair as the first fix. Save the settings and errors, check
the current guide, and ask Broadcom Support if you're unsure. Recreating a pair can affect
replications and recovery plans.

## Replication Certificates

With network encryption on, vSphere Replication uses TLS 1.2 and **mutual certificate
authentication**. Keep the certificates valid and the ports open. Check every replication
after a change. Don't turn off checks on either side. See
[network encryption](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/network-encryption-of-replication-traffic.html).

## REST API Sign-In

Use the sign-in method in the **API reference for your version**, with a limited account and a
valid certificate. The old `/authentication/token` address and token timeout had no
confirmed source. Don't put passwords or tokens in commands, scripts or logs.

## After a vCenter Change

Before you change the vCenter name, IP address or certificate, check the **vSphere
Replication and Site Recovery** steps too. Plan downtime, use the supported order and check
both site connections afterwards. Don't keep re-registering appliances to see what works.

---

## See also

- [vSphere Replication — Access Control](../access-control/)
- [vSphere Replication — Hardening](../hardening/)
