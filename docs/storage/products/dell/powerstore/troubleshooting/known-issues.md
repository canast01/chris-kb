---
tags:
  - troubleshooting
  - powerstore
  - dell
  - known-issues
description: "PowerStore problems listed in the Dell 4.3.1.3 release notes, and what to check before you act."
---
# Dell PowerStore — Known Issues and Error Codes

<div class="kb-summary">
PowerStore problems listed in the Dell 4.3.1.3 release notes, and what to check before you act.

*Applies to: PowerStoreOS 4.3.1.3. Check the release notes for your exact version.*
</div>

```d2
direction: down

s1: "Check the exact version" {shape: rectangle}
s2: "Save the exact error" {shape: rectangle}
s3: "Check the release notes" {shape: rectangle}
s4: "Contact Dell Support before a risky change" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

This is a **selection**, not a full list. It comes from Dell's [4.3.1.x notes](https://www.dell.com/support/kbdoc/en-us/000427228), and 4.3.1.x shares
more known issues with 4.3.0.0. Check both sets of notes. "Not listed" means this entry
doesn't name the versions.

!!! danger "Don't assume a fix is in another release"
    A fix in 4.3.1.3 might not be in an older release or a different one, even if its
    number is higher. Check the notes for your **exact version**, or ask Dell Support.

1. Save the exact error, time, version and affected systems.
2. Check that hosts can reach their storage, then check replication and Metro on **every
   array involved**.
3. **Don't restart nodes, pause or resume replication, promote Metro or retry an upgrade**
   just to clear an error. Contact Dell Support first.

## Fixed in 4.3.1.3

| Issue | Affected Versions | What can happen | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| [PSSLDF-71414](https://www.dell.com/support/kbdoc/en-us/000427228) | 4.0 or earlier, upgraded straight to 4.3 or later | Host access can fail on volumes whose **Metro or synchronous replication** was set up before the upgrade. The first asynchronous RPO may also be missed | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |
| [PSSLDF-59616](https://www.dell.com/support/kbdoc/en-us/000427228) | 3.x or 4.0, upgraded to 4.1, 4.2 or 4.3 | Replication can pause and **Metro can fracture** | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |
| [PSSL09D-570](https://www.dell.com/support/kbdoc/en-us/000427228) | Metro. Affected versions not listed | Metro can fracture during an upgrade or node restart. **If the witness can't be reached, data may become unavailable** | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |
| [PSSLDF-72682](https://www.dell.com/support/kbdoc/en-us/000427228) | Not listed | In rare cases, an upgrade fails and a node can't start | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |
| [PSSLDF-79106](https://www.dell.com/support/kbdoc/en-us/000427228) | Not listed | In rare cases, **both nodes restart together** and data becomes unavailable. This involves Fibre Channel hosts and SCSI-3 reservations | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |
| [PSSLDF-77326](https://www.dell.com/support/kbdoc/en-us/000427228) | Not listed | Frequent clock changes can make data unavailable | Plan an upgrade with the [upgrade checks](../operations/install-upgrade.md). If it's happening now, contact Dell Support | 4.3.1.3 |

## Known Issues in 4.3.1.3

These are listed as **open** in 4.3.1.3:

| Issue | Affected Versions | What can happen | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| [PSSLDF-32866](https://www.dell.com/support/kbdoc/en-us/000427228) | 4.3.1.3 | With Windows failover clusters that use **Metro through ESXi raw device mappings**, host access can be interrupted during a failover | Dell says to bring the failed disk online in Windows Failover Cluster Manager. **First, check which site and copy are active, and get approval** | Not listed |
| [PSSLDF-53420](https://www.dell.com/support/kbdoc/en-us/000427228) | 4.3.1.3 | Changing passwords during a migration can make the cutover fail | Don't change them during a migration. If a password may have been stolen, **involve security and Dell Support straight away** | Not listed |
| [PSSLDF-37227](https://www.dell.com/support/kbdoc/en-us/000427228) | 4.3.1.3 | In rare cases, the capacity history chart has no data for the last 24 hours | Choose another view, leave and reopen the page, or refresh it. **A blank chart doesn't mean there's enough space** | Not listed |

---

## See also

- [Dell PowerStore — Common Issues](../common-issues/)
- [Dell AIOps — Known Issues](../../dell-aiops/troubleshooting/known-issues.md)

## Verify resolution

- The apps and data are correct, and the **app owners agree**
- **Every host** has the paths it should to both nodes, and they all work
- Replication and Metro are healthy on **every array involved**
- There are no new alerts, and no check failed or left anything out
- Separate backups still work, and the changes have been recorded

**Don't mount or write to a volume just to prove that a fix worked.** It could be in use, or
be the wrong copy. If a test is needed, use an approved test volume.
