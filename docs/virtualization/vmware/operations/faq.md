---
tags:
  - operations
  - vmware
description: "Short answers about vSphere: versions, support dates, upgrades, HA, DRS, slow vCenter and backup."
---
# VMware — Questions

<div class="kb-summary">
Short answers to questions about vSphere as a whole, with links to the pages for each product.

*Applies to: vSphere 9.x (VCF/VVF 9) and vSphere 8.0 U3 (support ends 2027-10-11)*
</div>

## Versions

**Q: Which version should I use?**

9.x for new systems, if your hardware supports it. On 8, use the newest patch of 8.0 U3. **vSphere 7 has been out of support since October 2025.**

**Q: Where do I see the version of everything?**

| What | Where |
|---|---|
| vCenter | *vCenter → Summary* |
| Hosts | *vCenter → Hosts & Clusters → Hosts*, and add the column *Version* |
| Is a host up to date? | *Cluster → Updates* |

With PowerCLI:

```powershell
$global:DefaultVIServers | Select-Object Name, Version, Build
Get-VMHost | Select-Object Name, Version, Build | Sort-Object Build
```

**Q: Can I go straight from 7 to 9?**

No. Go to 8.0 U3 first, then to 9. vCenter 9 also can't manage ESXi 7 hosts. See [Broadcom's overview](https://blogs.vmware.com/cloud-foundation/2025/06/23/vsphere-in-vcf-9-0-whats-new).

**Q: In which order do I upgrade?**

vCenter, then the hosts, then VMware Tools, and last the virtual hardware version. See [vCenter — Install & Upgrade](../products/vcenter/operations/install-upgrade.md).

## Clusters

**Q: Which DRS setting is right?**

*Fully automated*, with the threshold in the middle. It balances the load, and empties hosts for updates. *Manual* only makes sense while you look for a fault.

**Q: What does "host isolated" mean?**

The host runs, but its management network is cut off. It doesn't reach the other hosts, and it can't ping its gateway.

- By default, the virtual machines **keep running** on it
- You can change this under *Cluster → Configure → vSphere Availability → Host Isolation*
- Can't your gateway be pinged? Then set another address with `das.isolationaddress0`. Broadcom shows [how](https://knowledge.broadcom.com/external/article?legacyId=1002117)

**Q: How do I add a new cluster?**

1. *Right-click the datacenter → New Cluster*. Turn on DRS and HA.
2. Choose to manage all hosts with a single image.
3. Add the hosts.
4. Set up networks and storage.
5. Test it: move a machine, and pull a cable.

See [Standards](../products/vcenter/architecture/design-standards.md).

## Problems

**Q: vCenter is down. Are my virtual machines down too?**

No. They keep running, and HA still restarts them. You just can't manage them in one place. See [vCenter outage](runbooks/vcenter-outage.md).

**Q: vCenter got slow after we added many hosts.**

- `https://<vcenter>:5480 → Monitor`: are processor, memory or a disk full?
- Is the appliance big enough for the number of hosts and machines? See [configuration maximums](https://configmax.broadcom.com/)
- Is the statistics level above 1? *vCenter → Configure → General → Statistics*. Higher levels fill the database
- Which tool asks vCenter all the time? Monitoring and backup are common ones

**Q: A virtual machine is slow. Where do I start?**

See [VM performance](troubleshooting/vm-performance-issue.md).

## Backup

**Q: How do I back up vCenter?**

Every day, with the built-in backup: `https://<vcenter>:5480 → Backup`. Store it on another system, and test the restore. A snapshot isn't a backup. See [vCenter backup](runbooks/vcenter-backup.md).

**Q: Can I restore vCenter without touching the hosts?**

Yes. The restore makes a new appliance, and connects to the hosts again. The virtual machines keep running. **Switch the old vCenter off first.** What changed since the backup is missing, such as new machines. You have to add them again.

## See also

- [VMware — Operations](index.md)
- [VMware — Troubleshooting](troubleshooting/index.md)
