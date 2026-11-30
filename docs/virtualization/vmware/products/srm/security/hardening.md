---
tags:
  - security
  - srm
  - vmware
description: "How to protect the SRM appliance, its accounts and its recovery plans."
---
# SRM — Hardening

<div class="kb-summary">
How to protect the SRM appliance, its accounts and its recovery plans.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Install security updates" {shape: rectangle}
s2: "Limit administrators" {shape: rectangle}
s3: "Check firewall rules" {shape: rectangle}
s4: "Protect files and recovery plans" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

Each section says whether its advice comes from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) or is extra recovery safety
advice. Get approval for changes, and don't make them during a recovery, test, cleanup or
reprotect.

## Protect the Appliance

Broadcom recommends these steps:

1. Install the latest SRM updates and security patches.
2. Only let administrators access the server, and keep the number of accounts small.
3. Use a firewall to protect the server. Check the [SRM ports](../architecture/ports.md).
4. Follow the VM security advice in the vSphere Security guide.

Security patches are installed by **updating the appliance**. Follow the update guide for
your version.

## Don't Edit Protected Files

| Location | What the guide says |
|---|---|
| `/opt/vmware/srm/conf/extension.xml` | Don't change it. It defines the default roles |
| `/var/lib/srmdb/` | Don't change its configuration files |
| `/opt/vmware/srm/conf/vmware-dr.xml` | Use **Advanced Settings** on the **Site Pair** tab to change system settings |

Don't move or delete **any** SRM configuration file. Treat the
[credential files](authentication.md#stored-credentials) as secrets.

## Protect Recovery Plans

This is extra safety advice, not from the guide's hardening list:

1. Limit who can [run or test recoveries](access-control.md#assign-roles).
2. Review custom steps whenever a plan or script changes, and before every test. They can
   change production.
3. Check [network mappings and firewall rules](../architecture/integrations.md#networks-and-nsx)
   at both sites.
4. Check [encryption keys and certificates](encryption.md) at both sites.

## Logs

The main SRM logs are in `/var/log/vmware/srm/`. The guide says the `vmware-dr` log
**doesn't include security messages** about sign-ins or connections to the other site, so
don't rely on it for a security review. The guide also says the audit service, `auditd`, is
**off by default**. Ask Broadcom Support before you turn it on.

---

## See also

- [SRM — Access Control](../access-control/)
- [SRM — Authentication](../authentication/)
- [SRM — Health Checks](../../operations/health-checks/)
