---
tags:
  - architecture
  - netapp
description: "Rules for a new ONTAP cluster: names, basic settings, free space, limits and a checklist to finish."
---
# ONTAP — Standards

<div class="kb-summary">
Rules for a new ONTAP cluster, so that all of them look and behave the same.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

n: "Names"
b: "Basic settings"
s: "Free space"
p: "Protection"
c: "Final check"
n -> b -> s -> p -> c
```

!!! note "These are suggestions"
    Your company's rules come first. Write down each exception, with an owner and an end date.

## Names

| Object | Pattern | Example |
|---|---|---|
| Cluster | `<site>-<model>-cl<nn>` | `lon-a400-cl01` |
| Local tier (aggregate) | `<node>_<type>_<nn>` | `n01_ssd_01` |
| Storage VM | `<use>-<team>-svm` | `prod-oracle-svm` |
| Volume | `<app>_<purpose>_<nn>` | `erp_data_01` |
| igroup | `<host>_<protocol>` | `dbhost01_fc` |
| Network address (LIF) | `<svm>_<protocol>_<nn>` | `prodoracle_nfs_01` |

Volume names can only have letters, numbers and `_`, and can't start with a number.

## Basic Settings

| Setting | Standard | Check it |
|---|---|---|
| Version | The one NetApp recommends for your model, with the newest patch | `version` |
| Time | At least 3 time servers | `cluster time-service ntp server show` |
| AutoSupport | On, over HTTPS | `system node autosupport show -fields state,transport` |
| Failover | Possible on every node | `storage failover show` |
| Administrators | One account per person, with MFA. `admin` only for emergencies | `security login show` |
| SNMP | Version 3, or off | `system snmp show` |
| Logs | Sent to a central server | `cluster log-forwarding show` |

NetApp lists its recommended versions on the [support site](https://kb.netapp.com/Support_Bulletins/Customer_Bulletins/SU2). For the security settings, see [Hardening](../security/hardening.md).

## Volumes

| Setting | Standard | Why |
|---|---|---|
| Space guarantee | `none` (thin) | Space is only used when data is written |
| Autosize | `grow`, with a maximum | The volume doesn't fill up at night |
| Snapshots | A policy on every volume with real data | The quickest way back after a mistake |
| Protection against ransomware | On, if your licence has it | It notices unusual changes, and takes a snapshot |

Thin volumes can promise more than you have. So watch the **local tier**, not only the volumes.

## Free Space

| Local tier is used | Do this |
|---|---|
| Up to 80% | Fine |
| 80 to 90% | Order more space, or move volumes |
| More than 90% | Act now. ONTAP gets slower, and volumes may stop growing |

```bash
storage aggregate show -fields availsize,percent-used
```

## Disk Protection

ONTAP chooses this by itself: RAID-DP for SSDs, and RAID-TEC for big, slow disks from 6 TB. **Keep the default.** It survives two or three broken disks. See [NetApp's page](https://docs.netapp.com/us-en/ontap/disks-aggregates/default-raid-policies-aggregates-concept.html).

## Limits

| Cluster | Nodes at most |
|---|---|
| Only files (NFS, SMB) | 24 |
| With block storage (FC, iSCSI, NVMe) | 12 |

Everything else depends on the model. Look it up in the [Hardware Universe](https://hwu.netapp.com/).

## Speed Limits (QoS)

One busy volume can slow down the others. **Adaptive QoS** sets a limit that grows with the volume. Three policies are ready to use:

| Policy | Expected, for each TB | At most, for each TB |
|---|---|---|
| `extreme` | 6,144 IOPS | 12,288 IOPS |
| `performance` | 2,048 IOPS | 4,096 IOPS |
| `value` | 128 IOPS | 512 IOPS |

## Final Check

- [ ] Names follow the pattern
- [ ] Time, DNS and the central login work
- [ ] An AutoSupport test arrived
- [ ] `storage failover show` says `true` for every node, and a failover was tested
- [ ] Each network address can move to another port
- [ ] Every volume has snapshots, and important ones have a copy on another system
- [ ] Alarms arrive by mail
- [ ] `system health alert show` is empty
- [ ] The password of `admin` is in the password safe

## See also

- [ONTAP — How It Works](how-it-works.md)
- [ONTAP — Deploy](../deploy/index.md)
- [ONTAP — Hardening](../security/hardening.md)
