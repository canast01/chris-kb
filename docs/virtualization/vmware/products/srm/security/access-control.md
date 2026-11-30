---
tags:
  - security
  - srm
  - vmware
description: "Who can manage, test and run SRM recoveries, and which service accounts you must not change."
---
# SRM — Access Control

<div class="kb-summary">
Who can manage, test and run SRM recoveries, and which service accounts you must not change.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "List who needs access" {shape: rectangle}
s2: "Choose the smallest role" {shape: rectangle}
s3: "Assign it at both sites" {shape: rectangle}
s4: "Check access without starting a recovery" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

The role details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf). By default, **vCenter administrators are also
SRM administrators**, so include them when you check who can start a recovery.

## Assign Roles

Use the [SRM roles table](../architecture/integrations.md#vcenter-roles) to choose a role.

1. List who needs to configure SRM, test plans, or run **real recoveries**.
2. Give each group only the access it needs. The **SRM Recovery Administrator** role can
   run both tests and real recoveries.
3. Assign the roles at **both sites**. Check what's below each object before you select
   **Propagate to Children**.
4. You can give each user or group **one role**. If someone needs two, the guide says to
   create a group for each role and add them to both.
5. Check their access at both sites **without starting a test or recovery**.

!!! warning "Test access can still affect production"
    Custom steps can change live systems during a test. Approve every test, and follow
    the [safe test steps](../operations/procedures.md#safe-recovery-test).

## Service Accounts

SRM creates its own service accounts, including one for its web interface. If the sites
don't use Enhanced Linked Mode, pairing creates **another account at each site**.

!!! danger "Don't change SRM service accounts"
    Don't delete or change the roles and permissions of these accounts. SRM and vCenter
    use them to sign in to each other.

---

## See also

- [SRM — Authentication](../authentication/)
- [SRM — Hardening](../hardening/)
