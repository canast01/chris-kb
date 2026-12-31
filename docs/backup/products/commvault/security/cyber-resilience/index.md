---
tags:
  - commvault
  - security
description: "Find infected backups with Commvault Threat Scan, keep evidence, test a recovery in a cleanroom, and choose between Auto Recovery, Cloud Rewind and Risk Analysis."
---
# Commvault — Cyber Resilience

<div class="kb-summary">
Find out whether a backup is clean, and practice a recovery in a place that attackers cannot reach.

*Applies to: Commvault 11.44 LTS*
</div>

```d2
direction: right
a: "Anomaly:\nsomething is\nunusual"
t: "Threat Scan:\nis it infected?"
k: "Keep the old\nbackups"
c: "Cleanroom:\nrestore and test"
p: "Back to\nproduction"
a -> t -> k -> c -> p
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, read in December 2026. **Nothing was run on a real CommCell.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** a CommCell administrator. For a cleanroom also the owner of the cloud account or of vSphere
- **License:** Threat Scan needs its own. Ask your Commvault contact about the other features
- **Changes:** a scan doesn't change a backup. **A failover shuts down the source machines**
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

An attack is happening now? Go to [Restore After an Attack](../../operations/backup-restore/index.md#restore-after-an-attack).

## Which Feature for What?

| Feature | The question it answers |
|---|---|
| **Threat Scan** | Is this backup infected or encrypted? |
| **Cleanroom Recovery** | Can we rebuild our systems in a safe place? |
| **Auto Recovery** | How fast can we switch to another site? |
| **Cloud Rewind** | Can we rebuild a whole cloud application, with its network? |
| **Risk Analysis** | Where is our sensitive data? |

**None of them replaces a locked copy.** Start with [Locked copies](../hardening/index.md#locked-copies).

## Threat Scan

It has two parts:

- **Anomaly detection** compares backups with the past, and looks for unusual changes. It's always on in a Threat Scan plan
- **Threat detection** opens the backups, and looks for encrypted files and malware

!!! warning "An anomaly isn't proof, and a clean scan isn't either"
    A big software update also looks unusual. And files **larger than 50 MB can't be analyzed**. Always check a restored system with other tools too.

### Set it up

1. **Secure > Threat scan > Plans > Create plan**
2. Choose **Encryption detection**, **Malware detection**, or both
3. Optional: add your own YARA rules
4. Storage: Commvault's, or your own with an access node
5. **Advanced options:** set a schedule. **Auto scan anomalous resources only** scans only what looks unusual
6. Add your servers and machines to the plan

**With your own storage, you need scan servers:**

| | Small | Large |
|---|---|---|
| Data for each server | 200 TB | 400 TB |
| CPU cores | 16 | 32 |
| Memory | 32 GB | 64 GB |

- Windows machines need a **Windows** scan server. Linux machines need a **Linux** one
- **Don't use the access nodes of your backups.** Scans are heavy, and slow the backups down
- Don't put the *Index Server* role on a scan server

!!! warning "Before you upgrade to 11.44: look at the license"
    From 11.44, a server counts for the license **as soon as it's in a Threat Scan plan**, not only after a scan. Your usage can jump up after the upgrade. Check the list of servers in the plan first.

Source: [Threat Scan](https://documentation.commvault.com/11.44/software/threat_scan.html), [Create a plan](https://documentation.commvault.com/11.44/software/creating_new_threat_scan_plan.html), [Requirements and license](https://documentation.commvault.com/11.44/software/commvault_threat_scan_requirements.html)

### Scan one server now

1. **Secure > Threat scan > Resources**, and select it
2. **Actions > Threat scan**
3. Choose the plan. **Full** scans the latest cycle. **Incremental** scans the incremental backups
4. **Submit**, and look at **Monitor > Jobs**

Source: [Run a scan](https://documentation.commvault.com/11.44/software/running_threat_scan_on_resources.html)

### When it finds something

1. **Call your security team.** Don't restore yet
2. **Keep the old backups:** **Secure > Threat scan > Resources**, menu, **Disable data aging**. If you forget this, the last clean backup can expire while you search
3. Scan again with new rules or file hashes from your security team. Commvault calls this *threat hunting*
4. Restore. **Synthetic** recovery takes the last good version of **each file**. Some files are then older than others
5. **After the case: turn data aging on again.** If not, the storage fills up

!!! warning "Synthetic recovery and databases"
    It mixes files from different days. For a database, that can break it. Use a normal database restore. This is our advice, not a sentence from the guide.

Source: [Keep old backups](https://documentation.commvault.com/11.44/software/disabling_data_aging_on_resources.html), [Threat hunting](https://documentation.commvault.com/11.44/software/performing_threat_hunting_on_resources.html), [Synthetic recovery](https://documentation.commvault.com/11.44/software/performing_synthetic_recovery_of_vm_resource.html)

**Arlie Recover** can suggest and start these steps with AI. In the 11.44 guide, it works only for Azure machines, and Commvault must turn it on for you. Source: [Arlie Recover](https://documentation.commvault.com/11.44/software/executing_automated_threat_response_plan_using_arlie_recover.html)

## Cleanroom Recovery

A **cleanroom** is a separate place, where you restore and test without contact to production. Commvault first restores its own **control plane** there, the CommServe. Then it restores your systems.

| | In the cloud | In your own data center |
|---|---|---|
| **Where** | AWS or Azure | VMware vSphere |
| **Backups come from** | A copy in the cloud | A separate vault, normally cut off from the network |

**Three words that you need:**

- **Cleanroom site:** the separate place
- **Recovery group:** systems that are restored together
- **Runbook:** the steps, in the right order

### Prepare it

1. **Manage > Maintenance > DR backup (Daily) > Edit**. Turn on **Upload backup metadata to Commvault Cloud**. **Without this, there's nothing to start from in the cloud**
2. Check what is supported. The lists for AWS, Azure and vSphere are different
3. Make a recovery group for **Active Directory** first. Nothing else can sign in without it
4. Make groups by application: the application server together with its database
5. Make a runbook for each group. Turn on the threat scan, and add your own test scripts

**Not supported:** machines with independent disks. On vSphere also physical RDM disks, shared disks, and encrypted Azure disks.

**Databases:** on AWS and vSphere, the machine comes back first, and **you restore the newest database by hand**. On Azure, a runbook can do it for SQL Server. Plan the time.

Source: [Cleanroom Recovery](https://documentation.commvault.com/11.44/software/cleanroom_recovery.html), [Get started](https://documentation.commvault.com/11.44/software/get_started_with_cloud_based_cleanroom_recovery.html), [In your data center](https://documentation.commvault.com/11.44/software/on_premises_cleanrooms.html), [Daily upload](https://documentation.commvault.com/11.44/software/configure_daily_commvault_control_plane_backups_for_cloud_based_cleanroom_site.html), [Runbook for Azure](https://documentation.commvault.com/11.44/software/create_runbook_for_azure_cleanroom_site.html)

### Practice it

1. **Secure > Cleanroom recovery > Recovery groups**, open the group, then the runbook
2. Each step must show **Ready**
3. **Execute runbook**. Take a special recovery point, if you need one
4. Check Active Directory first: DNS, sign-in, and the other domain controllers
5. Then the applications: do they start, and do they find each other?
6. Scan for malware
7. Write down how long it took
8. **Clean up**. If not, the cloud machines cost money each day

**Automatic cleanup** waits 7 days by default, when you run it from the production CommServe. Do you still need the machines? Change the time.

Source: [Run a runbook](https://documentation.commvault.com/11.44/software/run_recovery_runbook_for_cloud_based_cleanroom_site.html), [Check the result](https://documentation.commvault.com/11.44/software/validate_resources_recovered_to_cloud_based_cleanroom_site.html), [Clean up](https://documentation.commvault.com/11.44/software/clean_up_recovered_resources_for_cloud_based_cleanroom_site.html)

## Auto Recovery

It keeps copies of virtual machines on a second site, so you can switch over. It was called *Disaster Recovery* and *Live Sync* before.

| Way | Data loss | Use it for |
|---|---|---|
| **Orchestrated Recovery** | As old as the last backup | Most machines |
| **Periodic Replication** | More than 15 minutes. You choose the time | Important machines |

| Second site | Meaning |
|---|---|
| **Hot** | Disks are ready and up to date. It starts fast, and costs more |
| **Warm** | Disks are made during the switch. It's cheaper, and slower |

**There are two kinds of failover:**

| | Planned | Unplanned |
|---|---|---|
| **When** | Maintenance | The first site is broken |
| **Last changes** | Saved: it makes a backup and copies it first | **Lost** since the last copy |
| **Source machines** | Shut down | Shut down |

After both, **replication is off** for these machines. They have no second copy until you fail back.

- **Test each month** with a *test boot*. You can put it on a schedule, for VMware and Hyper-V
- VMware machines need **VMware Tools** before you copy them

!!! warning "It's not protection against ransomware"
    Encrypted files are copied too. Keep a locked copy, and scan.

Source: [Auto Recovery](https://documentation.commvault.com/11.44/software/auto_recovery_of_virtual_machines.html), [Planned failover](https://documentation.commvault.com/11.44/software/performing_planned_failover_for_periodic_replication_group.html), [Unplanned failover](https://documentation.commvault.com/11.44/software/performing_unplanned_failover_for_periodic_replication_group.html), [Schedules and test boots](https://documentation.commvault.com/11.44/software/scheduling_planned_failovers_and_test_boots.html)

## Cloud Rewind

It looks for all parts of a cloud application: machines, databases, networks, security groups and load balancers. Then it can rebuild them together, as they were at one point in time.

**Use it when** the servers alone aren't enough, because nobody can rebuild the network from memory. It has its own documentation website.

Source: [Cloud Rewind](https://documentation.commvault.com/11.44/software/commvault_cloud_rewind.html)

## Risk Analysis

It looks for sensitive data, such as personal data, in files and mails. It also shows who can open them, and which files exist twice.

**Use it before an attack.** Then you know what a thief could have taken, and whom you must tell.

Source: [Risk Analysis](https://documentation.commvault.com/11.44/software/risk_analysis.html), [Projects](https://documentation.commvault.com/11.44/software/configuring_commvault_risk_analysis.html)

## Where to Start

- [ ] A [locked copy](../hardening/index.md#locked-copies) exists
- [ ] The DR backup goes to the cloud each day
- [ ] The most important servers are in a Threat Scan plan
- [ ] Active Directory was restored in a cleanroom, and someone could sign in
- [ ] One important application was restored there too. You know how long it takes
- [ ] The steps are on paper, or somewhere that works without your network

## See also

- [Hardening](../hardening/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
- [Workloads](../../operations/workloads/index.md)
