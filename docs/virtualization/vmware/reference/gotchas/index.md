---
tags:
  - gotchas
  - vmware
description: "VMware traps that surprise people: vSAN repair timer, snapshots, images, NSX publish, certificates, upgrade order and more, each with a Broadcom source."
---
# VMware Platform Gotchas

<div class="kb-summary">
Things that surprise people, and what to do instead.

*Applies to: vSphere, vSAN, NSX and VCF 7 to 9, Horizon 8*
</div>

Every point here has a source from Broadcom or Omnissa. Older points without one were removed.

## vSAN

**After a host fails, vSAN copies nothing for 60 minutes.** That's on purpose. It waits for the host to come back. A disk that reports an error is repaired at once.

- Need the repair now? **Monitor > vSAN > Skyline Health > vSAN object health > Repair objects immediately**.
- The timer is at **Configure > vSAN > Services > Advanced Options > Object Repair Timer**. Lowering it does **not** speed up a running repair. ([KB 327031](https://knowledge.broadcom.com/external/article/327031), [KB 445909](https://knowledge.broadcom.com/external/article/445909))

## vSphere

**A snapshot isn't a backup.** Keep it for **72 hours** at most, and only 2 or 3 in a chain. Don't make a disk larger while it has a snapshot. ([KB 318825](https://knowledge.broadcom.com/external/article/318825))

**Images are a one-way street.** A cluster that uses a vSphere Lifecycle Manager image can't go back to baselines. The only way is a new cluster. ([KB 369065](https://knowledge.broadcom.com/external/article/369065))

**vCLS VMs belong to the system.** What happens without them depends on the version:

| Version | Without vCLS |
|---|---|
| 7 and 8 | **DRS stops.** HA still starts VMs, but not on the best host |
| 9 | No effect. Broadcom suggests switching them off |

To switch them off, use *Retreat Mode*. Don't delete them. ([KB 316514](https://knowledge.broadcom.com/external/article/316514))

## Certificates

**vCenter doesn't start any more, although nobody changed anything.** Often a certificate has ended. Many are valid for only **two years**. The running services don't notice, but the next restart does. ([KB 344201](https://knowledge.broadcom.com/external/article/344201))

Show all end dates on vCenter (only reads):

```bash
for i in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list); do
  echo "STORE $i"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store $i --text | grep -E "Alias|Not After"
done
```

The **STS certificate isn't in this list**. Look at it under **Administration > Certificates > Certificate Management**. ([KB 318968](https://knowledge.broadcom.com/external/article/318968))

## NSX

**A firewall rule in the UI does nothing until you click Publish.** With the API it's the other way round: a changed rule is **live at once**, without publishing. ([NSX API](https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/latest/method_PatchSecurityRule.html))

**Small packets work, large ones don't.** Then the MTU is too small somewhere. NSX needs at least 1600 on the **whole** path, 1700 is recommended. ([NSX MTU guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/advanced-network-management/administration-guide/transport-zones-and-transport-nodes/mtu-guidance.html))

## VCF

**NSX comes before vCenter.** The order for VCF 5.2 is:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "SDDC Manager"
b: "Aria Suite"
c: "NSX"
d: "vCenter"
e: "ESXi"
a -> b -> c -> d -> e
```

Don't update single parts by hand. ([VCF 5.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2-lifecycle.html), [KB 405275](https://knowledge.broadcom.com/external/article/405275))

**A newer number isn't always enough.** The new version must also be newer **by date**. [Example](../lifecycle/index.md#upgrade-paths).

## Horizon

**The golden image must be switched off** before you take the snapshot for a pool. Since version 2306 instant clones normally need **no running parent VM**. ([Omnissa](https://docs.omnissa.com/Desktops-and-Applications-in-Horizon-V2603/InstantCloneDesktopPools))

## See also

- [Upgrade order](../../topics/upgrade-sequence-reference/index.md)
- [Versions and end dates](../lifecycle/index.md)
