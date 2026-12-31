---
tags:
  - licensing
  - vmware
search:
  boost: 1.5
description: "VMware licences: which product you need for a feature, how version 9 licences work, the 180-day report, and what happens when a licence ends."
---
# VMware / Broadcom Licensing Reference

<div class="kb-summary">
Which licence do I need, and what happens when it ends?

*Applies to: vSphere Foundation (VVF) and VMware Cloud Foundation (VCF), versions 8 and 9*
</div>

## Which one do I need?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Do you need NSX\nor self-service?"
v: "VCF"
s: "Do you want\nversion 9?"
f: "VVF is enough"
o: "Ask your reseller:\nVVF or an edition for 8"
q -> v: "yes"
q -> s: "no"
s -> f: "yes"
s -> o: "no"
```

| You want | VVF | VCF |
|---|---|---|
| HA, DRS, vMotion, Fault Tolerance | Yes | Yes |
| Distributed switch, LACP | Yes | Yes |
| Encrypted VMs | Yes | Yes |
| vSAN with stretched cluster, encryption, deduplication | Yes | Yes |
| Kubernetes on vSphere | Yes | Yes |
| NSX: virtual networks, routing, VPN | No | Yes |
| Self-service with VCF Automation | No | Yes |
| Firewall between VMs (vDefend) | Extra | Extra |
| Avi Load Balancer | Extra | Extra |
| Live Recovery (Site Recovery Manager) | Extra | Extra |

**Two surprises:** VVF has **all** of vSAN, not a small version. And the firewall between VMs is an **extra, also with VCF**.

How many cores and how much vSAN storage you get: [VVF and VCF compared](editions.md).

## How licences work in version 9

There are no more licence keys to type in. **VCF Operations** holds the licences and gives them to each vCenter, also with VVF.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Hosts and vCenter"
b: "VCF Operations\ncollects the use"
c: "Report to Broadcom:\nat least every 180 days"
d: "Licence is updated"
a -> b -> c -> d
```

| Mode | What you do |
|---|---|
| Connected | The report goes out by itself. Check that the licence was really updated |
| Disconnected | Download the report, upload it at Broadcom, bring the new licence file back |

!!! danger "Put the 180 days in your calendar"
    Without the report the licence **ends, even if you have paid**.

## What happens when a licence ends (version 9)

| When | What |
|---|---|
| Before | Warnings in VCF Operations and vCenter |
| First 90 days | Warnings. You can still repair everything |
| After 90 days | Hosts **disconnect from vCenter**. You **can't start VMs** |

Running VMs are not stopped. **But a VM that you switch off stays off.** To repair it, load an updated licence file.

The 60 days that many people know are the **trial time of a new installation**. They are not extra time after a licence ends.

## Version 8: keys in vCenter

1. **Administration > Licensing > Licenses**: add the key.
2. **Assets**: assign it to vCenter, the hosts and the vSAN clusters.
3. Look at the **expiration date** of every key, and set a reminder 90 days before.

```powershell
# licence key and version of each host (only reads)
Get-VMHost | Select-Object Name, Version, LicenseKey | Sort-Object LicenseKey
```

The output shows complete keys. **Don't send it by email.**

## Old licences without an end date

- You may keep using the version you have. Broadcom doesn't sell new ones.
- **They can't be upgraded to version 9.** That needs a VVF or VCF subscription.
- vSphere Standard and Enterprise Plus **don't exist for version 9**.

## Before you order

- [ ] Count the cores, with the [16-core rule](editions.md#count-the-cores)
- [ ] Count the raw vSAN storage
- [ ] Write down which extras you need
- [ ] Ask for a written offer. Prices are different for each customer, so there are none here

Sources: [VVF and VCF comparison, December 2026](https://www.vmware.com/docs/vmware-cloud-foundation-9-1-feature-comparison-and-upgrade-paths), [version 9.1 licensing](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/licensing/licensing-overview.html), [VVF contract terms, May 2026](https://ftpdocs.broadcom.com/cadocs/0/VVF_SPD_May2026.pdf), [VVF questions](https://www.vmware.com/docs/vmware-vsphere-foundation-faqs)

## See also

- [VVF and VCF compared](editions.md)
- [Versions and end dates](../lifecycle/index.md)
