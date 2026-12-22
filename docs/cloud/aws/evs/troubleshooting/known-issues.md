---
tags:
  - aws
  - troubleshooting
  - known-issues
  - vmware
description: "Harmless warnings and fixed limits of Amazon EVS, with cause and solution: HA isolation address, vSAN prechecks, security groups, IPv6, BFD."
---
# Amazon EVS: Known Issues

<div class="kb-summary">
Some warnings on EVS are harmless, and some things simply don't work. This page saves you the search.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

w: "Warning or limit"
h: "Harmless"
f: "Has a fix"
l: "Limit of EVS"

w -> h: "leave it"
w -> f: "follow the steps"
w -> l: "design around it"
```

Checked on 2026-12-22. AWS changes the service often, so look at the source too.

## Before you begin

Compare the **exact** text. A similar message can have a different cause.

## Harmless

| Problem | Cause | Solution |
|---|---|---|
| "vSphere HA agent on this host could not reach isolation address" with an **IPv6** address | EVS has no IPv6 | Nothing to do. With an IPv4 address, it's a real problem |
| Route Server peers are down before the environment exists | There's no NSX yet | Wait until the environment is ready |

---

## With a fix

| Problem | Cause | Solution |
|---|---|---|
| vSAN disk prechecks fail in SDDC Manager 5.2.x | The checks don't fit vSAN ESA | [Broadcom article 369423](https://knowledge.broadcom.com/external/article/369423) |
| New host doesn't fit the cluster image | New hosts have the newest EVS add-on | [Update the cluster image](common-issues.md#a-new-host-cant-join-the-cluster) |
| Host validation fails after an ESX update | SDDC Manager compares the versions | Update the new host first |
| Connector fails after a password change | The secret has the old password | Update the secret |
| NSX can't be upgraded in SDDC Manager | EVS-deployed environments don't support it | Upgrade in NSX Manager |

---

## Limits

| Problem | Cause | Solution |
|---|---|---|
| Security group has no effect | It doesn't work in VLAN subnets | Network ACL, and the NSX firewall for VMs |
| Private VIF or VPC peering doesn't work | Not supported | Transit gateway or Cloud WAN |
| S3 gateway endpoint doesn't work | Not supported | Interface endpoint |
| No BFD between NSX and Route Server | Not supported | Normal BGP keepalive, and persistent routes |
| Only one Tier-0 gateway, two Edge nodes | Limit of EVS | Use the size Large. More Tier-1 gateways are possible |
| No vSphere Fault Tolerance, no vSAN OSA | Not supported | vSphere HA, vSAN ESA |
| No cluster over two zones | All subnets are in one zone | Second environment |
| VLAN subnets can't be changed | Fixed at creation | Plan them [large enough](../architecture/design-standards.md#address-plan) |
| No EC2 automatic recovery | It would lose the local disks | Replace the host |

## See also

- [Common issues](common-issues.md)
- [vCenter known issues](../../../../virtualization/vmware/products/vcenter/troubleshooting/known-issues.md)
- [vSAN known issues](../../../../virtualization/vmware/products/vsan/troubleshooting/known-issues.md)
- [NSX known issues](../../../../virtualization/vmware/products/nsx/troubleshooting/known-issues.md)

## Sources

- [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)
- [NSX Edge and Route Server design](https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html)
- [VCF feature support](https://docs.aws.amazon.com/evs/latest/userguide/vcf-feature-support.html)
- [Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)
