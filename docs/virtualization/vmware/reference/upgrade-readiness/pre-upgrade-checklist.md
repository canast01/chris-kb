---
tags:
  - upgrade
  - vmware
  - reference
description: "The last checks before a VMware upgrade: backups, health, space, DNS, time, certificates, passwords and the way back."
---
# VMware — Before You Start an Upgrade

<div class="kb-summary">
The last checks before a VMware upgrade. If one fails, stop and fix it first.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Backups"
b: "Health and space"
c: "Names, time,\ncertificates"
d: "All green?" {shape: diamond}
e: "Start"
f: "Stop and fix"
a -> b -> c -> d
d -> e: "yes"
d -> f: "no"
```

## The week before

- [ ] [Compatibility](compatibility-review.md) checked again
- [ ] The files are downloaded, and their checksums are right
- [ ] Every password was **tested**: vCenter administrator and `root`, NSX, ESX `root`, iDRAC or iLO, backup
- [ ] The change is approved, and the app owners know

## Backups

- [ ] vCenter: a file-based backup from the appliance page (`https://<vcenter>:5480`) **finished**, and you have its encryption password
- [ ] NSX: a backup from NSX Manager finished, and you have its passphrase
- [ ] VCF: a backup of SDDC Manager finished
- [ ] The distributed switches are exported
- [ ] All backups are **outside** the systems that you upgrade

!!! danger "Snapshots"
    - **NSX Manager and Edge nodes: no VM snapshots.** Broadcom [doesn't support them](https://knowledge.broadcom.com/external/article/433822/virtual-machine-snapshots-are-not-suppor.html)
    - **Linked vCenters** (Enhanced Linked Mode): turn **all** of them off, and take the snapshots at the same time. Going back with only one of them [breaks the group](https://knowledge.broadcom.com/external/article/313886/vmware-vcenter-in-enhanced-linked-mode-p.html)
    - Delete the snapshots after a few days

## Health

```powershell
Get-VMHost | Where-Object ConnectionState -ne 'Connected' | Select-Object Name, ConnectionState
Get-Datastore | Where-Object State -ne 'Available' | Select-Object Name, State
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel
Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeGB
```

- [ ] The first two show nothing
- [ ] No red alarms that you can't explain
- [ ] vSAN health is green, and nothing is resyncing
- [ ] NSX Manager shows the cluster as stable, and no important alarms
- [ ] Each cluster has room to run with one host less
- [ ] No VM is stuck on a host, for example by a local disk, a USB device or a DRS rule

## Space

On the vCenter appliance, no partition should be nearly full:

```bash
df -h
```

- [ ] The datastore has room for a **second vCenter**, if this is a major upgrade

## Names and time

For **every** vCenter, host and NSX address, both directions must be right:

```bash
nslookup vcenter.example.com
nslookup 192.0.2.10
```

- [ ] All parts use the same time servers, and show the same time (`esxcli system time get` on a host)

## Certificates

```bash
echo | openssl s_client -connect vcenter.example.com:443 2>/dev/null | openssl x509 -noout -enddate
```

- [ ] No certificate ends in the next weeks. Also check the **STS certificate** of vCenter: if it has ended, nobody can sign in

## The way back

- [ ] It's written for each step. See [Rollback Planning](rollback-planning.md)
- [ ] The stop time and the person who decides are known
- [ ] Backup jobs are paused for the window, **with a reminder to start them again**

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
