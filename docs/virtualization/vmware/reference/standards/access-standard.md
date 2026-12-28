---
tags:
  - reference
  - vmware
description: "Example access standard for vSphere: groups, roles, service accounts, lockdown mode, emergency access and reviews."
---
# Access Standard

<div class="kb-summary">
Who gets access to vSphere, how much, and how you check it. Give rights to groups, and as few as possible.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "Someone needs access"
b: "Request, with a reason"
c: "Owner approves"
d: "Add the person to\na directory group"
e: "The group has a role\non a folder or cluster"
f: "Review every\n3 months"

a -> b -> c -> d -> e -> f
```

## Rules

- **Everyone uses their own account.** Shared accounts are only for emergencies
- **Give roles to groups**, not to single people
- **Give rights only where they are needed**, for example on one folder. Broadcom advises the same ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf))
- **Admins have a second account** for admin work, with multi-factor sign-in
- **Manage hosts through vCenter**, not directly

## Roles

Start from the roles that vCenter has. Copy one if you need to change it.

| Group (example) | Role | Where |
|---|---|---|
| `grp-vsphere-admins` | Administrator. Keep this group **very small** | Top level |
| `grp-vsphere-operators` | Your own role, with only what they need | Clusters they manage |
| `grp-vsphere-vm-users` | Virtual machine power user (sample) | Their VM folder |
| `grp-vsphere-readonly` | Read-only | Where needed |

**Don't use global permissions as the normal way.** They reach every vCenter and also things such as tags. Use them only when someone needs exactly that.

**Propagate** passes the rights on to everything below. That's often what you want on a folder. On the top level, it gives rights on everything.

## Service accounts

- One account for each product, so that you can see and stop each one
- Only the rights from **the vendor's own list**
- No normal login by people
- Password in the vault, with an owner and a date to change it

## ESXi hosts

| Setting | Example rule |
|---|---|
| Lockdown mode | **Normal**, on all production hosts |
| SSH and ESXi Shell | Off. On only for a job, then off again |
| `root` password | Different on each host, in the vault |
| Exception users | As few as possible |

!!! warning "Strict lockdown mode"
    With strict mode, you **can't reach a host at all** if vCenter is down and SSH and the ESXi Shell are off ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).

## Emergency access

When vCenter is down, and you must get on a host:

1. Open an incident, and get the password from the vault.
2. Open the server console (iDRAC, iLO or similar), and log in to the yellow and grey ESXi screen.
3. In normal lockdown mode, turn **lockdown mode off** there first. **SSH alone doesn't let you in**, unless you're an exception user or in the `DCUI.Access` list ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).
4. Do the work, and write down what you did.
5. Turn SSH off and lockdown mode on again. Change the password.

**Test this once a year**, before you need it. Keep a copy of the vault's emergency access outside your VMware environment.

## Reviews

| What | Example |
|---|---|
| Members of admin groups | Every 3 months |
| Service accounts | Every 6 months |
| People who leave or change jobs | The same day |

## See also

- [vCenter access control](../../products/vcenter/security/access-control.md)
- [ESXi access control](../../products/esxi/security/access-control.md)
- [Login problems](../../operations/troubleshooting/login-access-issue.md)
