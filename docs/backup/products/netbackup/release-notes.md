---
tags:
  - netbackup
  - release-notes
description: "Current NetBackup versions 11.3 and 11.2, what changed, security fixes with CVE numbers, end of support dates and which release to run."
---
# Cohesity NetBackup — Release Notes

<div class="kb-summary">
Which NetBackup version should you run, and what did the last releases change?

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
a: "10.x"
b: "11.1"
c: "11.2"
d: "11.3\nDecember 2026"
a -> d: "upgrade"
b -> d: "upgrade"
c -> d: "upgrade"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Which Version to Run

| You have | Do this |
|---|---|
| 11.3 | Stay, and install hotfixes for it |
| 11.1 or 11.2 | Plan 11.3. **Two old tools are gone there**, see [below](#what-changed-in-113) |
| 11.0 or older | Upgrade soon. The admin console web interface has a security hole before 11.1 |
| 10.3 or older | Normal support has ended, or is about to end. Upgrade now |

See [Install and Upgrade](operations/install-upgrade/index.md).

## Current Versions

| Version | Released | Support ends | Source |
|---|---|---|---|
| **11.3** | 2026-12-14 | 2029-12-14 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.2.0.1 | 2026-09-08 | Check on SORT | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.2 | 2026-05-28 | 2029-05-28 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.1.0.2 | 2026-02-23 | 2031-11-24 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.1 | 2025-11-24 | 2028-11-24 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.0.0.1 | 2025-08-12 | 2031-03-18 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 11.0 | 2025-03-18 | 2028-03-18 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.5.0.1 | 2025-01-22 | 2030-09-30 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.5 | 2024-09-30 | 2027-09-30 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.4.0.1 | 2024-06-17 | 2030-03-27 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.4 | 2024-03-27 | 2027-03-27 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.3.0.1 | 2024-01-15 | 2029-10-23 | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |
| 10.3 | 2023-10-23 | 2026-10-23 (ended) | [SORT](https://sort.veritas.com/cohesity/eosl/show_matrix) |

Releases with a fourth number, such as 11.1.0.2, are supported longer. The 11.3 dates were cross-checked with other public lists. **Check SORT before you plan**, because dates can change.

## What Changed in 11.3

**Check these two before you upgrade:**

- **NetBackup Access Control (NBAC) is gone.** If NBAC is still set up, the install or upgrade **fails**. Move to roles (RBAC) first. See [the notice](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0/v174161793-174078045)
- **The Java Administration Console is gone** since 11.2. Use the web UI. The Backup, Archive, and Restore program stays. See [the notice](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v172718294-173933763)

**New:**

- Limit how many jobs run at the same time on one media server
- Collect and manage logs of many hosts in one place
- Limit the source ports that NetBackup uses, for strict firewalls
- vSphere 9.1 and vSAN 9.1
- FIPS 140-3
- Restoring a VMware machine to Nutanix AHV was removed

All changes: [NetBackup 11.3 new features](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0/v174104377-174078045).

## Security Fixes

| Problem | Who has it | Fix |
|---|---|---|
| CVE-2026-108925, score 6.1: hole in the web interface of the admin console | Before 11.1 | 11.1 or later |
| CVE-2026-28197, CVE-2026-28198, CVE-2026-28199 | **Flex appliances** with Flex OS before 6.4 | Flex OS 6.4 or later |
| CVE-2025-15467 in OpenSSL | 11.1 | Hotfix UPD274945 |

New advisories: [Cohesity security advisories](https://github.com/cohesity/SecAdvisory). Look there each month.

## See also

- [Install and Upgrade](operations/install-upgrade/index.md)
- [Known Issues](troubleshooting/known-issues.md)
- [Hardening](security/hardening/index.md)
