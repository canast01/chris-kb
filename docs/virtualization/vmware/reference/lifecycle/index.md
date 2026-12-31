---
tags:
  - lifecycle
  - vmware
search:
  boost: 1.5
description: "When support ends for vSphere, vSAN, NSX, VCF, Aria, Live Recovery and Horizon, and why VCF 9.0 is not a good target for an upgrade."
---
# VMware Versions and End Dates

<div class="kb-summary">
How long does my version get updates? The date to remember is October 11, 2027.

*Applies to: vSphere, vSAN, NSX, VCF, Aria, Live Recovery and Horizon*
</div>

!!! warning "October 11, 2027"
    On this day support ends for **vSphere 8, vSAN 8, NSX 4, VCF 5.2 and Aria 8.18** together. After it there are no patches and no help from Broadcom.

## What should I do?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Which vSphere\ndo you have?"
s: "7 or older:\nno updates any more"
e: "8: until\nOctober 11, 2027"
n: "9.0: until\nSeptember 17, 2027"
g: "Go to 8 first"
t: "Go to 9.1.1 or newer"
q -> s
q -> e
q -> n
s -> g -> t
e -> t
n -> t
```

**Don't stop at 9.0.** Its support ends **before** that of version 8. Broadcom says 9.1.1 runs until August 2028.

## Support that ends in 2027

| Product | Version | Ends |
|---|---|---|
| VCF and vSphere 9 | 9.0 | **September 17, 2027** |
| ESXi, vCenter, vSAN | 8.x | October 11, 2027 |
| NSX | 4.x | October 11, 2027 |
| VCF | 5.2.x | October 11, 2027 |
| Aria Operations, Automation, Logs | 8.18.x | October 11, 2027 |
| Aria Operations for Networks | 6.x | October 11, 2027 |
| Live Recovery | 9.0.x | October 11, 2027 |
| HCX | 4.x | October 11, 2027 |

Broadcom sells longer support for some products. Ask before you plan with it.

## Already ended

| Product | Version | Ended |
|---|---|---|
| vSphere and vSAN | 7.0 | October 2, 2025 |
| Site Recovery Manager | 8.6 to 8.8 | October 11, 2025 |
| Site Recovery Manager | 8.5 | October 11, 2024 |
| vSphere | 6.5 and 6.7 | October 15, 2022 |

Some old Broadcom lists show later dates called *Technical Guidance*, for example April 2, 2027 for ESXi 7.0. In that time there are **no new patches**. Plan with the dates above.

## Horizon (Omnissa)

| Version | Support ends |
|---|---|
| 2309 and older | Ended for most versions |
| 2312 | April 23, 2027 |
| 2406 | July 25, 2027 |
| 2412 | January 28, 2028 |
| 2506 | July 31, 2028 |
| 2512 | December 16, 2028 |
| 2603 | April 14, 2029 |

## Upgrade paths

| From | To | Possible? |
|---|---|---|
| vSphere 6.7 | 8.0 | Yes, but check your exact build |
| vSphere 7.0 | 8.0 | Yes |
| vSphere 7.0 | 9.x | **No.** First to 8 |
| vSphere 8.0 | 9.x | Yes, if the target is **newer by date** |

**The date counts, not only the number.** Broadcom's example: VCF 5.2.4 from May 27, 2026 can't go to 9.1.0 from May 11, 2026, but to 9.1.1 from September 2026. So a fresh patch for version 8 can block an older version 9.

Also: vCenter 9 can't manage ESXi 7 hosts, and version 9 needs clusters with **images**, not baselines.

Always check your build in the [Upgrade Path tool](https://interopmatrix.broadcom.com/).

Sources: [end of service in 2027](https://knowledge.broadcom.com/external/article/456708), [9.0 and 9.1.1 dates](https://blogs.vmware.com/cloud-foundation/2026/10/13/customer-favorite-capabilities-accelerating-your-path-to-vcf-9-1-1/), [vSphere 7](https://blogs.vmware.com/cloud-foundation/2024/07/25/announcing-extension-of-vmware-vsphere-7-x-and-vmware-vsan-7-x-general-support-period/), [Site Recovery Manager](https://knowledge.broadcom.com/external/article/312711), [Horizon](https://docs.omnissa.com/Product-Lifecycle-Matrix/lifecyclematrix), [upgrade rules for 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/converging-your-existing-vsphere-infrastructure-to-a-vcf-or-vvf-platform-.html), [what's new in 9.0](https://blogs.vmware.com/cloud-foundation/2025/06/23/vsphere-in-vcf-9-0-whats-new/). Read on December 31, 2026.

## See also

- [Do the versions work together?](../interoperability/index.md)
- [Plan an upgrade](../upgrade-readiness/index.md)
