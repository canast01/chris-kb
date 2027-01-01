---
tags:
  - vmware
description: "The right order for VMware upgrades: vSphere with vSAN, VCF 5.2 and VCF 9, why the order matters, and what stays available meanwhile."
---
# Upgrade Sequence Reference

<div class="kb-summary">
What comes first, and why.

*Applies to: vSphere 7, 8 and 9, VCF 5.2 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. Products that\nmanage vCenter"
b: "2. vCenter"
c: "3. Hosts,\none by one"
d: "4. vSAN disk format"
a -> b -> c -> d
```

## The orders

| Step | vSphere with vSAN | VCF 5.2 | VCF 9 |
|---|---|---|---|
| 1 | Products that manage vCenter | SDDC Manager | VCF Operations with its fleet management |
| 2 | vCenter | Aria Suite Lifecycle | SDDC Manager |
| 3 | Hosts, one by one | NSX | NSX |
| 4 | vSAN disk format | vCenter | vCenter |
| 5 | | ESXi | ESX |
| 6 | | vSAN disk format | vSAN disk format |

**vSphere with NSX, but without VCF:** the order depends on your versions. Look at the [NSX upgrade guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx.html) and Broadcom's [upgrade order for vSphere 8](https://knowledge.broadcom.com/external/article/308161).

## Why it matters

| Wrong | What happens |
|---|---|
| Host before vCenter | vCenter can't manage a host that is newer than itself |
| vSAN format too early | Older hosts can't read the new format. **There is no way back** |
| Backup software last | There may be no backups after the upgrade |
| Parts of VCF by hand | VCF no longer knows its versions, and the next upgrade is blocked |

## Before you start

- [ ] All versions work together: [Compatibility](../../reference/interoperability/index.md)
- [ ] The new version is also newer **by date**: [Example](../../reference/lifecycle/index.md#upgrade-paths)
- [ ] File backup of vCenter, backups of NSX and SDDC Manager
- [ ] One host can be empty: [HA admission control](../ha-admission-control/index.md)
- [ ] vSAN is healthy and doesn't copy

## What users notice

| Part | Meanwhile |
|---|---|
| vCenter | VMs keep running. You can't manage them, and DRS stops. HA still works |
| NSX Manager | Networks keep working. You can't change them |
| Host | VMs move to other hosts first |
| vSAN disk format | Runs in the background, needs some performance |

**Wait between two steps.** Check that everything is green, then go on.

Sources: [VCF 5.2](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2-lifecycle.html), [VCF order](https://knowledge.broadcom.com/external/article/405275), [VCF 9 documentation](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vcf/vcf-90/vmware-cloud-foundation-9-0.pdf)

## See also

- [Versions and end dates](../../reference/lifecycle/index.md)
- [Plan an upgrade](../../reference/upgrade-readiness/index.md)
