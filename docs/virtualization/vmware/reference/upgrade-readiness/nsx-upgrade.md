---
tags:
  - upgrade
  - vmware
  - reference
description: "Prepare an NSX upgrade: the right order for NSX 4.2 and VCF 9.1, checks before and after, and going back."
---
# VMware — NSX Upgrade Readiness

<div class="kb-summary">
The right order for your NSX version, and the checks before and after.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "NSX 4.2" {
  direction: down
  e: "Edge nodes"
  h: "Hosts"
  m: "Managers"
  e -> h -> m
}
b: "VCF 9.1" {
  direction: down
  m: "Managers"
  v: "vCenter"
  h: "Hosts"
  e: "Edge nodes"
  m -> v -> h -> e
}
```

## The order depends on the version

| | NSX 4.2 on its own | VCF 9.1 |
|---|---|---|
| 1 | Upgrade Coordinator | Upgrade Coordinator and **NSX Managers** |
| 2 | Edge nodes | vCenter |
| 3 | Hosts | ESX hosts |
| 4 | **NSX Managers, last** | Edge nodes, then finish the NSX upgrade |
| Who drives it | NSX's *Upgrade Coordinator* | VCF. **Don't upgrade NSX by hand** |

Older notes on the internet mix these up. Follow the guide for **your** version.

## Before you begin

- [ ] NSX, vCenter and ESX support each other, **also in the middle of the upgrade**, when only some parts are new
- [ ] A backup from NSX Manager finished today, and you have its passphrase
- [ ] **No VM snapshots** of Managers or Edge nodes. Broadcom [doesn't support them](https://knowledge.broadcom.com/external/article/433822/virtual-machine-snapshots-are-not-suppor.html)
- [ ] All three Managers are up, and the cluster is stable
- [ ] All Edge nodes and hosts are up, and there are no important alarms
- [ ] Each Edge cluster has a second node that can take over
- [ ] Each ESX cluster has room for one host less
- [ ] The network team knows that routing will switch over

On a Manager, as `admin`:

```text
get cluster status
```

## What people notice

| Part | Effect |
|---|---|
| Managers | You can't change anything for a while. **Running traffic goes on** |
| Edge nodes | A short break when a node hands over. Longer for services that keep connections, for example NAT or VPN |
| Hosts | None for VMs that move away first. **In-place** upgrades can interrupt VMs that stay |

- Upgrade the **standby** Edge node first. Then there's only one switch
- Do one Edge node at a time, and wait until routing is back before the next one

## Going back

**There's no simple way back after the hosts or Managers are upgraded.** You would restore a backup to new Managers of the **same version** as the backup. So stop at the first problem and call support, and don't go on.

## Verify

- [ ] All parts show the new version
- [ ] The Manager cluster is stable, and all hosts and Edge nodes are up
- [ ] On each Edge node, `get bgp neighbor summary` shows `Established` as before
- [ ] VMs on different hosts reach each other, and the outside
- [ ] A firewall rule that should block still blocks
- [ ] A new backup works

Steps and commands: [NSX — Install and Upgrade](../../products/nsx/operations/install-upgrade.md).

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
