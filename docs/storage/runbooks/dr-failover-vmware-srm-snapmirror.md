---
tags:
  - vmware
  - srm
  - netapp
  - snapmirror
  - disaster-recovery
  - runbook
description: "Fail over and back with VMware SRM (Live Site Recovery) and NetApp SnapMirror: who controls the mirror, which type to run, checks and reprotect."
---
# DR Failover: SRM with NetApp SnapMirror

<div class="kb-summary">
Move VMs to the DR site and back. Find out who controls the mirror, choose the right type, and know when to stop.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM) · ONTAP 9*
</div>

!!! danger "Don't use saved or printed copies of this page"
    An old script here ran a real failover on the **first** recovery plan it found. Another step copied the main site over the DR site, which could erase data that existed only at DR.

!!! note "What was checked"
    The facts come from published excerpts of Broadcom's and NetApp's guides, read in December 2026. **Nothing was run on real systems.** SRM is now called **VMware Live Site Recovery**. This page says SRM for short.

## Before you begin

- **Access:** in SRM, the right to run plans is separate from the right to test them. Give people only the one they need
- **People:** an incident lead who can decide, a second person to check each choice, and the app owners
- **Support:** know how to open a case with Broadcom and NetApp, and have your contract numbers ready
- **A tested plan:** if the plan never passed a [safe test](../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test), tell the incident lead before you run it

## Who Controls the Mirror?

**Find this out first.** If SRM manages the storage, it does the SnapMirror work for you: a final update if it can, then it breaks the mirror and connects the datastores at DR ([NetApp](https://docs.netapp.com/us-en/ontap-apps-dbs/vmware/vmware-srm-overview.html)).

| Your setup | What to use |
|---|---|
| SRM with NetApp's storage adapter (SRA) | **SRM only.** Don't run SnapMirror commands yourself unless support tells you to |
| SRM with vSphere Replication | SRM only. SnapMirror isn't part of it |
| SnapMirror without SRM | The [SnapMirror failover steps](../products/netapp/snapmirror/operations/procedures.md#failover-procedure) |
| A whole SVM is copied | [SVM disaster recovery](../products/netapp/snapmirror/operations/procedures.md#svm-disaster-recovery), which uses a **different order** |

Not sure? In vCenter, open **Site Recovery → Array Based Replication**. If your array pair is listed, SRM manages it.

## Choose the Type

```d2
direction: down
q1: "Is it only a test?" {shape: diamond}
q2: "Are both sites running?" {shape: diamond}
q3: "Is the main site\nreally down?" {shape: diamond}
t: "Test, then Cleanup"
p: "Planned Migration\nstops if there's an error"
d: "Disaster Recovery\ncarries on despite errors"
s: "Stop. Get the\nincident lead"
q1 -> t: "Yes"
q1 -> q2: "No"
q2 -> p: "Yes"
q2 -> q3: "No"
q3 -> d: "Yes"
q3 -> s: "Not sure"
```

| | Test | Planned Migration | Disaster Recovery |
|---|---|---|---|
| What it's for | Practice | Moving while both sites work | The main site is lost |
| Main VMs | Keep running | Shut down | It tries to shut them down |
| If there's an error at the main site | | It **stops** | It **carries on** |
| Data loss | None | It copies the last changes first | Changes since the last good copy can be lost |

Source: [Broadcom's guide to running a plan](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan.html).

!!! danger "Losing contact doesn't prove that a site is down"
    If the main VMs are still running, a disaster recovery can leave **two live copies** of each VM. Check by phone, out-of-band access or the data centre staff.

## 1. Check Before You Start

**In SRM** ([Broadcom's checklist](https://knowledge.broadcom.com/external/article/426549/vmware-live-recovery-checklist-for-test.html)):

- [ ] The two sites show as **Connected** (not possible if the main site is down)
- [ ] The protection groups and the plan show no errors
- [ ] The storage adapter shows no errors, and no device is **Unknown** or **In Progress**
- [ ] The network mappings and IP settings are right for the DR site
- [ ] Two people have checked the plan's name, its direction and its VMs
- [ ] Two people have read **every custom step** in the plan

**On the DR cluster.** These commands only read:

```bash
snapmirror show -fields state,status,healthy,lag-time,last-transfer-error
snapmirror show -healthy false -fields unhealthy-reason
```

- `lag-time` is roughly how much data you could lose. Give that number to the incident lead
- `Idle` only means that no copy is running now. It **doesn't prove** that the last one worked
- An empty second result means that ONTAP reports [no unhealthy mirror](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html). It doesn't mean that **every** volume is mirrored, so compare the first list with your own

## 2. Run It

| To do this | Follow |
|---|---|
| Practise | [Safe recovery test](../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test) |
| Move while both sites work | [Planned migration](../../virtualization/vmware/products/srm/operations/procedures.md#planned-migration) |
| Recover from a lost site | [Disaster recovery](../../virtualization/vmware/products/srm/operations/procedures.md#run-a-disaster-recovery-protected-site-down) |
| Fail over without SRM | [SnapMirror failover](../products/netapp/snapmirror/operations/procedures.md#failover-procedure) |

**A test with NetApp storage:** SRM makes a temporary copy (a FlexClone) of the newest snapshot at DR, and the mirror keeps running. This needs a FlexClone licence. Always run **Cleanup** afterwards. You [can't fail over or test again](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/how-do-i-use-vmware-site-recovery-to-protect-my-environment/clean-up-after-testing-a-recovery-plan.html) until it's done.

**Forced recovery** doesn't touch the main site at all, so its VMs may still be running. Afterwards, the mirror may need repair. Use it only when the incident lead **and** support agree ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan/running-a-recovery-plan-with-forced-recovery.html)).

## 3. Check the Result

- [ ] Every step in the plan's history is read, including the warnings
- [ ] The VMs run at DR, and the app owners have tested their apps
- [ ] The owners have checked how old the data is, and the time is written down
- [ ] DNS, sign-in, backups and monitoring work at DR
- [ ] Nobody can reach the old copies

**You have no DR protection now.** The mirror stopped when you failed over. Plan the next step soon, but don't rush it.

## 4. Protect It Again, and Go Back

!!! danger "This can overwrite good data"
    Reprotect turns the mirror round, so the **DR copy replaces the main copy**. Before you start, the data owner must confirm **in writing** which copy is right.

1. **After a disaster recovery, run a planned migration first**, when both sites work again. [Broadcom requires it](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-do-i-protect-my-environment/reprotecting-virtual-machines-after-a-recovery/preconditions-for-performing-reprotection.html). It also shuts down any old VMs that are still running.
2. Fix every error, and run it again until none are left.
3. [Reprotect](../../virtualization/vmware/products/srm/operations/procedures.md#reprotect).
4. NetApp says to run [storage discovery at both sites](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/protect/enable-storage-replication-adapter.html) after each reprotect.
5. Run a safe test in the new direction.
6. To go back, follow [Failback](../../virtualization/vmware/products/srm/operations/procedures.md#failback). Then reprotect once more.

Without SRM, use the [SnapMirror resync and failback steps](../products/netapp/snapmirror/operations/procedures.md#resync-procedure).

## If Something Fails

**Stop.** Don't run another break, resync, reprotect or cleanup to see if it helps.

1. Keep the data and snapshots at **both** sites.
2. Write down which VMs run where, and which volumes can be written to.
3. Read the [failed step advice](../../virtualization/vmware/products/srm/operations/procedures.md#resolve-a-failed-recovery-plan-step).
4. Call the storage team, the data owners and support.

| Problem | First thing to check |
|---|---|
| A planned migration stopped | Read the error. Steps that worked are skipped when you run it again |
| VMs run at both sites | Keep users on **one** side. Don't reprotect. Get the incident lead |
| Reprotect fails on a new setup | NetApp says that skipping the [first test failover](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/protect/enable-storage-replication-adapter.html) can cause this |
| Datastore actions are missing after a failover | Run datastore discovery in ONTAP tools |

## Set It Up Before You Need It

- NetApp's adapter (SRA) comes with ONTAP tools for VMware. Check that your versions work together in [NetApp's comparison](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/release-notes/ontap-tools-9-ontap-tools-10-feature-comparison.html)
- You need SnapMirror **and** FlexClone licences
- Use the [same SnapMirror policies and schedules](https://docs.netapp.com/us-en/ontap-tools-vmware-vsphere-10/protect/verify-the-replicated-storage-environment.html) at both sites
- Run a test failover as soon as the setup is ready, then again on a regular schedule

### Contact List

Fill this in now, and keep a printed copy. Take the support numbers from your contracts.

| Role | Name | Phone |
|---|---|---|
| Incident lead | | |
| Storage | | |
| VMware | | |
| Network and DNS | | |
| App and data owners | | |
| Broadcom support | Site ID: | |
| NetApp support | Serial number: | |

## Verify

- [ ] The plan, sites and type were checked by two people
- [ ] Every app owner has confirmed their app and data
- [ ] Reprotect finished, and its history has no errors
- [ ] A safe test passed in the new direction

## See also

- [SRM Procedures](../../virtualization/vmware/products/srm/operations/procedures.md)
- [SnapMirror Procedures](../products/netapp/snapmirror/operations/procedures.md)
- [ONTAP Operations](../products/netapp/ontap/operations/index.md)
- [Storage Runbooks](index.md)
