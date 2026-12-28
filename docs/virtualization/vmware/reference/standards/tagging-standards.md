---
tags:
  - reference
  - vmware
description: "Example vSphere tags: which categories every VM needs, one tag or many, and how to find VMs without tags."
---
# vSphere Tagging Standards

<div class="kb-summary">
Tags say who owns a VM, how important it is and how it's backed up. Every VM needs the first four.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: right

a: "New VM"
b: "Four tags"
c: "Backup job\nfinds it"
d: "Owner is known"
e: "Reports and\nalerts work"

a -> b
b -> c
b -> d
b -> e
```

## Categories

| Category | Example tags | Tags per object | Needed? |
|---|---|---|---|
| **Owner** | `team-web`, `team-data` | One | Yes |
| **Environment** | `prod`, `test`, `dev`, `dr` | One | Yes |
| **Criticality** | `high`, `normal`, `low` | One | Yes |
| **Backup** | `gold`, `silver`, `bronze`, `none` | One | Yes |
| **Application** | `webshop`, `payroll` | Many | Optional |
| **Patch group** | `week-1`, `week-2` | One | Optional |
| **Rules** | `pci`, `gdpr` | Many | Optional |

**Start with "One tag".** You can change it to "Many tags" later, but **not back** ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).

## Rules

- Add the tags **when you create the VM**, best with a script or a template form
- Only a few people may create new tags. Otherwise you soon have `prod`, `Prod` and `production`
- **An end date isn't a tag.** Use a custom attribute or your inventory for it
- Don't put secrets in tags. Everyone with read rights sees them

!!! warning "A tag can switch something on or off"
    If backup jobs use tags, a wrong tag means **no backup**. Test it, and check for VMs without a tag.

**vCenter tags aren't NSX tags.** NSX firewall groups use tags that you set in NSX.

## Find VMs without a tag

This only reads:

```powershell
$cat = 'Backup'
$tagged = Get-VM | Get-TagAssignment -Category $cat | ForEach-Object { $_.Entity.Id }
Get-VM | Where-Object { $tagged -notcontains $_.Id } | Select-Object Name, Folder
```

Run it every week. Send the list to the owners.

## See also

- [Backup standards](backup-standards.md)
- [Naming standard](naming-standard.md)
