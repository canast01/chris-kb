---
tags:
  - reference
  - vmware
description: "Example snapshot standard: who may create one, for how long, and what must be checked first."
---
# Snapshot Standards

<div class="kb-summary">
Snapshots are a short safety net for a change. They aren't a backup.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: right

a: "Before a change"
b: "Snapshot with\nname and end date"
c: "Change and test"
d: "Delete within\n72 hours"

a -> b -> c -> d
```

## Rules

| Rule | Value |
|---|---|
| Longest time | **72 hours** ([KB 318825](https://knowledge.broadcom.com/external/article/318825)) |
| How many | 1. At most 2 to 3 in a chain ([KB 318825](https://knowledge.broadcom.com/external/article/318825)) |
| Name | Date, change number and person |
| Who deletes it | **The person who made it** |
| Longer than 72 hours | Needs an approval and an end date |

## Before you create one

- [ ] A **backup** exists as well
- [ ] The datastore has enough free space. A snapshot can grow as large as the disk
- [ ] It's allowed for this app. **Ask first for databases, clusters and domain controllers**
- [ ] No backup is running

**Don't include the memory** unless you need it. It takes longer and uses more space.

**vCenter, NSX and other VMware appliances** have their own rules. Follow the vendor's steps.

## When they get too old

- An alarm tells you after 3 days
- A list of all snapshots goes to the team each week
- **Backup snapshots** that are older than a day point to a problem in the backup tool

Find them with the [script](../quick-reference/snapshot-quick-reference.md#find-them).

## Never

- Use a snapshot as a backup
- Delete snapshot files in the datastore browser
- Revert without asking the owner. **Everything since then is lost**

## See also

- [Snapshot quick reference](../quick-reference/snapshot-quick-reference.md)
- [Snapshot cleanup](../../operations/runbooks/snapshot-cleanup.md)
- [Consolidation needed](../../topics/scenarios/vm-snapshot-consolidation-required.md)
