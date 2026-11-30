---
tags:
  - security
  - vmware
  - vsphere-replication
description: "How to separate replication, testing and recovery access."
---
# vSphere Replication — Access Control

<div class="kb-summary">
How to separate replication, testing and recovery access.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — Access Control](../../../../../assets/virtualization-vmware-vsphere-replication-security-access-co.svg)

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## Use Broadcom's Roles

vSphere Replication includes roles with specific permissions. Check the exact role and
**which objects it applies to** at both sites:

| Role | Use |
|---|---|
| VRM replication viewer | View replications |
| VRM virtual machine replication user | Manage VM replications, with the matching target datastore access |
| VRM target datastore user | Use the target datastore for replication |
| VRM virtual machine recovery user | Recover VMs. **Keep this separate from daily work** |
| VRM diagnostics | Collect support data |
| VRM administrator | Manage vSphere Replication |

The role names alone don't show everything a user can do. Compare the privileges and scope
with Broadcom's [roles reference](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/vsphere-replication-roles-and-permissions/vsphere-replication-roles-reference.html).

## Keep Test and Recovery Separate

In Site Recovery, permission to **test** a plan doesn't give permission to **run** it. Give
drill users only the Test permission, then check what they can do. vSphere Replication's
**Recover** button is always a real recovery. Give that role only to trained people who need
it. See [test compared with a real recovery](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/differences-between-testing-and-running-a-recovery-plan.html).

## Assign and Review Access

- Use named accounts and groups. Don't share admin accounts
- Limit each role to the sites, VMs, datastores and folders it needs
- Test what each role **can and can't do** in a lab
- Review recovery, stop replication, replica deletion and site pairing access regularly
- Remove temporary access, and check that monitoring still works

Don't copy custom privilege names from another version. If a role is missing a needed
permission, check Broadcom's reference rather than adding Administrator access.

## Protect the Appliance

Limit the management page to approved admin computers. Keep SSH off unless an approved
support task needs it. Keep passwords in a vault.

---

## See also

- [vSphere Replication — Authentication](../authentication/)
- [vSphere Replication — Hardening](../hardening/)
