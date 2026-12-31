---
tags:
  - upgrade
  - vmware
  - reference
description: "Check that products, hardware, firmware, backup and other tools support your target VMware version."
---
# VMware — Compatibility Review

<div class="kb-summary">
Find the part that would stop your upgrade before it does.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
t: "Target version"
v: "Other VMware\nproducts"
h: "Servers, cards,\nfirmware"
o: "Backup and\nother tools"
g: "All three yes?\nThen plan the date"
t -> v -> g
t -> h -> g
t -> o -> g
```

## Where to look

| What | Where |
|---|---|
| VMware products with each other | [Interoperability Matrix](https://interopmatrix.broadcom.com/): the tabs *Interoperability* and *Upgrade Path* |
| Servers, network and storage cards, vSAN disks | [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/) |
| Backup, security and monitoring | The vendor of each product, for **your exact version** |
| Storage systems | The storage vendor's own support matrix |

## VMware products

- [ ] The path from **your build** to the target is allowed
- [ ] vCenter ↔ ESX. **vCenter must be the same version or newer**
- [ ] vCenter and ESX ↔ NSX
- [ ] vCenter ↔ site recovery and replication, **on both sites**
- [ ] Operations, logs and automation products
- [ ] **VCF or VxRail:** you don't choose the versions yourself. Take them from the vendor's release

## Hardware

An old server can be fine today and not be supported by the target. Collect what you have:

```powershell
Get-VMHost | Select-Object Name, Manufacturer, Model, ProcessorType, Version, Build
```

On one host, for each kind of server:

```bash
esxcli network nic list                       # network cards and their drivers
esxcli storage core adapter list              # storage cards and their drivers
esxcli hardware pci list                      # vendor and device numbers for the guide
esxcli software vib list | grep -v VMware     # software from other vendors
```

- [ ] Server model **and processor** are supported
- [ ] Every card is supported, with the right driver **and** firmware
- [ ] No driver that you need was removed in the target version
- [ ] vSAN: disks and controllers are listed for the target

## Other tools

- [ ] Backup supports the target. **This is the part that's forgotten most often**
- [ ] Security agents, storage multipathing and plug-ins support it
- [ ] Your scripts still work. Update PowerCLI, and test them

## Later, not on the same day

VMware Tools and the *VM hardware version* don't have to change with the hosts. Do them later, in small groups:

1. VMware Tools first, then the hardware version.
2. **A higher hardware version can't go back**, and older hosts can't run that VM. Wait until every host and your disaster recovery site are on the new version.

```powershell
Get-VM | Group-Object HardwareVersion | Select-Object Name, Count
```

## Verify

Write the date and a link or screenshot next to each check. The lists change, so look again in the week before the upgrade.

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
