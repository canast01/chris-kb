---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "Upgrade NSX in the right order, with checks before, during and after. Plus the basics of a new NSX Manager cluster."
---
# NSX — Install and Upgrade

<div class="kb-summary">
Upgrade NSX in the right order, with checks before, during and after. Plus the basics of a new manager cluster.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

!!! danger "The order depends on the version"
    Older versions of our NSX pages said *managers first* for every version. **That's wrong for NSX 4.2.**

| | To NSX 4.2 | To NSX 9 |
|---|---|---|
| 1 | Edge nodes | **NSX Managers** |
| 2 | Hosts | Edge nodes, vCenter and hosts, in the order your VCF guide gives |
| 3 | **NSX Managers, last** | *Finalize Upgrade* |

In both cases, the **Upgrade Coordinator** is updated before everything else. In 4.2 you can also mix groups of Edge nodes and hosts, but the managers only start when all of them are done.

## Before you begin

- **Access:** the *Auditor* role is enough to look. Changes need *Enterprise Admin*, or a smaller role that fits
- **Backup:** a good backup from today, and you have its passphrase
- **Time:** an approved window for everything that can interrupt traffic
- **Notes:** save how it looks before and after
- **VCF:** if VCF manages your NSX, use the VCF tools for upgrades, hosts and passwords

Also check:

- [ ] NSX, vCenter and ESX fit together, **also halfway through**. See [Upgrade readiness](../../../reference/upgrade-readiness/nsx-upgrade.md)
- [ ] All managers, Edge nodes and hosts are up, with no important alarms
- [ ] **No VM snapshots** of managers or Edge nodes. They aren't supported
- [ ] Every ESX cluster has room for one host less
- [ ] The network team knows about the change

## Upgrade to NSX 4.2

With VCF, start the upgrade from VCF, **not here**. Never do both at once.

1. **System → Upgrade.** Upload the upgrade file (`.mub`).
2. Update the **Upgrade Coordinator** when it asks.
3. **Run Pre-Checks.** Solve every error, and read every warning.
4. **Make a backup now**, and check it.
5. **Edge nodes.** In a cluster, they're done one after the other. After each one, check BGP:

    ```text
    get version
    get edge-cluster status
    vrf <number>
    get bgp neighbor summary
    ```

6. **Hosts.** Start with one small, unimportant cluster, and stop after it to check. *Maintenance mode* moves the VMs away first. *In-place* doesn't, and can interrupt them.
7. **Managers.** They're upgraded one after the other. **Don't add or remove a manager** until it's finished.
8. Do the checks below.

**A host or Edge node failed?** NSX leaves it in NSX maintenance mode. **Stop, and read the error.** Solve it before you go on with the others.

## Upgrade to NSX 9

NSX 9 belongs to VCF 9. Use the VCF tools and the guide for your exact version.

- The managers come first. **Don't change anything in NSX while they're upgraded.**
- New functions only work after **Finalize Upgrade**.
- The order of vCenter, hosts and Edge nodes differs between guides and versions. Follow yours.

## Going Back

**There's no simple way back.** It needs new managers with the **old version** and a restore. Hosts and Edge nodes that are already upgraded make it harder. So stop at the first problem, and call support.

## Build a New Manager Cluster

With VCF, this happens by itself. Without:

1. Deploy the first manager from the OVA file. Use fixed addresses, DNS in both directions, and NTP.
2. Sign in, and add vCenter under **System → Fabric → Compute Managers**.
3. Add managers two and three under **System → Appliances → Add NSX Appliance**. They join by themselves.
4. Set the **virtual IP** there. Put the three managers on different hosts.
5. Set up [backups](backup-restore.md#set-up-backups) **before** you build anything else.

**Always three managers** in production. With one left, you can't change anything.

## Verify

- [ ] Everything shows the new version, and the upgrade page says it's finished
- [ ] The manager cluster is *Stable*. On a manager: `get cluster status`
- [ ] All hosts and Edge nodes are up, and none is in maintenance mode
- [ ] BGP is `Established` with the same number of routes as before
- [ ] VMs on different hosts reach each other, and the outside
- [ ] A rule that should block still blocks
- [ ] No new alarms, and a new backup works. **Old backups only fit the old version**

Nothing here was run on a production system.

## See also

- [NSX — Upgrade Readiness](../../../reference/upgrade-readiness/nsx-upgrade.md)
- [NSX — Backup and Restore](backup-restore.md)
- [NSX — Standard Procedures](procedures.md)

Sources: [Upgrading NSX 4.2](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html),
[What an upgrade affects](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/preparing-to-upgrade-nsx-t/operational-impact-of-nsx-t-upgrade.html),
[Upgrading NSX to 9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/upgrading-nsx--to-version-9.html),
[KB 378902](https://knowledge.broadcom.com/external/article/378902)
