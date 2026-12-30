---
tags:
  - veeam
  - release-notes
description: "Current Veeam Backup & Replication versions 13.2 and 12.3.2, security fixes with CVE numbers, end of support dates and which build to run."
---
# Veeam — Release Notes

<div class="kb-summary">
Which Veeam version should you run, and what did the last updates fix?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "12.3.1 or later"
b: "12.3.2 P5\nnow"
c: "13.0, 13.1"
d: "13.2"
a -> b
b -> d: "before Feb 2027"
c -> d: "update"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Which Version to Run

**Run 13.2, or at least 13.1.2.** Older builds have serious security holes. See [below](#security-fixes).

| You have | Do this |
|---|---|
| 13.1 or 13.2 | Install the newest update |
| 13.0 | Go to 13.1.2 or later. **13.0 gets no more fixes for the newest holes** |
| 12.3.1 or 12.3.2 | Install 12.3.2 P5 now. Then plan the upgrade to 13.2 |
| Older than 12.3.1 | Ask Veeam support how to get to 13.2 |

See [Install and Upgrade](operations/install-upgrade/index.md).

## Current Versions

| Version | Build | Date | Source |
|---|---|---|---|
| **13.2** | 13.2.0.193 | 2026-12-01 | [Release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_2_release_notes.html) |
| 13.1.2 | 13.1.2.57 | 2026-10-27 | [KB4738](https://www.veeam.com/kb4738) |
| 13.1.1 | 13.1.1.18 | 2026-08-13 | [KB4738](https://www.veeam.com/kb4738) |
| 13.1 | 13.1.0.411 | 2026-07-29 | [Release notes](https://helpcenter.veeam.com/rn/veeam_backup_13_1_release_notes.html) |
| 13.0.3 | 13.0.3.63 | 2026-08-25 | [KB4738](https://www.veeam.com/kb4738) |
| **12.3.2 P5** | 12.3.2.5029 | 2026-12-15 | [KB4696](https://www.veeam.com/kb4696) |
| 12.3.2 P4 | 12.3.2.4934 | 2026-09-29 | [KB4696](https://www.veeam.com/kb4696) |

All builds: [KB2680](https://www.veeam.com/kb2680).

## End of Support

| Version | Fixes end | Support ends |
|---|---|---|
| 13 | | November 2028 |
| 12 | November 2025 | **February 2027** |
| 11 | | February 2024 (ended) |

Source: [Veeam product lifecycle](https://www.veeam.com/product-lifecycle.html). Until its support ends, version 12 still gets security fixes. But not every hole is fixed there, see below.

## What's New in 13.2

- A **migration tool** moves a Windows backup server to the Linux-based Veeam Software Appliance. There's no way back with this tool
- Tools can sign in to the REST API as an **application**, with their own ID and secret. They need no user account
- The REST API shows which restore points are **corrupted or incomplete**
- New way to lock backups in the capacity tier. **The first copy to object storage after the upgrade takes long**
- A watch on Active Directory forests finds domain controllers without a backup

## Security Fixes

These holes are fixed in **13.1.2** and later ([KB4948](https://www.veeam.com/kb4948)). The list has 24. These seven are critical:

| CVE | Score | What an attacker could do | Fixed for version 12 in |
|---|---|---|---|
| CVE-2026-108144 | 9.5 | Become Backup Administrator **without signing in**. Only on Windows, while Enterprise Manager waits to be registered | Not affected |
| CVE-2026-108145 | 9.4 | As Backup Operator, run commands on the backup server | Not affected |
| CVE-2026-87904 | 9.4 | As Backup Operator, run code as SYSTEM on the backup server | 12.3.2 P4 |
| CVE-2026-93025 | 9.4 | As Backup **Viewer**, read saved passwords | 12.3.2 P4 |
| CVE-2026-93027 | 9.4 | As Backup Viewer or Operator, run commands as root on Linux servers | 12.3.2 P4 |
| CVE-2026-105479 | 9.3 | With a token of the updater, run commands as root. Only on Linux-based servers | Not affected |
| CVE-2026-108142 | 9.1 | Get past the rights check of the CDP service **without signing in** | Not affected |

Two more to know:

- **CVE-2026-108146** (8.5) also hits version 12, and **version 12 gets no fix**. A Backup Operator can run commands on Linux servers. Only the upgrade helps
- **CVE-2026-98432** is a hole in the Linux kernel. It's fixed in 13.2 and 12.3.2 P5 ([KB4966](https://www.veeam.com/kb4966))

!!! warning "After the update"
    People with a small role could read saved passwords in older builds. If you don't trust everyone who had a role, **change all passwords that Veeam stores**, too.
