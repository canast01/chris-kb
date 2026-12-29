---
tags:
  - architecture
  - dell
description: "RecoverPoint design: consistency groups, journal size, appliances, volumes and names."
---
# RecoverPoint — Standards

<div class="kb-summary">
How to plan consistency groups, journals and appliances, with a worked journal example.

*Applies to: RecoverPoint 5.x. Some facts come from the 4.1 guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

```d2
direction: down
app: "List every disk the app uses"
grp: "Put them all in one group"
rpo: "Agree how much data can be lost"
win: "Agree how far back to recover"
jrn: "Work out the journal size"
test: "Test a recovery"
app -> grp -> rpo -> win -> jrn -> test
```

## Consistency groups

A **consistency group** keeps the write order the same across all its disks.

- Put **every** disk that one app needs in **one** group: data, logs and any other disk it writes to
- Keep apps that recover separately in separate groups
- A group fails over **as a whole**. You can't fail over one disk
- If several apps must go back to the same moment, look at **group sets** in the guide

## Limits

These are from older sources. **Check the release notes for your version.**

| Item | Limit |
|---|---|
| Appliances (RPAs) per cluster | 2 to 8 |
| Consistency groups per cluster | 128 |
| Groups per RPA | 64 |
| Distributed groups (spread over several RPAs) | 8 |
| Copies per group, besides production | 4, with at most 1 local |

If one RPA fails, its groups move to the others. **Plan for the busiest day with one RPA missing.**

## Journal size

The **journal** holds earlier moments. A bigger journal lets you go further back. Dell's formula:

```text
size = 1.05 x (change rate x seconds to go back) / (1 - image access log share) + marking space
```

**Example:** the app writes **5 megabits** a second, and you want to go back 24 hours. The image access log share is 20%, and marking needs 1.5 GB.

1. 24 hours is 86,400 seconds
2. 5 x 86,400 = 432,000 megabits, which is 54,000 megabytes
3. 54,000 / 0.8 x 1.05 = 70,875 megabytes, or about 71 GB
4. Add 1.5 GB: **about 72.4 GB**

!!! warning "Bits and bytes"
    Storage tools often show **megabytes** a second. 5 **megabytes** a second needs about **eight times** more: roughly 570 GB. Check the unit first.

- Measure the change rate over **at least a week**, including the busiest day
- Don't use a fixed share of the data size. It ignores how fast the data changes
- Leave room for tests. Writes during a test use the journal too
- Older guides give a **10 GB** minimum, or **40 GB** for a distributed group
- Use journal disks of the **same size**, so the work is spread across them
- Journals get **several writes for each write** at production. Use fast disks

## Volumes

- Each copy disk must be **at least as big** as its production disk
- Each cluster needs its own small **repository volume**, which holds its settings. Only the RPAs should see it
- Only the RPAs should see the **journals**
- **Never let a server mount a copy disk** unless RecoverPoint has given it access

## Names

RecoverPoint doesn't set a standard. This is a suggestion:

| Item | Pattern | Example |
|---|---|---|
| Group | `CG_<env>_<app>` | `CG_PROD_SQL01` |
| Copy | `<site>_<role>` | `LON_DR` |
| Journal | `JRN_<group>_<copy>_<number>` | `JRN_SQL01_LON_01` |
| Bookmark | `<reason>_<date>` | `before_patch_2026-12-28` |

Don't use spaces. Keep names the same at both sites.

## Verify

- Every disk of each app is in the right group, **checked by the app owner**
- The protection window is as long as agreed, **on the busiest day**
- The cluster copes with one RPA missing
- A test recovery worked

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
- [Procedures](../operations/procedures.md)
