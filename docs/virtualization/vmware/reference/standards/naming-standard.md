---
tags:
  - reference
  - vmware
description: "Example names for VMs, hosts, clusters, datastores, networks and templates in vSphere."
---
# Naming Standard

<div class="kb-summary">
Names that tell you what something is. Pick one pattern, and use it everywhere.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: right

a: "prod\nenvironment"
b: "sql\napp"
c: "01\nnumber"
d: "prod-sql-01"

a -> b -> c -> d
```

## Rules

- Only small letters, numbers and hyphens. **No spaces or underscores**: they cause trouble in DNS and scripts
- Use two digits, such as `01`, so that lists sort well
- **Windows computer names can have 15 characters at most.** Keep VM names short, so that both names can be the same
- Don't put things in a name that change, such as the owner. Use [tags](tagging-standards.md)
- Don't put secrets or customer names in a name

## Patterns

| Object | Pattern | Example |
|---|---|---|
| **VM** | `<env>-<app>-<nn>` | `prod-sql-01` |
| **Host** | `esx-<site>-<nn>` | `esx-syd-01.example.com` |
| **Server console** | `<host>-oob` | `esx-syd-01-oob` |
| **Cluster** | `<site>-<env>-cl-<nn>` | `syd-prod-cl-01` |
| **Datastore** | `ds-<env>-<storage>-<type>-<nn>` | `ds-prod-array1-fc-01` |
| **Distributed switch** | `vds-<site>-<use>-<nn>` | `vds-syd-compute-01` |
| **Port group** | `pg-<vlan>-<use>` | `pg-1001-prod-web` |
| **NSX segment** | `seg-<env>-<use>` | `seg-prod-web` |
| **Folder** | `<env>-<use>` | `prod-databases` |
| **Template** | `tmpl-<os>-<yyyymmdd>` | `tmpl-win2022-20260101` |
| **Snapshot** | `<date>-<change>-<who>` | `20260101-chg1234-anna` |

## Short words

| Part | Values |
|---|---|
| `<env>` | `prod`, `test`, `dev`, `mgmt`, `dr` |
| `<site>` | Three letters, such as `syd`, `mel` |
| `<type>` | `fc`, `iscsi`, `nfs`, `vsan` |

## Changing a name

!!! warning "Renaming can break things"
    Backup jobs, scripts and monitoring may use the name. Check them first.

- **VM:** renaming it in vCenter changes only the name you see. The folder and files keep the old name until you move it with Storage vMotion
- **Host:** its DNS name is part of its certificate and its link to vCenter. Plan this as a change
- **Datastore:** easy, but check your scripts and backup jobs

## Exceptions

Some products need their own names. Write down the name, the reason and who approved it.
