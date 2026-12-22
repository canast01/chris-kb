---
tags:
  - aws
  - learning-path
description: "The order in which to read the Amazon EVS pages, with questions to test what you learned at each step."
---
# Amazon EVS: Learning Path

<div class="kb-summary">
Read the pages in this order. If you know VMware, spend most of your time on the network part, because that is what differs from your own data center.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

a: "1. Idea\nand limits"
b: "2. Network"
c: "3. Build it"
d: "4. Run it"
e: "5. Fix it"

a -> b -> c -> d -> e
```

## What you should know already

- VMware: vCenter, clusters, vSAN policies, NSX gateways and segments.
- AWS: VPC, subnets, route tables, network ACLs, transit gateway. If not, start with [AWS networking](../../networking/vpc/index.md).

## The steps

| Step | Read | You're done when you can answer |
|---|---|---|
| 1 | [How it works](../architecture/how-it-works.md), [Design](../architecture/design-standards.md) | What do I lose if someone stops a host in the EC2 console? |
| 2 | [Integrations](../architecture/integrations.md), [Ports](../architecture/ports.md) | Why does my data center not see the VM networks after setup? |
| 3 | [Deploy](../deploy/index.md) | Which values can't be changed later? |
| 4 | [Health checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup](../operations/backup-restore.md) | In which order do I replace a host? |
| 4 | [Access control](../security/access-control.md), [Hardening](../security/hardening.md) | Why does my security group have no effect on vCenter? |
| 5 | [Common issues](../troubleshooting/common-issues.md), [Escalation](../troubleshooting/escalation.md) | Who do I call: AWS or Broadcom? |

## Answers

- **Stopping a host:** the vSAN data on its local disks is gone.
- **VM networks not visible:** the transit gateway doesn't learn NSX routes. You add static routes.
- **Can't be changed later:** the zone, the VPC, and the size and number of the VLAN subnets.
- **Replacing a host:** add the new one, move it into the cluster, remove and decommission the old one, and only then delete it in EVS.
- **Security group:** it doesn't apply to VLAN subnets. Use a network ACL.
- **Who to call:** AWS for everything. Broadcom also helps with VCF, and only Broadcom with licence keys.

## Practice

A test environment costs a lot, because it needs several bare-metal servers. You can practice most of it for less:

- VMware tasks in Broadcom's hands-on labs.
- Route Server, transit gateway and network ACLs in a small test VPC.

## Sources

- [What is Amazon EVS?](https://docs.aws.amazon.com/evs/latest/userguide/what-is-evs.html)
- [Deploy: choose how to deploy](https://docs.aws.amazon.com/evs/latest/userguide/deploy-overview.html)
