---
tags:
  - troubleshooting
  - netapp
  - ontap
  - known-issues
description: "Real, published ONTAP bugs in 9.16.1 to 9.19.1, upgrade traps and changed defaults, with links to the NetApp articles."
---
# NetApp ONTAP — Known Issues

<div class="kb-summary">
Published bugs in current ONTAP versions, upgrade traps, and settings that change by themselves after an upgrade.

*Applies to: ONTAP 9.16.1–9.20.1. Checked on 2026-12-28*
</div>

```d2
direction: down
v: "Which version do you run?"
t: "Does your fault match a bug below?" {shape: diamond}
a: "Open the NetApp article. Find the version with the fix"
s: "Ask NetApp Support"
u: "Plan the update"
v -> t
t -> a: "yes"
t -> s: "no, or not sure"
a -> u
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

**This isn't a full list.** It has bugs that NetApp published and that can hurt. NetApp shows the fix only **after you sign in**, so open the article or ask Support before you choose a version. Also check [Digital Advisor](https://docs.netapp.com/us-en/active-iq/): it lists the risks for your own cluster.

```bash
version
cluster image show
system health alert show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-image-show.html
```

## Bugs that can stop a node

| Seen in | What happens | NetApp article |
|---|---|---|
| 9.18.1 and later | A node can hang when NFSv4.1 or NFSv4.2 clients open, lock and close files at the same time | [CONTAP-673574](https://kb.netapp.com/on-prem/ontap/da/NAS/NAS-Issues/CONTAP-673574) |
| 9.18.1P4 | A node can crash when a folder is renamed. Its partner can crash too, so **both nodes can go down** | [CONTAP-722960](https://kb.netapp.com/on-prem/ontap/Ontap_OS/FS_Issues/CONTAP-722960) |
| 9.18.1 | A node can restart with an error in `buf_recq.c` | [CONTAP-628190](https://kb.netapp.com/on-prem/ontap/Ontap_OS/FS_Issues/CONTAP-628190) |
| 9.16.1 and 9.17.1 | Nodes with Intel E810 network cards, such as X60134A, slowly run out of memory and restart | [CONTAP-480665](https://kb.netapp.com/on-prem/ontap/Ontap_OS/NW_Issues/CONTAP-480665) |
| 9.16.1 | A node can run out of system memory and restart | [CONTAP-520139](https://kb.netapp.com/on-prem/ontap/Ontap_OS/OS-Issues/CONTAP-520139) |

## Bugs after an upgrade

| Seen in | What happens | NetApp article |
|---|---|---|
| Any upgrade from before 9.14.1 to 9.14.1 or later, on AFF and ASA | Storage can become **very slow**, because ONTAP sets a wrong speed limit. `QoS Min` is high in `qos statistics volume latency show`. FAS isn't affected | [CONTAP-316617](https://kb.netapp.com/on-prem/ontap/Perf/Perf-Issues/CONTAP-316617) |
| 9.18.1 and 9.19.1, MetroCluster IP | Slow storage now and then, with `wafl.cp.toolong` events | [CONTAP-847111](https://kb.netapp.com/on-prem/ontap/mc/mc-Issues/CONTAP-847111) |
| 9.19.1, MetroCluster IP | Some good disks at the other site show as failed. **They don't need to be replaced** | [CONTAP-837529](https://kb.netapp.com/on-prem/ontap/Ontap_OS/RAID_Issues/CONTAP-837529) |
| 9.17.1 with SnapMirror active sync | Some snapshots of a consistency group aren't copied | [CONTAP-676639](https://kb.netapp.com/on-prem/ontap/Ontap_OS/FS_Issues/CONTAP-676639) |
| 9.16.1P12, 9.17.1P6, 9.18.1 | The scheduled **backup of the cluster's settings** to an FTP server fails, but a manual upload works | [CONTAP-688447](https://kb.netapp.com/on-prem/ontap/Ontap_OS/OS-Issues/CONTAP-688447) |

## Bugs that block a change

| Situation | What happens | NetApp article |
|---|---|---|
| From 9.8 or 9.9.1 to a version made after 9 September 2025 | **A direct upgrade fails.** You need a step in between | [TSA certificate error](https://kb.netapp.com/on-prem/ontap/Ontap_OS/OS-KBs/ONTAP_upgrade_validation_check_fails_due_to_TSA_Certificate_Error) |
| A **manual** upgrade to a version made after that date | It fails with "Failed to verify the signatures of the image". The automatic upgrade isn't affected | [Signature failure](https://kb.netapp.com/on-prem/ontap/Ontap_OS/OS-KBs/Manual_ONTAP_upgrade_results_in_signature_verification_failure) |
| Add a node with 9.17.1 or later to a cluster with 9.16.1P10 or later | The node can't join | [CONTAP-635436](https://kb.netapp.com/on-prem/ontap/DP/SnapMirror/SnapMirror-Issues/CONTAP-635436) |

## Settings that change with a new version

These aren't bugs, but they can surprise you:

| Version | Change |
|---|---|
| 9.20.1 | Ransomware protection (ARP/AI) keeps **2** regular snapshots per volume, not 6, for 7 hours, not 12. Settings that you changed yourself stay |
| 9.18.1 | ARP/AI turns itself on for **new volumes** after 12 hours, on supported systems |
| 9.17.1 | Sign-in results are kept for 1 hour, not 24. A removed user loses access sooner, and a domain controller that's down is noticed sooner |
| 9.17.1 | New NAS volumes on new SVMs have File System Analytics turned on |

Source: NetApp's [changes to limits and defaults](https://docs.netapp.com/us-en/ontap/release-notes/defaults-limits.html).

## Before every upgrade

- Answer NetApp's [questions for special setups](https://docs.netapp.com/us-en/ontap/upgrade/special-considerations.html)
- Check the [upgrade path](https://docs.netapp.com/us-en/ontap/upgrade/concept_upgrade_paths.html). You can go from 9.16.1 or later straight to 9.20.1. From 9.15.1, go to 9.19.1 first
- Answer open ransomware warnings first if you come from 9.15.1 or earlier. **They're lost in the upgrade**

An old version of this page listed errors without a source. **One told you to delete the oldest snapshot. Don't do that.**

## Verify

- You compared your version, your hardware and your event log with the article
- You know the version with the fix, from NetApp and not from a forum

## See also

- [ONTAP — Release Notes](../release-notes.md)
- [ONTAP — Install & Upgrade](../operations/install-upgrade.md)
- [NetApp SnapMirror — Known Issues](../../snapmirror/troubleshooting/known-issues.md)
- [NetApp SnapCenter — Known Issues](../../snapcenter/troubleshooting/known-issues.md)
